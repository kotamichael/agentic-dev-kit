#!/usr/bin/env python3
"""Lint the kit repo before a commit or release.

  python3 scripts/check_kit.py

Checks:
  1. Every JSON file parses.
  2. Only the four install-time placeholders appear as {{...}}.
  3. The guard tests pass (run from the kit's own copy).
  4. A dry-run install into a temp dir succeeds and leaves no {{...}} behind.
  5. Optional private-term scan: if `.kit-private-terms` exists at the repo root
     (git-ignored; one case-insensitive regex per line, e.g. your company or
     colleagues' names), no tracked file may match. Keeps a public kit clean.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED = {"OWNER", "PROJECT", "SPECS_HOME", "TRACKER"}
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def files():
    for p in sorted(ROOT.rglob("*")):
        if p.is_file() and not (set(p.relative_to(ROOT).parts) & SKIP_DIRS):
            yield p


def main():
    problems = []

    for p in files():
        if p.suffix == ".json":
            try:
                json.loads(p.read_text())
            except ValueError as e:
                problems.append(f"bad JSON: {p.relative_to(ROOT)}: {e}")

    for p in files():
        if p.suffix not in {".md", ".json", ".py", ".mdc"} or p.name == "check_kit.py":
            continue
        for m in re.finditer(r"\{\{([A-Za-z_]+)\}\}", p.read_text()):
            if m.group(1) not in ALLOWED and p.name != "install.py":
                problems.append(f"unknown placeholder {{{{{m.group(1)}}}}} in {p.relative_to(ROOT)}")

    t = subprocess.run([sys.executable, "-I", str(ROOT / "kit/agent/hooks/test_guard.py")],
                       capture_output=True, text=True)
    if t.returncode != 0:
        problems.append("guard tests failed:\n" + (t.stdout + t.stderr)[-2000:])

    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init", "-q", "-b", "main", d], check=True)
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/install.py"), "--target", d,
                            "--owner", "Test Owner", "--project", "Test"], capture_output=True, text=True)
        if r.returncode != 0:
            problems.append("test install failed:\n" + (r.stdout + r.stderr)[-2000:])
        if "unrendered" in r.stdout:
            problems.append("test install left placeholders:\n" + r.stdout[-1000:])

    terms_file = ROOT / ".kit-private-terms"
    if terms_file.exists():
        terms = [t.strip() for t in terms_file.read_text().splitlines() if t.strip() and not t.startswith("#")]
        rx = re.compile("|".join(f"(?:{t})" for t in terms), re.I) if terms else None
        tracked = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                                 cwd=ROOT, capture_output=True, text=True).stdout.split()
        for rel in tracked:
            p = ROOT / rel
            if rx and p.is_file():
                try:
                    for n, line in enumerate(p.read_text().splitlines(), 1):
                        if rx.search(line):
                            problems.append(f"private term in {rel}:{n}")
                except UnicodeDecodeError:
                    pass

    if problems:
        print("check_kit: FAIL")
        for pr in problems:
            print(f"  - {pr}")
        return 1
    print("check_kit: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
