---
type: spec
lane: architect
ticket: <ticket>
status: draft
created: <date>
---

# Slice plan — <ticket>

> **Owner:** Architect. Kept at HEAD. Rules: `docs/process/Slicing.md`

## Handoff

- **Done:**
- **Next:** part 1 Developer (new chat): read this file, [Architect](Architect.md), and the part-1 rows in [QA](QA.md)
- **BLOCKING:**

## Why sliced

_Which trigger fired: more than one deployable unit / est. prod LOC > ~400 / > ~4 h / independent AC clusters_

## Slices

| # | Tracker item | Goal (one behavior) | ACs / QA rows | Files | Est. prod LOC | Depends on | PR | Status | Actual prod LOC | Review rounds |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | _after approval_ | _foundation: types, schema, contracts_ | | | | — | | ⏳ | | |
| S2 | | | | | | S1 | | ⏳ | | |

<!-- Tracker items are created only after {{OWNER}} approves this plan. S-numbers are internal: PRs and the tracker say "part N of M". Per-slice spec folders: Specs/<ticket>/<item>-<slug>/ -->
<!-- Actuals filled by Scribe at merge: prod LOC excl. tests/generated; rounds = review passes. Feeds the retro. -->

## Cross-slice contracts

<!-- What later slices rely on. Changing one is an Architect decision → ../../Decisions.md -->

| Contract | Defined in | Relied on by | Shape / invariant |
|---|---|---|---|
| | S1 | S2 | |

## Merge and deploy order

1. S1 → integration branch
2. S2 → integration branch (branch from it after S1 merges; stacked PRs only once verified on this repo)
3. Integration QA → release

## Scope changes

<!-- New scope after a lane signs off on a slice = new slice by default. Record re-size checkpoints here and in Decisions.md -->

| Date | Change | Decision (new slice / folded — why) |
|---|---|---|
| | | |

## Links

- [Architect](Architect.md) · [QA](QA.md) · [Decisions](../../Decisions.md)
