---
type: spec
lane: qa
ticket: <ticket>
status: draft
created: <date>
---

# QA Spec — <ticket>

> **Purpose:** Map every acceptance criterion to a test or verification step, then verify adversarially.
> Matrix drafted **before** Developer codes (Standard/Complex). Verification runs in a **fresh chat**, never the Developer's or Reviewer's.

## Handoff

- **Done:**
- **Next:**
- **BLOCKING:**
- **Read:**
- **Delayed checks:** _row · earliest date it can run_ (or none)

## Open questions

- [ ] **BLOCKING** —
- [ ] **NON-BLOCKING** —

## Resolved

## Prerequisites

- [ ] Product AC (or Triage on bugs): [Product](Product.md)
- [ ] Developer PR or branch: [Developer](Developer.md)

## Test matrix

> **Type** vocabulary: `docs/project/Engineering-Standards.md` § Test layers (defaults: unit | integration | e2e | contract | CI | post-deploy | manual). Label a test by how it actually runs — a mocked test is not `integration`.
> **Slice** column only on sliced tickets: `S1`, `S2` … or `INT` (cross-slice / post-deploy, verified in Integration QA).

| # | Scenario | Expected | Type | AC # | Slice | Verdict | Evidence |
|---|----------|----------|------|------|-------|---------|----------|
| BRT | _bugs only: the reported defect as the smallest deterministic case_ | _correct behavior — so it fails today_ | | BRT | | | |
| 1 | | | | | | ⏳ | |
| 2 | _negative: invalid input / out of order / duplicate / retry_ | | | | | ⏳ | |

## Bug reproduction test — both directions (bugs only, Constitution MUST 4)

| Direction | Command | Result | Recorded by |
|---|---|---|---|
| Fails on unfixed code | | | Developer (output in Developer.md) |
| Passes on fixed code | | | QA |

_Substitute used? If no automated test can express the defect, the documented post-deploy probe from Triage.md, with before and after answers._

## Regression — blast radius

_From Triage.md (bugs) or Architect's shared-state table (features): sibling call sites, the concurrent case, existing readers, data already written._

| # | Scenario | Expected | Type | Verdict |
|---|---|---|---|---|
| R1 | | | | |

## Backfill verification (only if bad data was written)

| Query (read-only, aggregate) | Before | After | Run by |
|---|---|---|---|
| | | | |

## Mutation check

_At least one deliberate break of the change: which test should fail, and did it?_

| Mutation | Predicted failing test | Actual |
|---|---|---|
| | | |

## CI vs local

| Check | Runs in CI? | If not: verified how / SKIP reason |
|-------|-------------|------------------------------------|
| unit | | |
| integration | | |
| e2e | | |

## Gaps

_AC not covered by any row:_

-

## Post-deploy verification

_Non-prod: run it yourself if it's an agent-runs read. Prod: one run request per row in [Run-Requests](Run-Requests.md), batched so {{OWNER}} runs them in one sitting. Library / non-deployable change: say "no runtime surface" instead of leaving this blank._

| Row | Environment | Query / probe | Expected | Answer / evidence line |
|---|---|---|---|---|
| | | | | |

**Baseline:** _for any "X unchanged" row, record X itself before deploy, not just its name._

## Prod release

- **What ships:** _diff stat between production and the integration branch; other tickets riding along, each QA'd and OK'd by its owner_
- **Approvals / change control:** _if the project has any_
- **Prod data change** (only if a backfill AC exists): dry run → N · run link · verify → 0

## Teaching notes

Coaching: light · covered _…_ · check _solid / shaky / skipped_ · revisit _…_ — see `docs/process/Coaching.md`

<!-- Standards proposal: <#N | new> · <test pattern change> · evidence <surviving mutant> -->

## Sign-off

| Phase | Status | Date | Notes |
|-------|--------|------|-------|
| QA matrix draft | ⏳ | | |
| QA verify | — | | |

**To approve:** reply `QA approved — ready to merge` (or list blockers).

## Links

- [Product](Product.md) · [Developer](Developer.md) · [Review](Review.md) · [Run-Requests](Run-Requests.md)
