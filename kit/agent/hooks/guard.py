#!/usr/bin/env python3
"""Agent guard: a fail-closed PreToolUse hook for Claude Code and Cursor.

Backs up the project Constitution (docs/project/Constitution.md):
  MUST 5        sensitive live reads are run by a human from a run request
  MUST NOT 3    no agent-lane writes to production or shared external systems
  MUST NOT 4    no reading or printing secrets

Three outcomes per tool call:
  allow   exit 0 (Claude Code) / `{}` (Cursor). The editor's normal approval
          prompts still apply.
  human   a sensitive read. Blocked, and the agent is told to write a RUN REQUEST.
  never   a write the agent may not make. Blocked, and the agent is told a human
          makes it.

Rules come from two places:
  1. Built-in universal checks (this file): protected-branch pushes, force
     pushes, merging or approving PRs, package publishing, infrastructure
     apply/destroy, secret files and secret-manager reads, and edits to the
     guard itself.
  2. Project rules in guard.json next to this file: prod markers, the tools
     whose prod use is human-run, and extra `never` / `human` regexes for this
     stack (deploy CLIs, migration commands, MCP tools).

Claude Code (no flag): exit 0 allows; exit 2 blocks with the reason on stderr.
Cursor (`--cursor`): prints `{}` (no opinion) or a `permission: deny` response.
Any internal error blocks (fail closed), as does a missing or invalid guard.json.

Limits, by design: it reads the command string only. A script file, a package
script (`npm run x`), a Makefile target, or a command assembled from variables
is not inspected unless guard.json names it. The guard is a backstop; the
Constitution is the rule.
"""
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE / "guard.json"

NEVER, HUMAN = "never", "human"

RUN_REQUEST_TEMPLATE = """### <ticket>-RR<n> · <lane> · status: open
Claim:      <the one thing the answer confirms or refutes>
Where:      <tool · environment · account/context/connection>
Run:        <exact command or query, copy-paste ready>
Safe:       <read-only verb · returns aggregates / IDs / status only · no secrets printed · bounded>
Expect:     <output shape, e.g. "one row, integer n">
Paste back: <exactly which values — answers only, never raw output>"""


class Blocked(Exception):
    def __init__(self, reason, rule, tier=NEVER):
        super().__init__(reason)
        self.reason, self.rule, self.tier = reason, rule, tier


def block_message(b):
    if b.tier == HUMAN:
        return (
            f"Agent guard: this read is human-run. {b.reason}. ({b.rule}; docs/process/Live-Reads.md)\n"
            "Write a RUN REQUEST as a block in Specs/<ticket>/Run-Requests.md, name it in chat, and "
            "stop that line of work. Do not retry this read or look for another way to run it; if an "
            "agent runs it, the result is not evidence. Work that does not depend on the answer can "
            f"continue.\n\n{RUN_REQUEST_TEMPLATE}")
    return (
        f"Agent guard: agents never do this. {b.reason}. ({b.rule}; docs/project/Constitution.md)\n"
        "Do not retry it or work around it. If the change is needed, say so and draft it; a human runs it.")


# --- config -------------------------------------------------------------------

def load_config():
    try:
        cfg = json.loads(CONFIG_PATH.read_text())
    except FileNotFoundError:
        raise Blocked(f"guard config {CONFIG_PATH} is missing, so the guard fails closed",
                      "guard setup")
    except ValueError as e:
        raise Blocked(f"guard config {CONFIG_PATH} is not valid JSON ({e}), so the guard fails closed",
                      "guard setup")
    compiled = {}
    for key in ("never", "human"):
        compiled[key] = [(re.compile(r["pattern"], re.I), r.get("why", "matches a project rule"))
                         for r in cfg.get(key, [])]
    mcp = cfg.get("mcp", {})
    compiled["mcp_allow"] = [re.compile(p, re.I) for p in mcp.get("allow", [])]
    compiled["mcp_never"] = [re.compile(p, re.I) for p in mcp.get("never", [])]
    compiled["mcp_human"] = [re.compile(p, re.I) for p in mcp.get("human", [])]
    compiled["secret_paths"] = [re.compile(p, re.I) for p in cfg.get("secret_paths", [])]
    markers = cfg.get("prod_markers", ["prod", "production"])
    compiled["prod_re"] = re.compile(
        r"(?<![a-z0-9])(?:" + "|".join(re.escape(m) for m in markers) + r")(?![a-z])", re.I)
    compiled["prod_tools"] = set(cfg.get("prod_sensitive_tools", []))
    compiled["protected"] = set(cfg.get("protected_branches", ["main", "master"]))
    compiled["protect_paths"] = cfg.get(
        "protect_paths", [".agent/hooks/", ".claude/settings.json", ".cursor/hooks.json"])
    return compiled


# --- secrets ------------------------------------------------------------------

HOME = os.path.expanduser("~")
HOME_PREFIX = r"(?:~|\$HOME|\$\{HOME\}|" + re.escape(HOME) + r")"
BUILTIN_SECRET_PATHS = [re.compile(p, re.I) for p in [
    HOME_PREFIX + r"/\.ssh/",
    HOME_PREFIX + r"/\.aws/credentials\b",
    HOME_PREFIX + r"/\.netrc\b",
    HOME_PREFIX + r"/\.pgpass\b",
    HOME_PREFIX + r"/\.my\.cnf\b",
    HOME_PREFIX + r"/\.npmrc\b",
    HOME_PREFIX + r"/\.pypirc\b",
    HOME_PREFIX + r"/\.docker/config\.json\b",
    HOME_PREFIX + r"/\.kube/config",
    HOME_PREFIX + r"/\.config/gcloud/",
    HOME_PREFIX + r"/\.config/gh/hosts\.yml\b",
    HOME_PREFIX + r"/\.azure/",
    HOME_PREFIX + r"/\.claude\.json\b",
    HOME_PREFIX + r"/\.cursor/mcp\.json\b",
    r"(?:^|/)\.git-credentials\b",
    r"(?:^|/)id_(?:rsa|ed25519|ecdsa|dsa)\b",
    r"\.(?:pem|p12|pfx|key|keystore|jks)$",
    r"(?:^|/)\.env(?:\.(?!example\b|sample\b|template\b|dist\b)[A-Za-z0-9_-]+)?$",
    r"(?:^|/)secrets?\.(?:json|ya?ml|toml)$",
    r"(?:^|/)credentials\.json$",
    r"(?:^|/)service-account[^/]*\.json$",
]]

FILE_READERS = {
    "cat", "less", "more", "head", "tail", "grep", "egrep", "fgrep", "rg", "ag", "sed", "awk",
    "bat", "strings", "xxd", "od", "hexdump", "base64", "cp", "mv", "scp", "rsync", "diff",
    "sort", "uniq", "cut", "tr", "jq", "yq", "nl", "tee", "open", "code", "vim", "vi", "nano",
    "source", ".", "python", "python3", "node", "ruby", "perl",
}

# Reads from a secrets manager, or a dump of the environment. Universal, so built in.
SECRET_COMMANDS = [
    (re.compile(r"^(?:env|printenv|export -p|set)$"), "dumps the environment, which can hold secrets"),
    (re.compile(r"^aws secretsmanager get-secret-value\b"), "reads a secret"),
    (re.compile(r"^aws ssm get-parameters?\b.*--with-decryption"), "reads a decrypted parameter"),
    (re.compile(r"^gcloud secrets versions access\b"), "reads a secret"),
    (re.compile(r"^az keyvault secret (?:show|download)\b"), "reads a secret"),
    (re.compile(r"^vault (?:kv get|read)\b"), "reads a secret"),
    (re.compile(r"^op (?:read|item get|inject)\b"), "reads a password-manager secret"),
    (re.compile(r"^doppler secrets\b"), "reads secrets"),
    (re.compile(r"^kubectl (?:get|describe) secrets?\b"), "reads a Kubernetes Secret"),
    (re.compile(r"^kubectl get .*\bsecrets?/"), "reads a Kubernetes Secret"),
    (re.compile(r"^heroku config(?::get)?\b"), "prints app config vars"),
    (re.compile(r"^vercel env pull\b"), "writes deployment secrets to a local file"),
    (re.compile(r"^netlify env:(?:get|list)\b"), "prints deployment env vars"),
    (re.compile(r"^gh auth token\b"), "prints a credential"),
    (re.compile(r"^git config .*credential"), "touches stored git credentials"),
]


def secret_path_problem(path, cfg):
    for rx in BUILTIN_SECRET_PATHS + cfg["secret_paths"]:
        if rx.search(path):
            return f"`{path}` is a credential or secret file"
    return None


# --- universal writes ---------------------------------------------------------

PUBLISH = [
    (re.compile(r"^(?:npm|pnpm|bun) publish\b"), "publishes a package"),
    (re.compile(r"^yarn (?:npm )?publish\b"), "publishes a package"),
    (re.compile(r"^cargo publish\b"), "publishes a crate"),
    (re.compile(r"^(?:twine upload|poetry publish|uv publish|hatch publish|flit publish)\b"),
     "publishes a Python package"),
    (re.compile(r"^gem push\b"), "publishes a gem"),
    (re.compile(r"^dotnet nuget push\b"), "publishes a NuGet package"),
    (re.compile(r"^mvn (?:.* )?deploy\b"), "publishes a Maven artifact"),
    (re.compile(r"^(?:gradle|\./gradlew) (?:.* )?publish"), "publishes a Gradle artifact"),
    (re.compile(r"^docker (?:image )?push\b"), "pushes an image to a registry"),
    (re.compile(r"^(?:terraform|tofu) (?:apply|destroy|import|state (?:rm|mv|push))\b"),
     "changes real infrastructure"),
    (re.compile(r"^pulumi (?:up|destroy|import|refresh)\b"), "changes real infrastructure"),
    (re.compile(r"^(?:cdk|npx cdk) (?:deploy|destroy)\b"), "changes real infrastructure"),
    (re.compile(r"^(?:sam|serverless|sls) (?:deploy|remove)\b"), "changes real infrastructure"),
    (re.compile(r"^gh pr merge\b"), "merges a pull request"),
    (re.compile(r"^gh pr review\b.*--approve"), "approves a pull request"),
    (re.compile(r"^glab mr (?:merge|approve)\b"), "merges or approves a merge request"),
    (re.compile(r"^gh release (?:create|delete|edit|upload)\b"), "changes a release"),
    (re.compile(r"^gh repo (?:delete|archive|rename|edit)\b"), "changes repository settings"),
    (re.compile(r"^gh secret\b"), "changes repository secrets"),
    (re.compile(r"^gh workflow (?:run|enable|disable)\b"), "triggers or changes CI workflows"),
    (re.compile(r"^gh (?:issue|pr) (?:comment|close|reopen|lock|delete)\b"),
     "posts or changes tracker content as the human"),
    (re.compile(r"^gh api\b.*(?:-X|--method)\s*(?:POST|PUT|PATCH|DELETE)\b", re.I),
     "writes through the GitHub API"),
    (re.compile(r"^rm\s+-\S*r\S*\s+(?:.*\s)?(?:/|~|\$HOME|\.\.)/?(?:\s|$)"), "deletes outside the project"),
]


def git_args(tokens):
    """Strip `git` global options; return the rest and any -C directory."""
    i, cdir = 1, None
    while i < len(tokens) and tokens[i].startswith("-"):
        if tokens[i] in ("-C", "-c", "--git-dir", "--work-tree") and i + 1 < len(tokens):
            if tokens[i] == "-C":
                cdir = tokens[i + 1]
            i += 2
        else:
            i += 1
    return tokens[i:], cdir


def current_branch(cwd):
    # symbolic-ref also works on an unborn branch (a new repo with no commits).
    for args in (["git", "symbolic-ref", "--short", "HEAD"], ["git", "rev-parse", "--abbrev-ref", "HEAD"]):
        try:
            out = subprocess.run(args, cwd=cwd or None, capture_output=True, text=True, timeout=3)
        except (OSError, subprocess.SubprocessError):
            continue
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    return None


def check_git_push(rest, cdir, cwd, cfg):
    args = rest[1:]
    flags = [a for a in args if a.startswith("-")]
    pos = [a for a in args if not a.startswith("-")]
    value_flags = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
    cleaned, skip = [], False
    for a in args:
        if skip:
            skip = False
            continue
        if a in value_flags:
            skip = True
            continue
        if not a.startswith("-"):
            cleaned.append(a)
    pos = cleaned
    if any(f in ("--force", "-f") or (f.startswith("-") and not f.startswith("--") and "f" in f[1:])
           for f in flags):
        raise Blocked("`git push --force` rewrites shared history", "MUST NOT 3")
    if any(f in ("--all", "--mirror", "--tags", "--delete", "-d", "--prune") for f in flags):
        raise Blocked("this push form can change many refs or delete branches", "MUST NOT 3")
    refspecs = pos[1:]
    if not refspecs:
        branch = current_branch(cdir or cwd)
        targets = [branch] if branch else []
    else:
        targets = []
        for r in refspecs:
            if r.startswith("+"):
                raise Blocked(f"`{r}` is a force push", "MUST NOT 3")
            if r.startswith(":"):
                raise Blocked(f"`{r}` deletes a remote branch", "MUST NOT 3")
            dest = r.split(":", 1)[1] if ":" in r else r
            if dest == "HEAD":
                dest = current_branch(cdir or cwd) or dest
            targets.append(dest)
    for t in targets:
        name = re.sub(r"^refs/heads/", "", t or "")
        if name in cfg["protected"]:
            raise Blocked(f"pushing straight to protected branch `{name}`; open a PR from a feature branch",
                          "MUST NOT 3")


def check_git(tokens, cwd, cfg):
    rest, cdir = git_args(tokens)
    if not rest:
        return
    sub = rest[0]
    if sub == "push":
        check_git_push(rest, cdir, cwd, cfg)
    elif sub == "config" and any("credential" in t for t in rest):
        raise Blocked("touches stored git credentials", "MUST NOT 4", HUMAN)


# --- shell parsing --------------------------------------------------------------

OPERATORS = {";", ";;", "&", "&&", "|", "||", "|&", "(", ")", "{", "}", "!", "\n"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "fish"}
WRAPPERS = {"sudo", "command", "exec", "nohup", "time", "nice", "caffeinate", "builtin"}
RUNNERS = {"npx": 1, "bunx": 1, "uvx": 1, "pnpx": 1}  # runner -> tokens to drop
TWO_WORD_RUNNERS = {("pnpm", "dlx"), ("yarn", "dlx"), ("npm", "exec"), ("uv", "run"),
                    ("poetry", "run"), ("pipx", "run"), ("bundle", "exec")}
HEREDOC_RE = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")
ASSIGN_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")


def tokenize(cmd):
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=";&|(){}!")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    lex.commenters = "#"
    toks = []
    for t in lex:
        toks.append(t)
    return toks


def split_heredocs(cmd):
    """Return (command text without heredoc bodies, [(feeding line, body), ...])."""
    lines = cmd.split("\n")
    out, bodies, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        m = HEREDOC_RE.search(line)
        if m:
            delim, body = m.group(2), []
            i += 1
            while i < len(lines) and lines[i].strip() != delim:
                body.append(lines[i])
                i += 1
            bodies.append((line, "\n".join(body)))
        i += 1
    return "\n".join(out), bodies


def segments(cmd):
    try:
        toks = tokenize(cmd)
    except ValueError:
        # Unbalanced quotes: fall back to a crude split so we still inspect it.
        toks = cmd.replace("\n", " ; ").split()
    seg = []
    for t in toks:
        if t in OPERATORS or set(t) <= set(";&|(){}!"):
            if seg:
                yield seg
            seg = []
        else:
            seg.append(t)
    if seg:
        yield seg


def normalize(seg):
    """Drop env assignments, wrappers and package runners so seg[0] is the real program."""
    seg = list(seg)
    changed = True
    while seg and changed:
        changed = False
        while seg and ASSIGN_RE.match(seg[0]):
            seg.pop(0)
            changed = True
        if seg and seg[0] == "env":
            j = 1
            while j < len(seg) and (seg[j].startswith("-") or ASSIGN_RE.match(seg[j])):
                j += 1
            if j < len(seg):  # `env FOO=1 cmd` -> cmd; bare `env` stays as a dump
                seg = seg[j:]
                changed = True
        if seg and os.path.basename(seg[0]) in WRAPPERS:
            seg = seg[1:]
            while seg and seg[0].startswith("-"):
                seg = seg[1:]
            changed = True
        if seg and seg[0] in RUNNERS:
            seg = seg[RUNNERS[seg[0]]:]
            while seg and seg[0].startswith("-"):
                seg = seg[1:]
            changed = True
        if len(seg) >= 2 and (seg[0], seg[1]) in TWO_WORD_RUNNERS:
            seg = seg[2:]
            while seg and seg[0].startswith("-"):
                seg = seg[1:]
            changed = True
    if seg:
        seg[0] = os.path.basename(seg[0]) if "/" in seg[0] and not seg[0].startswith("./") else seg[0]
    return seg


def touches_protected(seg, cfg):
    text = " ".join(seg)
    if not any(p in text for p in cfg["protect_paths"]):
        return False
    prog = seg[0]
    if prog in {"rm", "mv", "cp", "chmod", "chown", "truncate", "tee", "ln", "install", "dd", "unlink"}:
        return True
    if prog in {"sed", "perl", "ruby"} and any(a.startswith("-i") or a == "-pi" for a in seg[1:]):
        return True
    if prog == "git" and any(a in ("checkout", "restore", "rm", "mv", "apply") for a in seg[1:3]):
        return True
    return False


def check_segment(seg, cwd, cfg, raw_text, depth):
    seg = normalize(seg)
    if not seg:
        return
    prog = seg[0]
    text = " ".join(seg)

    # Nested shells: `bash -c "..."`, `eval "..."`.
    if prog in SHELLS:
        for i, a in enumerate(seg[1:], 1):
            if re.fullmatch(r"-[a-z]*c[a-z]*", a) and i + 1 < len(seg):
                check_command(seg[i + 1], cwd, cfg, depth + 1)
                break
    if prog == "eval":
        check_command(" ".join(seg[1:]), cwd, cfg, depth + 1)
    if prog == "xargs":
        rest = [a for a in seg[1:] if not a.startswith("-")]
        if rest:
            check_segment(rest, cwd, cfg, raw_text, depth + 1)

    # Guard self-protection: direct edits, and kit upgrades that would replace the guard.
    if re.search(r"(?:^|/)install\.py\b.*--upgrade", text):
        raise Blocked("a kit upgrade replaces the guard and the lanes; a human runs it", "MUST NOT 3")
    if touches_protected(seg, cfg):
        raise Blocked("this edits the guard or the agent settings, which only a human changes",
                      "MUST NOT 3")

    if prog == "git":
        check_git(seg, cwd, cfg)

    for rx, why in PUBLISH:
        if rx.search(text):
            raise Blocked(f"`{text[:80]}` {why}", "MUST NOT 3")

    for rx, why in SECRET_COMMANDS:
        if rx.search(text):
            raise Blocked(f"`{text[:80]}` {why}", "MUST NOT 4", HUMAN)

    if prog in FILE_READERS or prog in {"source", "."}:
        for a in seg[1:]:
            if a.startswith("-"):
                continue
            problem = secret_path_problem(a, cfg)
            if problem:
                raise Blocked(f"{problem}; secrets are sourced by path, never read", "MUST NOT 4", HUMAN)
    # Redirection reads: `< .env`.
    for m in re.finditer(r"<\s*([^\s<>|;&]+)", raw_text):
        problem = secret_path_problem(m.group(1), cfg)
        if problem:
            raise Blocked(f"{problem}; secrets are sourced by path, never read", "MUST NOT 4", HUMAN)

    for rx, why in cfg["never"]:
        if rx.search(text):
            raise Blocked(f"`{text[:80]}` {why}", "MUST NOT 3")
    for rx, why in cfg["human"]:
        if rx.search(text):
            raise Blocked(f"`{text[:80]}` {why}", "MUST 5", HUMAN)

    if prog in cfg["prod_tools"] and cfg["prod_re"].search(text):
        raise Blocked(f"`{prog}` against production is human-run (a read becomes a run request; "
                      "a write is never an agent's)", "MUST 5", HUMAN)


def check_command(cmd, cwd=None, cfg=None, depth=0):
    if cfg is None:
        cfg = load_config()
    if depth > 4:
        raise Blocked("command nests shells too deeply to inspect", "guard limit")
    text, bodies = split_heredocs(cmd)
    for feeding, body in bodies:
        first = normalize(next(segments(feeding), []) or [])
        if first and first[0] in SHELLS:
            check_command(body, cwd, cfg, depth + 1)
        elif first and first[0] in {"psql", "mysql", "sqlite3", "mongosh"} and cfg["prod_re"].search(feeding):
            raise Blocked("SQL fed to a production database is human-run", "MUST 5", HUMAN)
    for line in text.split("\n"):
        for seg in segments(line):
            check_segment(seg, cwd, cfg, line, depth)


# --- events -------------------------------------------------------------------

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def protected_file(path, cfg):
    p = path.replace("\\", "/")
    return any(pp.rstrip("/") in p for pp in cfg["protect_paths"])


def check_event(event):
    cfg = load_config()
    tool = event.get("tool_name") or ""
    tin = event.get("tool_input") or {}
    if isinstance(tin, str):
        try:
            tin = json.loads(tin)
        except ValueError:
            tin = {"_raw": tin}
    cwd = event.get("cwd")

    # Cursor beforeShellExecution sends the command at the top level.
    if tool in ("Bash", "Shell") or (not tool and "command" in event):
        check_command(tin.get("command") or event.get("command") or "", cwd, cfg)
        return
    # Cursor beforeReadFile / beforeTabFileRead send the path at the top level.
    if tool == "Read" or (not tool and "file_path" in event):
        path = tin.get("file_path") or tin.get("path") or event.get("file_path") or ""
        problem = secret_path_problem(path, cfg)
        if problem:
            raise Blocked(f"{problem}; secrets are sourced by path, never read", "MUST NOT 4", HUMAN)
        return
    if tool in EDIT_TOOLS:
        path = tin.get("file_path") or tin.get("notebook_path") or ""
        if protected_file(path, cfg):
            raise Blocked(f"`{path}` is part of the guard or the agent settings; only a human edits it",
                          "MUST NOT 3")
        problem = secret_path_problem(path, cfg)
        if problem and not re.search(r"\.(?:example|sample|template)$", path):
            raise Blocked(f"{problem}; agents never write secret files", "MUST NOT 4")
        return
    if not tool:
        return
    bare = tool.split("__")[-1] if tool.startswith("mcp__") else tool
    if any(rx.search(tool) or rx.search(bare) for rx in cfg["mcp_allow"]):
        return
    for rx in cfg["mcp_never"]:
        if rx.search(tool) or rx.search(bare):
            raise Blocked(f"MCP tool `{tool}` can write; agents use read-only tools only", "MUST NOT 3")
    for rx in cfg["mcp_human"]:
        if rx.search(tool) or rx.search(bare):
            raise Blocked(f"MCP tool `{tool}` reads a sensitive source", "MUST 5", HUMAN)
    if tool.startswith("mcp__") and cfg["prod_re"].search(json.dumps(tin)):
        raise Blocked(f"MCP tool `{tool}` called with a production target", "MUST 5", HUMAN)


def main():
    cursor = "--cursor" in sys.argv[1:]
    try:
        event = json.load(sys.stdin)
        check_event(event)
    except Blocked as b:
        msg = block_message(b)
        if cursor:
            print(json.dumps({"permission": "deny", "user_message": msg, "agent_message": msg}))
            sys.exit(0)
        print(msg, file=sys.stderr)
        sys.exit(2)
    except Exception as e:  # fail closed
        msg = f"Agent guard error ({type(e).__name__}: {e}); failing closed. A human should check .agent/hooks/guard.py."
        if cursor:
            print(json.dumps({"permission": "deny", "user_message": msg, "agent_message": msg}))
            sys.exit(0)
        print(msg, file=sys.stderr)
        sys.exit(2)
    if cursor:
        print("{}")
    sys.exit(0)


if __name__ == "__main__":
    main()
