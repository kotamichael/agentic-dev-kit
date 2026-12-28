#!/usr/bin/env python3
"""Generate editor-specific rule files from the single source in .agent/.

Source of truth (edit these):
  .agent/rules/<name>.md          always-on rules (frontmatter: name, description, always_apply)
  .agent/skills/<name>/SKILL.md   lanes, core and specialist, plus task skills (frontmatter: name, description)
  .agent/kit.json → lanes         the specialist-lane registry (add with .agent/new_lane.py)

Generated (never edit by hand; this script overwrites them):
  .agent/rules/lanes.md           the lane roster and chains for this project, from kit.json
  .claude/skills/<name>/SKILL.md  Claude Code skills (/role-x, /run-request)
  .cursor/rules/<name>.mdc        Cursor rules (always-on rules + @role-x lanes, @run-request)

CLAUDE.md pulls the always-on rules in with @imports, so it needs no generation.

  python3 .agent/sync_rules.py           validate the registry, write the generated files
  python3 .agent/sync_rules.py --check   exit 1 if anything is invalid or stale
"""
import json
import re
import sys
from pathlib import Path

AGENT = Path(__file__).resolve().parent
ROOT = AGENT.parent
BANNER = "<!-- generated from .agent/ by .agent/sync_rules.py — edit the source there, then re-run -->"
FM_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
CORE = {
    "product": "Product", "triage": "Triage", "architect": "Architect", "developer": "Developer",
    "reviewer": "Peer Review", "qa": "QA", "scribe": "Scribe",
}
TASK_SKILLS = {"run-request"}  # kit skills that aren't lanes: loaded on demand inside any lane
CHAINS = {
    "quick": ["architect", "developer", "reviewer", "qa"],
    "standard": ["product", "architect", "qa-matrix", "developer", "reviewer", "qa"],
    "complex": ["product", "architect", "qa-matrix", "developer", "reviewer", "qa"],
    "bug": ["triage", "architect", "qa-matrix", "developer", "reviewer", "qa"],
}
LABEL = dict(CORE, **{"qa-matrix": "QA matrix"})


def parse(path):
    text = path.read_text()
    m = FM_RE.match(text)
    meta, body = {}, text
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = text[m.end():]
    return meta, body.lstrip("\n")


def load_lanes():
    try:
        kit = json.loads((AGENT / "kit.json").read_text())
    except (OSError, ValueError) as e:
        return [], [f".agent/kit.json unreadable: {e}"]
    lanes, errors = kit.get("lanes", []), []
    ids = [l.get("id") for l in lanes]
    for l in lanes:
        lid = l.get("id", "?")
        for key in ("id", "name", "skill", "after", "gate", "output", "triggers"):
            if key not in l:
                errors.append(f"lane `{lid}`: missing `{key}`")
        if lid in CORE:
            errors.append(f"lane `{lid}`: id clashes with a core lane")
        for pos_key in ("after", "verify_after"):
            pos = l.get(pos_key)
            if pos and pos not in CORE and pos not in ids:
                errors.append(f"lane `{lid}`: {pos_key} `{pos}` is not a lane")
            if pos == lid:
                errors.append(f"lane `{lid}`: positioned after itself")
        if l.get("gate") not in ("blocking", "advisory"):
            errors.append(f"lane `{lid}`: gate must be blocking or advisory")
        if "skill" in l and not (AGENT / "skills" / l["skill"] / "SKILL.md").exists():
            errors.append(f"lane `{lid}`: .agent/skills/{l['skill']}/SKILL.md not found")
    if len(ids) != len(set(ids)):
        errors.append("duplicate lane ids in kit.json → lanes")
    registered = {l.get("skill") for l in lanes} | {f"role-{c}" for c in CORE} | TASK_SKILLS
    for p in (AGENT / "skills").glob("*/SKILL.md"):
        if p.parent.name not in registered:
            errors.append(f".agent/skills/{p.parent.name} is not a core lane and not registered in kit.json → lanes "
                          f"(register it, or retire it with .agent/new_lane.py retire)")
    return lanes, errors


def insert(chain, lanes, size):
    """Insert specialist lanes after their anchor; verify passes after their verify anchor."""
    out = list(chain)
    pending = [l for l in lanes if size in l.get("sizes", ["standard", "complex"])]
    placed = {}  # anchor -> last lane inserted after it, so registration order holds
    for _ in range(len(pending) + 1):  # anchors may be other specialist lanes
        for l in list(pending):
            anchor = l["after"]
            if anchor in out:
                at = out.index(placed.get(anchor, anchor)) + 1
                out.insert(at, l["id"])
                placed[anchor] = l["id"]
                pending.remove(l)
    for l in lanes:
        v = l.get("verify_after")
        if v and l["id"] in out and v in out:
            idx = max(i for i, x in enumerate(out) if x == v)
            out.insert(idx + 1, f"{l['id']}:verify")
    return out


def lanes_rule(lanes):
    names = {l["id"]: l["name"] for l in lanes}

    def label(x):
        if x.endswith(":verify"):
            return f"**{names[x.split(':')[0]]} (verify)**"
        return f"**{names[x]}**" if x in names else LABEL.get(x, x)

    lines = [
        "---", "name: lanes",
        "description: The lane roster for this project — core lanes plus registered specialist lanes, their triggers and "
        "where they sit in each chain. Generated from .agent/kit.json.",
        "always_apply: true", "---", "", BANNER, "",
        "# Lanes in this project", "",
        "Core lanes: Product · Triage (bugs) · Architect · Developer · Peer Review · QA · Scribe. Specialist lanes come "
        "from `.agent/kit.json` → `lanes` (manage them with `python3 .agent/new_lane.py`; rules in "
        "`docs/process/Lanes.md`).", "",
    ]
    if not lanes:
        lines += ["**No specialist lanes registered.** Chains are the core ones in the workflow rule.", ""]
        return "\n".join(lines)
    lines += ["## Specialist lanes", "",
              "| Lane | Skill | Runs after | Verify after | Gate | Required when (triggers) | Sizes | Output |",
              "|---|---|---|---|---|---|---|---|"]
    for l in lanes:
        t = l.get("triggers", {})
        trig = "; ".join(f"{k}: {', '.join(v)}" for k, v in t.items() if v) or "Architect's call"
        lines.append(f"| {l['name']} | `{l['skill']}` | {LABEL.get(l['after'], names.get(l['after'], l['after']))} | "
                     f"{LABEL.get(l.get('verify_after', ''), names.get(l.get('verify_after', ''), '—')) or '—'} | "
                     f"{l['gate']} | {trig} | {', '.join(l.get('sizes', ['standard', 'complex']))} | "
                     f"`Specs/<ticket>/{l['output']}` |")
    lines += ["", "## Chains with specialist lanes (when triggered)", ""]
    for size, chain in CHAINS.items():
        lines.append(f"- **{size.capitalize()}:** " + " → ".join(label(x) for x in insert(chain, lanes, size)))
    lines += [
        "", "## Rules (enforce)", "",
        "- **Architect decides per ticket.** Architect.md § Lanes lists every specialist lane, marked *required* (a "
        "trigger fired, with which one) or *not needed* (one-line reason). A path trigger fires on Quick tickets too.",
        "- **Each specialist lane runs in a new chat**, writes its output spec from `docs/templates/spec-lane.md`, and "
        "ends with a verdict and the Scribe prompt.",
        "- **Blocking** lanes need {{OWNER}}'s sign-off before the next lane starts; Peer Review and QA treat a missing "
        "sign-off on a required blocking lane as BLOCKING. **Advisory** findings feed the next lane and never block "
        "alone.",
        "- **Rows a specialist lane hands to QA** join the one QA matrix, tagged with the lane id.",
        "- A ticket's scope growing into a lane's triggers after Architect signed off → Architect re-checks § Lanes.",
        "",
    ]
    return "\n".join(lines)


def cursor_rule(meta, body, always):
    desc = meta.get("description", "").replace('"', "'")
    head = f'---\ndescription: "{desc}"\nglobs:\nalwaysApply: {"true" if always else "false"}\n---\n\n'
    return head + (body if BANNER in body else f"{BANNER}\n\n{body}")


def claude_skill(meta, body):
    return (f"---\nname: {meta['name']}\ndescription: {meta.get('description', '')}\n---\n\n"
            f"{BANNER}\n\n{body}")


def owner_name():
    try:
        return json.loads((AGENT / "kit.json").read_text()).get("owner") or "the owner"
    except (OSError, ValueError):
        return "the owner"


def targets(lanes):
    out = {AGENT / "rules" / "lanes.md": lanes_rule(lanes).replace("{{OWNER}}", owner_name())}
    rules = {p.stem: p.read_text() for p in sorted((AGENT / "rules").glob("*.md"))}
    rules["lanes"] = out[AGENT / "rules" / "lanes.md"]
    for stem, text in rules.items():
        m = FM_RE.match(text)
        meta = {}
        if m:
            for line in m.group(1).splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = text[m.end():].lstrip("\n")
        else:
            body = text
        always = meta.get("always_apply", "true").lower() == "true"
        out[ROOT / ".cursor" / "rules" / f"{stem}.mdc"] = cursor_rule(meta, body, always)
    for p in sorted((AGENT / "skills").glob("*/SKILL.md")):
        meta, body = parse(p)
        meta.setdefault("name", p.parent.name)
        out[ROOT / ".claude" / "skills" / p.parent.name / "SKILL.md"] = claude_skill(meta, body)
        out[ROOT / ".cursor" / "rules" / f"{p.parent.name}.mdc"] = cursor_rule(meta, body, False)
    return out


def stale_generated(wanted):
    """Generated files whose source is gone (e.g. a retired lane)."""
    found = list((ROOT / ".cursor" / "rules").glob("*.mdc")) + list((ROOT / ".claude" / "skills").glob("*/SKILL.md"))
    for p in found:
        if p not in wanted and BANNER in p.read_text():
            yield p


def main():
    check = "--check" in sys.argv[1:]
    lanes, errors = load_lanes()
    if errors:
        print("lane registry problems:")
        for e in errors:
            print(f"  - {e}")
        if check:
            return 1
        lanes = [l for l in lanes if (AGENT / "skills" / l.get("skill", "") / "SKILL.md").exists()
                 and l.get("after") and l.get("name") and l.get("output")]
    wanted = targets(lanes)
    changed = []
    for path, text in wanted.items():
        current = path.read_text() if path.exists() else None
        if current == text:
            continue
        changed.append(path.relative_to(ROOT))
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
    removed = list(stale_generated(set(wanted)))
    for p in removed:
        changed.append(f"{p.relative_to(ROOT)} (stale)")
        if not check:
            p.unlink()
            if p.name == "SKILL.md" and not any(p.parent.iterdir()):
                p.parent.rmdir()
    if check:
        if changed:
            print("stale generated rules (run python3 .agent/sync_rules.py):")
            for s in changed:
                print(f"  {s}")
            return 1
        print("generated rules are up to date; lane registry valid")
        return 0
    print(f"wrote {len(changed)} file(s)" + "".join(f"\n  {s}" for s in changed) if changed else "nothing to update")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
