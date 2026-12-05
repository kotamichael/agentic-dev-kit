#!/usr/bin/env python3
"""Handoff check: run the project's checks and write a report a lane can paste.

Constitution MUST 7: checks pass before handoff, and the report is pasted in
Developer.md. "No report, not done."

  python3 .agent/hooks/handoff_check.py run      run every check in .agent/kit.json
  python3 .agent/hooks/handoff_check.py status   print the last report's header
  python3 .agent/hooks/handoff_check.py hook     Stop hook (Claude Code; add --cursor for Cursor)

kit.json:
  "checks": [{"name": "lint", "cmd": "npm run lint"}, {"name": "unit", "cmd": "npm test"}],
  "check_timeout_s": 900,
  "handoff_on_stop": false,
  "docs_only_globs": ["*.md", "docs/*"]

The report lives in .agent/reports/handoff-<branch>.txt (git-ignored). Its first
line is the header the Peer Review lane compares with the PR head:
  Handoff check · <UTC> · <repo> @ <sha> (<branch>) · tree <fingerprint>
"""
import datetime as dt
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AGENT_DIR = HERE.parent
KIT_JSON = AGENT_DIR / "kit.json"
REPORTS = AGENT_DIR / "reports"
TAIL_LINES = 60


def git(*args, cwd=None):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def repo_root():
    return Path(git("rev-parse", "--show-toplevel", cwd=AGENT_DIR) or AGENT_DIR.parent)


def load_kit():
    try:
        return json.loads(KIT_JSON.read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"handoff check: cannot read {KIT_JSON}: {e}")


def branch(root):
    return git("symbolic-ref", "--short", "HEAD", cwd=root) or git("rev-parse", "--short", "HEAD", cwd=root) or "detached"


def changed_files(root):
    out = git("status", "--porcelain", cwd=root)
    return [line[3:].split(" -> ")[-1] for line in out.splitlines() if line]


def fingerprint(root):
    h = hashlib.sha256()
    h.update(git("rev-parse", "HEAD", cwd=root).encode())
    h.update(git("diff", "HEAD", "--binary", cwd=root).encode())
    for f in sorted(changed_files(root)):
        p = root / f
        if p.is_file():
            try:
                h.update(f.encode() + p.read_bytes())
            except OSError:
                pass
    return h.hexdigest()[:12]


def report_path(root):
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", branch(root))
    return REPORTS / f"handoff-{safe}.txt"


def run_checks(root, kit):
    checks = kit.get("checks") or []
    timeout = kit.get("check_timeout_s", 900)
    sha = git("rev-parse", "--short", "HEAD", cwd=root) or "no-commits"
    fp = fingerprint(root)
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    header = f"Handoff check · {now} · {root.name} @ {sha} ({branch(root)}) · tree {fp}"
    lines, details, ok = [header], [], True
    if not checks:
        ok = False
        lines.append("no checks configured in .agent/kit.json — add them (bootstrap step 5)")
    for c in checks:
        name, cmd = c.get("name", "?"), c.get("cmd", "")
        start = dt.datetime.now()
        try:
            p = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True, timeout=timeout)
            code, out = p.returncode, (p.stdout + p.stderr)
        except subprocess.TimeoutExpired as e:
            code, out = 124, f"timed out after {timeout}s\n{(e.stdout or '')}{(e.stderr or '')}"
        secs = (dt.datetime.now() - start).total_seconds()
        status = "PASS" if code == 0 else f"FAIL (exit {code})"
        ok = ok and code == 0
        lines.append(f"  {name:<14} {status:<16} {secs:6.1f}s   $ {cmd}")
        if code != 0:
            tail = "\n".join(out.strip().splitlines()[-TAIL_LINES:])
            details.append(f"--- {name} (last {TAIL_LINES} lines) ---\n{tail}")
    lines.append(f"RESULT: {'PASS' if ok else 'FAIL'}")
    text = "\n".join(lines + ([""] + details if details else [])) + "\n"
    REPORTS.mkdir(parents=True, exist_ok=True)
    report_path(root).write_text(text)
    return ok, text, fp


def last_report(root):
    p = report_path(root)
    return p.read_text() if p.exists() else ""


def docs_only(root, kit):
    globs = kit.get("docs_only_globs", ["*.md", "docs/*"])
    files = changed_files(root)
    return bool(files) and all(any(fnmatch.fnmatch(f, g) for g in globs) for f in files)


def cmd_hook(cursor):
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    root, kit = repo_root(), load_kit()
    quiet = (lambda: print("{}")) if cursor else (lambda: None)
    if not kit.get("handoff_on_stop") or event.get("stop_hook_active"):
        quiet()
        return 0
    if not changed_files(root) or docs_only(root, kit):
        quiet()
        return 0
    prev = last_report(root)
    fp = fingerprint(root)
    if prev and f"tree {fp}" in prev.splitlines()[0] and "RESULT: PASS" in prev:
        quiet()  # already passed on exactly this tree
        return 0
    ok, text, _ = run_checks(root, kit)
    if ok:
        quiet()
        return 0
    msg = ("Handoff check failed on your changes. Fix the cause (never by weakening a test, "
           "loosening lint/CI config, or adding a suppression; Constitution MUST NOT 2), then stop again.\n\n"
           + text[:6000])
    if cursor:
        print(json.dumps({"followup_message": msg}))
        return 0
    print(msg, file=sys.stderr)
    return 2


def main():
    args = sys.argv[1:]
    cmd = args[0] if args else "run"
    root = repo_root()
    if cmd == "run":
        ok, text, _ = run_checks(root, load_kit())
        print(text)
        print(f"report: {report_path(root)}")
        return 0 if ok else 1
    if cmd == "status":
        rep = last_report(root)
        if not rep:
            print("no report for this branch — run: python3 .agent/hooks/handoff_check.py run")
            return 1
        head = rep.splitlines()
        print(head[0])
        print(next((line for line in head if line.startswith("RESULT:")), "RESULT: ?"))
        current = fingerprint(root)
        if f"tree {current}" not in head[0]:
            print("stale: the working tree changed since this report; re-run before pasting it")
        return 0
    if cmd == "hook":
        return cmd_hook("--cursor" in args)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
