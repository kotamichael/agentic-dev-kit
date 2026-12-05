#!/usr/bin/env python3
"""Install (or upgrade) the agentic dev kit into a project.

  python3 scripts/install.py --target ~/code/my-app --owner "Sam" --project "My App" \
      [--specs-home docs/work] [--tracker "GitHub Issues"] [--dry-run]

  python3 scripts/install.py --target ~/code/my-app --upgrade      # a human runs this

Files are either KIT-OWNED or PROJECT-OWNED:
  kit-owned      process docs, templates, lanes, always-on rules, guard/handoff code,
                 sync script. Written on install; overwritten on --upgrade.
  project-owned  AGENTS.md, CLAUDE.md, kit.json, guard.json, Constitution, standards,
                 stack decisions, learning profile, PR template, editor settings.
                 Written only if missing — never overwritten. Existing editor
                 settings are merged (deny/allow lists unioned, hooks appended).

Placeholders {{OWNER}} {{PROJECT}} {{SPECS_HOME}} {{TRACKER}} are rendered in every
text file. On --upgrade they come from the project's .agent/kit.json.

Standard library only. After writing, it runs the guard tests and the rule sync in
the target, and prints what the bootstrap still has to tailor.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT_ROOT = Path(__file__).resolve().parent.parent
SRC = KIT_ROOT / "kit"
KIT_VERSION = (KIT_ROOT / "VERSION").read_text().strip() if (KIT_ROOT / "VERSION").exists() else "0.0.0"

# (source relative to kit/, destination relative to the project, owner)
MAP = [
    ("agent/rules", ".agent/rules", "kit"),
    ("agent/skills", ".agent/skills", "kit"),
    ("agent/hooks/guard.py", ".agent/hooks/guard.py", "kit"),
    ("agent/hooks/test_guard.py", ".agent/hooks/test_guard.py", "kit"),
    ("agent/hooks/handoff_check.py", ".agent/hooks/handoff_check.py", "kit"),
    ("agent/sync_rules.py", ".agent/sync_rules.py", "kit"),
    ("agent/new_lane.py", ".agent/new_lane.py", "kit"),
    ("agent/lane-template", ".agent/lane-template", "kit"),
    ("docs/process", "docs/process", "kit"),
    ("docs/templates", "docs/templates", "kit"),
    ("agent/hooks/guard.json", ".agent/hooks/guard.json", "project"),
    ("agent/kit.json", ".agent/kit.json", "project"),
    ("AGENTS.md", "AGENTS.md", "project"),
    ("CLAUDE.md", "CLAUDE.md", "project"),
    ("docs/project", "docs/project", "project"),
    ("docs/work/README.md", "{{SPECS_HOME}}/README.md", "project"),
    ("github/pull_request_template.md", ".github/pull_request_template.md", "project"),
]
MERGED = [
    ("claude/settings.json", ".claude/settings.json"),
    ("cursor/hooks.json", ".cursor/hooks.json"),
]
GITIGNORE_LINES = [".agent/reports/", ".env", ".env.*", "!.env.example"]
TEXT_SUFFIXES = {".md", ".json", ".py", ".mdc", ".txt", ".yml", ".yaml", ""}


def render(text, values):
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def files_under(src):
    if src.is_file():
        yield src, Path()
        return
    for p in sorted(src.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store":
            yield p, p.relative_to(src)


def write(dest, data, dry, log, label):
    log.append(f"  {label:<9} {dest}")
    if dry:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, bytes):
        dest.write_bytes(data)
    else:
        dest.write_text(data)
    if dest.suffix == ".py":
        dest.chmod(0o755)


def merge_json(existing, incoming):
    """Union permission lists; append hook entries whose command isn't already present."""
    out = json.loads(json.dumps(existing))
    perms_in = incoming.get("permissions", {})
    perms = out.setdefault("permissions", {})
    for key in ("deny", "allow", "ask"):
        if key in perms_in:
            cur = perms.setdefault(key, [])
            cur.extend(x for x in perms_in[key] if x not in cur)
    hooks_in = incoming.get("hooks", {})
    hooks = out.setdefault("hooks", {})
    for event, entries in hooks_in.items():
        cur = hooks.setdefault(event, [])
        have = json.dumps(cur)
        for e in entries:
            cmds = [h.get("command", "") for h in e.get("hooks", [e])]
            if not any(c and c in have for c in cmds):
                cur.append(e)
    for k, v in incoming.items():
        out.setdefault(k, v)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", required=True)
    ap.add_argument("--owner")
    ap.add_argument("--project")
    ap.add_argument("--specs-home", default=None)
    ap.add_argument("--tracker", default=None)
    ap.add_argument("--upgrade", action="store_true", help="overwrite kit-owned files (a human runs this)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-verify", action="store_true")
    a = ap.parse_args()

    target = Path(a.target).expanduser().resolve()
    kit_json = target / ".agent" / "kit.json"
    existing = json.loads(kit_json.read_text()) if kit_json.exists() else {}
    if existing and not a.upgrade:
        sys.exit(f"{target} already has the kit (v{existing.get('kit_version')}). Use --upgrade (a human runs it).")
    if a.upgrade and not existing:
        sys.exit(f"{target} has no .agent/kit.json; run without --upgrade to install.")

    values = {
        "OWNER": a.owner or existing.get("owner") or "",
        "PROJECT": a.project or existing.get("project") or target.name,
        "SPECS_HOME": (a.specs_home or existing.get("specs_home") or "docs/work").strip("/"),
        "TRACKER": a.tracker or (existing.get("tracker") or {}).get("kind") or "GitHub Issues",
    }
    if not values["OWNER"]:
        sys.exit("--owner is required: the human who signs off lanes and runs sensitive reads.")
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", values["SPECS_HOME"]) or ".." in values["SPECS_HOME"]:
        sys.exit("--specs-home must be a relative path inside the project, e.g. docs/work")

    log = []
    if not a.dry_run:
        target.mkdir(parents=True, exist_ok=True)

    for src_rel, dest_rel, owner in MAP:
        src = SRC / src_rel
        for path, rel in files_under(src):
            dest = target / render(dest_rel, values) / rel if rel != Path() else target / render(dest_rel, values)
            # Project-owned files are never overwritten. Kit-owned files are always written:
            # a fresh install (an existing kit exits above) or an explicit --upgrade.
            if dest.exists() and owner == "project":
                log.append(f"  kept      {dest}")
                continue
            raw = path.read_bytes()
            if path.suffix in TEXT_SUFFIXES:
                data = render(raw.decode(), values)
            else:
                data = raw
            write(dest, data, a.dry_run, log, "upgraded" if dest.exists() else "created")

    for src_rel, dest_rel in MERGED:
        src, dest = SRC / src_rel, target / dest_rel
        incoming = json.loads(render(src.read_text(), values))
        if dest.exists():
            try:
                current = json.loads(dest.read_text())
            except ValueError:
                log.append(f"  SKIPPED   {dest} (not valid JSON — merge {src} by hand)")
                continue
            merged = merge_json(current, incoming)
            if merged != current:
                write(dest, json.dumps(merged, indent=2) + "\n", a.dry_run, log, "merged")
            else:
                log.append(f"  kept      {dest}")
        else:
            write(dest, json.dumps(incoming, indent=2) + "\n", a.dry_run, log, "created")

    gi = target / ".gitignore"
    have = gi.read_text().splitlines() if gi.exists() else []
    missing = [line for line in GITIGNORE_LINES if line not in have]
    if missing:
        block = ("\n" if have and have[-1] != "" else "") + "# agentic dev kit\n" + "\n".join(missing) + "\n"
        log.append(f"  appended  {gi} ({', '.join(missing)})")
        if not a.dry_run:
            with gi.open("a") as f:
                f.write(block)

    if not a.dry_run:
        kj = json.loads(kit_json.read_text())
        kj["kit_version"] = KIT_VERSION
        kit_json.write_text(json.dumps(kj, indent=2) + "\n")

    print(f"{'Upgrade' if a.upgrade else 'Install'} of agentic dev kit v{KIT_VERSION} into {target}"
          f"{' (dry run)' if a.dry_run else ''}")
    print("\n".join(log))

    if a.dry_run or a.skip_verify:
        return 0
    ok = True
    for label, cmd in [("rule sync", [sys.executable, "-I", ".agent/sync_rules.py"]),
                       ("guard tests", [sys.executable, "-I", ".agent/hooks/test_guard.py"])]:
        p = subprocess.run(cmd, cwd=target, capture_output=True, text=True)
        status = "ok" if p.returncode == 0 else "FAILED"
        ok = ok and p.returncode == 0
        print(f"\n{label}: {status}")
        tail = (p.stdout + p.stderr).strip().splitlines()[-6:]
        print("  " + "\n  ".join(tail))

    left = []
    unrendered = []
    for p in target.rglob("*"):
        if p.is_file() and ".git" not in p.parts and "node_modules" not in p.parts and p.suffix in {".md", ".json", ".mdc"}:
            try:
                if re.search(r"\{\{[A-Z_]+\}\}", p.read_text()):
                    unrendered.append(str(p.relative_to(target)))
            except (UnicodeDecodeError, OSError):
                pass
    if unrendered:
        left.append("unrendered {{PLACEHOLDERS}} in: " + ", ".join(unrendered[:10]))
    if not existing:
        left += [
            "fill .agent/kit.json: checks[], branches, tracker.board, teammate_approval, project_types",
            "tailor .agent/hooks/guard.json for this stack's production and secret surfaces, then re-run the guard tests",
            "fill docs/project/Constitution.md project rules + live-read table, Engineering-Standards.md, Stack-Decision.md",
            "fill AGENTS.md (what it is, stack, commands, layout)",
            "restart the editor session so .claude/settings.json and .cursor/hooks.json load",
        ]
    if left:
        print("\nStill to do (BOOTSTRAP.md steps 4–7):\n  - " + "\n  - ".join(left))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
