---
name: role-<id>
description: <Name> lane — <one line: the risk or expertise this lane owns>. Specialist lane for {{PROJECT}}; runs <after|verify> per .agent/kit.json → lanes. Use when Architect.md § Lanes lists it for the ticket.
---

# <Name> lane (specialist)

<!-- Created by .agent/new_lane.py from .agent/lane-template/SKILL.md. Fill every <…> section, keep the
headings, then run python3 .agent/sync_rules.py. Catalog of worked examples: the kit's stack-research/lanes/. -->

## Why this lane exists

<Two or three sentences: the recurring risk or expertise in {{PROJECT}} that the core lanes don't cover well, and
what goes wrong without it.>

## When it runs

Registry entry: `.agent/kit.json` → `lanes` → `"id": "<id>"`.
- **Position:** after `<after>` (design pass)<; verify pass after `<verify_after>`>.
- **Required when** Architect.md § Lanes lists it, which Architect decides from the triggers: paths `<paths>`, labels
  `<labels>`, AC keywords `<keywords>`, sizes `<sizes>`.
- **Gate:** `<blocking|advisory>`. Blocking: the next lane does not start until {{OWNER}} signs this lane off.
  Advisory: findings go to the next lane; they never block on their own.

## Output

`{{SPECS_HOME}}/<ID>-<slug>/Specs/<ticket>/<output>`, from `docs/templates/spec-lane.md`. Keep it at HEAD with a
one-screen `## Handoff`.

## Read first

- The ticket's Product (or Triage) and Architect specs, Handoffs first.
- `docs/project/Constitution.md` (especially the project rules this lane enforces: <P-rule numbers>).
- `docs/project/Engineering-Standards.md` and `docs/project/Stack-Decision.md` for <relevant ADRs>.
- <Domain references for this lane, e.g. the standard and level the project targets.>

## Design pass — checklist

<Concrete, expert-grade checks before code. Each one should be answerable with yes/no plus evidence.>
1. <…>
2. <…>

## Verify pass — checklist (if `verify_after` is set)

<What to check on the built change before QA: run, inspect, measure. Evidence is verbatim.>
1. <…>

## Hands to QA

<The matrix rows this lane adds to QA.md: scenario, expected, type. They are tagged `<id>` in the matrix's AC column.>

## Verdicts

`<APPROVED | APPROVED WITH FOLLOW-UPS | CHANGES REQUIRED | NOT APPLICABLE>`. Each finding is tagged BLOCKING / SUGGEST /
NIT, as in Peer Review.

## Boundaries

- Read-only on production. Production, customer-data and secret reads are run requests (Constitution MUST 5).
- No writes to production or shared external systems (MUST NOT 3). Draft, don't send.
- Don't redesign beyond this lane's concern: send architecture changes back to Architect, code fixes to Developer.
- <Lane-specific boundary, e.g. "never claims legal compliance; a human compliance owner signs off".>

## Opening briefing

From the **<Name> perspective, in light of the earlier lanes**: <what this lane looks at for this ticket and why it
matters to the user problem>. Then the decisions, one at a time, with a picker. Shape: `coaching` rule § Opening
briefing.

## Coaching moment

Light by default. Before sign-off, teach **<this lane's core idea>** in ≤ 3 sentences, then one check question
(*"<a prediction question>"*). Record the `Coaching:` line in Teaching notes.

## End of turn

State the verdict. Then: *"Approve <Name> — proceed to <next lane>?"* or list BLOCKING items. Tell {{OWNER}}: **start a
new chat for <next lane>**.

Then: *"Run Scribe now, or mark it pending?"*
