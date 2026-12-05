#!/usr/bin/env python3
"""Add, list or retire specialist lanes (UI/UX, security, financial correctness, ...).

  python3 .agent/new_lane.py add --id ui --name "UI/UX" --after architect --verify-after developer \
      --gate blocking --output UI.md --paths "src/components/**,src/pages/**" --labels ui \
      --keywords "screen,form,page" --sizes standard,complex --purpose "design fidelity and accessibility"
  python3 .agent/new_lane.py list
  python3 .agent/new_lane.py retire --id ui        # unregisters; moves the skill to .agent/retired-lanes/

`add` writes .agent/skills/role-<id>/SKILL.md from .agent/lane-template/SKILL.md, registers the lane in
.agent/kit.json → lanes, and runs sync_rules.py. Then fill the skill's <…> sections (the kit's
stack-research/lanes/ catalog has worked examples) and re-run sync_rules.py.

Core lanes (product, triage, architect, developer, reviewer, qa, scribe) can't be added or retired here.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AGENT = Path(__file__).resolve().parent
KIT_JSON = AGENT / "kit.json"
TEMPLATE = AGENT / "lane-template" / "SKILL.md"
CORE = ["product", "triage", "architect", "developer", "reviewer", "qa", "scribe"]
POSITIONS = ["product", "triage", "architect", "developer", "reviewer", "qa"]
SIZES = ["quick", "standard", "complex", "bug"]


def csv(s):
    return [x.strip() for x in (s or "").split(",") if x.strip()]


def load():
    return json.loads(KIT_JSON.read_text())


def save(kit):
    KIT_JSON.write_text(json.dumps(kit, indent=2) + "\n")


def sync():
    subprocess.run([sys.executable, "-I", str(AGENT / "sync_rules.py")], check=False)


def render_skill(e, purpose):
    t = TEMPLATE.read_text()
    trig = e["triggers"]
    fmt = lambda xs: ", ".join(f"`{x}`" for x in xs) if xs else "none"
    verify = e.get("verify_after")
    reps = {
        "<after|verify>": f"after {e['after']}" + (f", verify after {verify}" if verify else ""),
        "<; verify pass after `<verify_after>`>": f"; verify pass after `{verify}`" if verify else "",
        "<id>": e["id"],
        "<Name>": e["name"],
        "<after>": e["after"],
        "<blocking|advisory>": e["gate"],
        "<output>": e["output"],
        "`<paths>`": fmt(trig["paths"]),
        "`<labels>`": fmt(trig["labels"]),
        "`<keywords>`": fmt(trig["keywords"]),
        "`<sizes>`": fmt(e["sizes"]),
    }
    if purpose:
        reps["<one line: the risk or expertise this lane owns>"] = purpose
    for k, v in reps.items():
        t = t.replace(k, v)
    return t


def cmd_add(a):
    kit = load()
    lanes = kit.setdefault("lanes", [])
    lid = a.id.lower()
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,30}", lid):
        sys.exit("--id: lowercase letters, digits and dashes, e.g. ui, security, fin-ledger")
    if lid in CORE:
        sys.exit(f"`{lid}` is a core lane")
    if any(l["id"] == lid for l in lanes):
        sys.exit(f"lane `{lid}` already registered")
    for pos in [a.after] + ([a.verify_after] if a.verify_after else []):
        if pos not in POSITIONS and pos not in {l["id"] for l in lanes}:
            sys.exit(f"position `{pos}` must be a core lane ({', '.join(POSITIONS)}) or an existing specialist lane")
    sizes = csv(a.sizes) or ["standard", "complex"]
    if set(sizes) - set(SIZES):
        sys.exit(f"--sizes from {SIZES}")
    entry = {
        "id": lid,
        "name": a.name,
        "skill": f"role-{lid}",
        "after": a.after,
        **({"verify_after": a.verify_after} if a.verify_after else {}),
        "triggers": {"paths": csv(a.paths), "labels": csv(a.labels), "keywords": csv(a.keywords)},
        "gate": a.gate,
        "sizes": sizes,
        "output": a.output or f"{a.name.replace('/', '-').replace(' ', '-')}.md",
    }
    skill = AGENT / "skills" / entry["skill"] / "SKILL.md"
    if skill.exists():
        sys.exit(f"{skill} already exists; register it by hand in kit.json or pick another id")
    skill.parent.mkdir(parents=True)
    skill.write_text(render_skill(entry, a.purpose))
    lanes.append(entry)
    save(kit)
    print(f"added lane `{lid}` → {skill.relative_to(AGENT.parent)}; fill its <…> sections, then re-run sync")
    sync()


def cmd_list(_):
    lanes = load().get("lanes", [])
    if not lanes:
        print("no specialist lanes (core lanes only)")
    for l in lanes:
        t = l["triggers"]
        print(f"{l['id']:<12} {l['name']:<22} after {l['after']:<10} "
              f"{'verify after ' + l['verify_after'] if l.get('verify_after') else '':<22} {l['gate']:<9} "
              f"paths={t['paths']} labels={t['labels']} keywords={t['keywords']}")


def cmd_retire(a):
    kit = load()
    lanes = kit.get("lanes", [])
    match = [l for l in lanes if l["id"] == a.id]
    if not match:
        sys.exit(f"no lane `{a.id}`")
    dependents = [l["id"] for l in lanes if a.id in (l["after"], l.get("verify_after"))]
    if dependents:
        sys.exit(f"lanes {dependents} are positioned after `{a.id}`; move them first")
    kit["lanes"] = [l for l in lanes if l["id"] != a.id]
    save(kit)
    src = AGENT / "skills" / match[0]["skill"]
    if src.exists():
        dest = AGENT / "retired-lanes" / match[0]["skill"]
        dest.parent.mkdir(exist_ok=True)
        shutil.move(str(src), str(dest))
        print(f"moved {src.name} to {dest.relative_to(AGENT.parent)} (kept for history)")
    sync()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("--id", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--after", required=True)
    p.add_argument("--verify-after")
    p.add_argument("--gate", choices=["blocking", "advisory"], default="advisory")
    p.add_argument("--output")
    p.add_argument("--paths")
    p.add_argument("--labels")
    p.add_argument("--keywords")
    p.add_argument("--sizes")
    p.add_argument("--purpose")
    p.set_defaults(fn=cmd_add)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    r = sub.add_parser("retire")
    r.add_argument("--id", required=True)
    r.set_defaults(fn=cmd_retire)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
