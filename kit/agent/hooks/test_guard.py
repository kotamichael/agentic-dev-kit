#!/usr/bin/env python3
"""Tests for guard.py. Run: python3 .agent/hooks/test_guard.py

Add a case here whenever guard.json gains a rule, so the rule is proven to fire
(and proven not to fire on the everyday command next to it).
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUARD = HERE / "guard.py"


def run(event, cursor=False):
    args = [sys.executable, "-I", str(GUARD)] + (["--cursor"] if cursor else [])
    p = subprocess.run(args, input=json.dumps(event), capture_output=True, text=True, timeout=20)
    return p.returncode, p.stdout, p.stderr


def bash(cmd, cwd=None):
    ev = {"tool_name": "Bash", "tool_input": {"command": cmd}}
    if cwd:
        ev["cwd"] = cwd
    return run(ev)


class Allowed(unittest.TestCase):
    def ok(self, cmd, cwd=None):
        code, _, err = bash(cmd, cwd)
        self.assertEqual(code, 0, f"expected allow: {cmd!r}\n{err}")

    def test_everyday(self):
        for cmd in [
            "git status", "git diff --stat", "git log --oneline -5",
            "git push -u origin feature/123-login", "git push --force-with-lease origin feature/x",
            "npm test", "pnpm install", "pytest -q", "go test ./...", "cargo build",
            "ls -la", "cat README.md", "cat .env.example", "grep -r TODO src",
            "echo product > out.txt", "python3 scripts/reproduce.py",
            "env FOO=1 npm test", "printenv PATH",
            "kubectl get pods --context dev", "psql -h localhost -c 'select 1'",
            "terraform plan", "gh pr create --fill", "gh pr view 12",
            "docker build -t app .", "rm -rf node_modules", "rm -rf ./build",
        ]:
            with self.subTest(cmd=cmd):
                self.ok(cmd)

    def test_read_tool_normal_file(self):
        code, _, _ = run({"tool_name": "Read", "tool_input": {"file_path": "/tmp/project/src/app.ts"}})
        self.assertEqual(code, 0)

    def test_edit_normal_file(self):
        code, _, _ = run({"tool_name": "Edit", "tool_input": {"file_path": "/tmp/project/src/app.ts"}})
        self.assertEqual(code, 0)

    def test_mcp_pr_create_allowed(self):
        code, _, _ = run({"tool_name": "mcp__github__create_pull_request", "tool_input": {}})
        self.assertEqual(code, 0)

    def test_mcp_read_allowed(self):
        code, _, _ = run({"tool_name": "mcp__github__get_issue", "tool_input": {"number": 3}})
        self.assertEqual(code, 0)


class Blocked(unittest.TestCase):
    def blocked(self, cmd, tier_word, cwd=None):
        code, _, err = bash(cmd, cwd)
        self.assertEqual(code, 2, f"expected block: {cmd!r}")
        self.assertIn(tier_word, err, f"wrong tier for {cmd!r}: {err[:200]}")

    def test_never(self):
        for cmd in [
            "git push origin main", "git push origin HEAD:main", "git push origin feature:refs/heads/master",
            "git push --force origin feature/x", "git push -f", "git push origin +feature/x",
            "git push origin :old-branch", "git push --all",
            "npm publish", "npx cargo publish", "twine upload dist/*", "docker push ghcr.io/me/app:1",
            "terraform apply -auto-approve", "tofu destroy", "pulumi up",
            "gh pr merge 12 --squash", "gh pr review 12 --approve", "gh release create v1.0.0",
            "gh issue comment 4 --body hi", "gh api -X DELETE repos/o/r/branches/x",
            "vercel --prod", "npx vercel deploy --prod", "firebase deploy",
            "pnpm run deploy:prod", "make deploy",
            "helm upgrade app ./chart",
            "kubectl delete pod x --context prod-cluster",
            "rm -rf ~", "rm -rf /",
            "sed -i 's/x/y/' .agent/hooks/guard.json", "rm .claude/settings.json",
            "echo ok && npm publish", "bash -c 'git push origin main'", "eval 'npm publish'",
            "FOO=1 sudo terraform apply",
            "python3 ~/agentic-dev-kit/scripts/install.py --target . --upgrade",
        ]:
            with self.subTest(cmd=cmd):
                self.blocked(cmd, "agents never do this")

    def test_human(self):
        for cmd in [
            "cat .env", "cat ./config/.env.production", "grep KEY .env.local", "source .env",
            "cat ~/.ssh/id_ed25519", "head ~/.aws/credentials", "cat ~/.netrc",
            "env", "printenv", "aws secretsmanager get-secret-value --secret-id x",
            "gcloud secrets versions access latest --secret=x", "op read op://vault/item/pw",
            "kubectl get secret db -o yaml", "vercel env pull", "gh auth token",
            "psql -h db.prod.internal -c 'select count(*) from users'",
            "kubectl logs api-123 --context production",
            "ssh deploy@prod-web-1",
            "aws s3 ls --profile prod", "gcloud sql instances list --project acme-production",
            "python3 script.py < .env",
        ]:
            with self.subTest(cmd=cmd):
                self.blocked(cmd, "human-run")

    def test_heredoc_into_shell(self):
        self.blocked("bash <<'EOF'\necho hi\nnpm publish\nEOF", "agents never do this")

    def test_multiline(self):
        self.blocked("npm test\ngit push origin main", "agents never do this")

    def test_push_current_protected_branch(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
            self.blocked("git push", "agents never do this", cwd=d)
            subprocess.run(["git", "-C", d, "checkout", "-q", "-b", "feature/x"], check=True)
            code, _, err = bash("git push", d)
            self.assertEqual(code, 0, err)

    def test_read_tool_secret(self):
        code, _, err = run({"tool_name": "Read", "tool_input": {"file_path": os.path.expanduser("~/.ssh/id_rsa")}})
        self.assertEqual(code, 2)
        self.assertIn("RUN REQUEST", err)

    def test_edit_guard_blocked(self):
        code, _, err = run({"tool_name": "Write", "tool_input": {"file_path": "/x/proj/.agent/hooks/guard.json"}})
        self.assertEqual(code, 2)

    def test_write_env_blocked_example_ok(self):
        code, _, _ = run({"tool_name": "Write", "tool_input": {"file_path": "/x/proj/.env"}})
        self.assertEqual(code, 2)
        code, _, _ = run({"tool_name": "Write", "tool_input": {"file_path": "/x/proj/.env.example"}})
        self.assertEqual(code, 0)

    def test_mcp_write_blocked(self):
        code, _, err = run({"tool_name": "mcp__slack__send_message", "tool_input": {}})
        self.assertEqual(code, 2)
        self.assertIn("agents never do this", err)

    def test_mcp_prod_target(self):
        code, _, err = run({"tool_name": "mcp__k8s__get_logs", "tool_input": {"cluster": "prod-east"}})
        self.assertEqual(code, 2)
        self.assertIn("human-run", err)


class Cursor(unittest.TestCase):
    def test_shell_deny_shape(self):
        code, out, _ = run({"command": "npm publish"}, cursor=True)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["permission"], "deny")

    def test_shell_allow_shape(self):
        code, out, _ = run({"command": "npm test"}, cursor=True)
        self.assertEqual((code, json.loads(out)), (0, {}))

    def test_read_file_shape(self):
        code, out, _ = run({"file_path": "/x/proj/.env"}, cursor=True)
        self.assertEqual(json.loads(out)["permission"], "deny")

    def test_mcp_string_input(self):
        code, out, _ = run({"tool_name": "mcp__x__delete_record", "tool_input": "{}"}, cursor=True)
        self.assertEqual(json.loads(out)["permission"], "deny")


class FailClosed(unittest.TestCase):
    def test_bad_json_event(self):
        p = subprocess.run([sys.executable, "-I", str(GUARD)], input="not json",
                           capture_output=True, text=True, timeout=20)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
