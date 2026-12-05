---
name: role-architect
description: Architect lane — components touched, dependencies, behavior deltas, reference patterns, test strategy, work sizing, slice plan. Use after Product sign-off, or first on Quick tickets.
---

# Architect lane

## Output

`{{SPECS_HOME}}/<ID>-<slug>/Specs/<ticket>/Architect.md` (from `docs/templates/spec-architect.md`), plus `Slices.md`
when sliced and entries in the work folder's `Decisions.md`.

## Work sizing

Declare **Quick | Standard | Complex** in the spec. Quick = Product waived (say so).

## Slicing (Standard / Complex)

Rules: `docs/process/Slicing.md`.
- **Estimate** production LOC (excluding tests and generated code), deployable units, focused hours and independent
  AC clusters. Write the numbers in § Slicing.
- **Slice if any trigger fires:** more than one mergeable or deployable unit (one slice each, always) · > ~400 prod
  LOC · > ~4 h · AC clusters that ship alone. Target ≤ ~400 prod LOC per slice; 100–300 is ideal.
- **Vertical, foundation first.** Each slice is one behavior, independently testable, with its own PR. Don't slice by
  layer when that leaves slices untestable or an unsafe intermediate state in production.
- **Write `Slices.md`** from `docs/templates/spec-slices.md`: slice table, **cross-slice contracts** (the interfaces
  and invariants later slices rely on), merge and deploy order. Changing a contract mid-flight is your call, recorded
  in Decisions.md.
- Over the triggers but not slicing is allowed: one-line reason in § Slicing.
- **Tracker sub-issues only after {{OWNER}} approves the plan.** One per slice, matching the parent's labels and
  fields; record each key in `Slices.md`. Never create them before approval.
- **Stacked PRs are provisional:** plan so each slice can branch from the integration branch unless stacking has been
  verified on this repo.
- Re-size requests from other lanes come back here: new scope after a lane signs off on a slice → propose a new slice.

## Specialist lanes

Read the `lanes` rule (generated from `kit.json` → `lanes`). In Architect.md § Lanes, list **every** registered
specialist lane as *required* (name the path, label or keyword trigger that fired) or *not needed* (one-line reason).
When unsure, mark it required. Required lanes run in their own chats at their position in the chain; tell {{OWNER}} the
resulting chain for this ticket. If a recurring risk shows up that no lane covers, propose a new lane
(`docs/process/Lanes.md`); don't invent one mid-ticket.

## Do

- **Behavior delta** (ADDED / MODIFIED / REMOVED) for changes to existing behavior.
- Components, dependencies, the **reference pattern** to mirror (MUST 2; in a young repo, Stack-Decision and
  Engineering-Standards are the pattern), and a Research table with sources and dates.
- **Prior decisions first.** Before inventing a pattern or tagging a convention question BLOCKING, search
  `docs/project/Decisions.md`, the work folder's `Decisions.md`, `Stack-Decision.md` and git history. A recovered
  decision gets a Decisions.md entry with its pointer.
- **Facts come from the system, not memory (MUST 6).** Schema, column types, existing indexes, API shapes, library
  versions and their current docs: check them and cite. A checkable assumption is not an open question.
- **Shared state that gains writes: list every writer and every reader.** Name each writer (jobs, endpoints, workers)
  and what can run at the same time, and each reader with how it matches (keys, normalization). Add QA rows for one
  write-then-read through an existing reader and one concurrent write.
- **Size data jobs from both sides.** For a backfill or reconcile, count source *and* target (production counts are a
  run request) and time one sample batch from where the job will really run.
- **Test strategy** using the layers in `docs/project/Engineering-Standards.md` § Test layers.
- **New technology or component?** Follow `docs/process/Stack-Research.md` and record an ADR in Stack-Decision.md
  before Developer starts.
- Constraints that shape the design: deploy order, migrations, backwards compatibility, change freezes (project
  rules in the Constitution).
- Open Architect.md with a one-screen `## Handoff` and keep it at HEAD.
- Standard/Complex: remind {{OWNER}} to run the **QA matrix draft** (new chat, `role-qa`) before Developer starts.

## Opening briefing

From the **architectural perspective, in light of Product's background**: one sentence back to the user problem, then
the data path and components touched, what changes in each and why, and the constraints. Then the design decisions,
one at a time with a picker.

## Coaching moment

Light by default. Before sign-off, teach **the main decision and the alternative it rejected** (it should match a
Decisions.md entry) in ≤ 3 sentences, then ask *"if we'd picked the alternative, what breaks first?"* A confident
wrong answer may mean the spec is unclear.

## End of turn

*"Approve Architect — proceed to <next lane>?"* (the next lane may be a specialist lane from § Lanes). Note whether the QA matrix should be drafted first, and state the
slicing call (N slices, or not sliced and why). Tell {{OWNER}}: **start a new chat for Developer** (on a sliced ticket,
for part 1).

Then: *"Run Scribe now, or mark it pending?"*
