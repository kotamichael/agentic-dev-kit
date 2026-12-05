# Lanes: core and specialist

{{PROJECT}} always has the seven **core lanes**: Product, Triage (bugs only), Architect, Developer, Peer Review, QA
and Scribe. Some projects carry a recurring risk or need an expertise the core lanes don't cover well, such as UI
fidelity and accessibility, money handling, security, privacy, regulated domains, performance, or model evals. Those
get a **specialist lane**: a skill with its own checklist, gate and spec, inserted into the chain only on the tickets
that need it.

The roster for this project is the generated always-on rule `.agent/rules/lanes.md`. The registry is `.agent/kit.json`
→ `lanes`.

## When to add one

Add a specialist lane when **all** of these hold:

- The risk recurs: many tickets will touch it, not one.
- It needs a checklist the core lanes would run shallowly. "Peer Review should also think about X" is usually a sign
  that X needs its own lane.
- A miss is expensive: lost money, a security or privacy incident, an inaccessible product, a failed audit, a
  regression users notice.

**Don't add one** for a one-off concern. That's a QA row, or a Constitution P-rule that Peer Review enforces. Lane
sprawl costs a chat and a sign-off per ticket, so aim for **0–3 specialist lanes**. Retire one that keeps coming back
*not needed*.

## Anatomy

| Field (`kit.json` → `lanes[]`) | Meaning |
|---|---|
| `id`, `name`, `skill` | `ui`, `"UI/UX"`, `role-ui`. The skill lives at `.agent/skills/role-ui/SKILL.md` |
| `after` | The lane it runs after: a core lane (`product`, `triage`, `architect`, `developer`, `reviewer`, `qa`) or another specialist lane. A **design pass** usually goes after `architect`; a review-style lane after `developer` or `reviewer` |
| `verify_after` | Optional second touchpoint: a **verify pass** on the built change, e.g. after `developer`, before Peer Review |
| `triggers` | `paths` (globs the diff touches), `labels` (tracker labels), `keywords` (words in the AC) that make the lane required |
| `gate` | `blocking`: the next lane waits for {{OWNER}}'s sign-off. `advisory`: findings feed the next lane and never block alone |
| `sizes` | Which sizes it applies to (`quick`, `standard`, `complex`, `bug`). A path trigger fires on any size |
| `output` | The spec file it writes in `Specs/<ticket>/`, from `docs/templates/spec-lane.md` |

```
Standard, with a UI lane (after architect, verify after developer) and a security lane (after reviewer):

Product → Architect → UI/UX → QA matrix → Developer → UI/UX (verify) → Peer Review → Security → QA
```

## How a ticket uses them

1. **Architect decides.** Architect.md § Lanes lists every registered specialist lane as *required*, naming the trigger
   that fired, or *not needed*, with a one-line reason. When unsure, mark it required.
2. Each required lane runs in a **new chat** at its position and writes its spec, ending with a verdict.
3. A **blocking** lane's sign-off is needed before the next lane starts. Peer Review and QA treat a missing sign-off on
   a required blocking lane as **BLOCKING**.
4. Rows a lane hands to QA join the ticket's single QA matrix, tagged with the lane id.
5. If scope grows into a lane's triggers after Architect signed off, Architect re-checks § Lanes.

## Managing lanes

```bash
python3 .agent/new_lane.py add --id ui --name "UI/UX" --after architect --verify-after developer \
  --gate blocking --output UI.md --paths "src/components/**" --labels ui --keywords "screen,form" \
  --purpose "design fidelity, states and accessibility"
python3 .agent/new_lane.py list
python3 .agent/new_lane.py retire --id ui          # unregisters; the skill moves to .agent/retired-lanes/
```

`add` creates the skill from `.agent/lane-template/SKILL.md` and registers it. **Then fill the skill's `<…>`
sections:** why it exists, the design-pass and verify-pass checklists, what it hands to QA, its boundaries and its
teaching moment. The kit's `stack-research/lanes/` catalog has worked examples. Run `python3 .agent/sync_rules.py`
afterwards; it also validates the registry, and `--check` fails if a skill and the registry disagree.

Adding or retiring a lane is a process change: {{OWNER}} approves it, and it gets a Decisions.md entry.

## Core lanes stay

Core lanes aren't removed per project. They scale down instead: Quick waives Product, Sev1/2 waives Architect, Peer
Review is optional on small Quick changes, and coaching can be dialed to off.
