---
type: spec
lane: architect
ticket: <ticket>
status: draft
created: <date>
---

# Architect Spec — <ticket>

> **Purpose:** Decide *where*, *in what order*, and *which patterns to mirror*. Requires Product sign-off (or Triage on bugs), or explicit deferrals.

## Handoff

<!-- One screen, kept at HEAD. Superseded rounds → History.md · bulky output → Evidence/ -->

- **Done:**
- **Next:**
- **BLOCKING:**
- **Read:**

## Open questions

- [ ] **BLOCKING** —
- [ ] **NON-BLOCKING** —
- [ ] **DEFERRED (POC OK)** —

## Resolved

## Sizing

**Quick | Standard | Complex** — _one line why._ Product waived? yes / no (Quick only — then derive AC from the ticket here).

## Prerequisites

- [ ] Product (or Triage) approved: [Product](Product.md)
- [ ] All **BLOCKING** questions resolved or explicitly deferred

## Components touched

| Repo / package / module | Path | Action |
|------|-------------|--------|
| | | add / modify / remove |

## Data path

```mermaid
flowchart LR
  A[entry point] --> B[component] --> C[(store)]
```

## Behavior delta (brownfield)

<!-- What changes vs the current system — skip for greenfield -->

| Operation | Behavior |
|-----------|----------|
| **ADDED** | |
| **MODIFIED** | |
| **REMOVED** | |

## Shared state: every writer and every reader

<!-- For any table, file, cache, queue or API resource that gains writes or changes shape. -->

| Resource | Writers (and what can run concurrently) | Readers (and how they match: key, format, ordering) |
|---|---|---|
| | | |

_Add QA rows for one write-then-read through each existing reader and one concurrent write per writer._

## Reference pattern

**Mirror:** _(existing module / file; greenfield: the Stack-Decision and Engineering-Standards entry)_

**Why:** _(1–2 sentences)_

## Design decisions (→ ../../Decisions.md)

1. _Decision · alternative rejected · why_
2.

## Contracts and deploy order

_APIs, schemas, migrations, flags, config: what must ship first, and is each step backward compatible?_

## Test strategy

<!-- Layers and vocabulary from docs/project/Engineering-Standards.md § Test layers -->

| Layer | Files / scope | Command | Runs in CI? |
|-------|---------------|---------|-------------|
| unit | | | |
| integration | | | |
| e2e | | | |
| post-deploy | | | n/a |

## Risks

| Risk | Impact | Mitigation |
|------|--------|------------|
| | | |

## Lanes

<!-- Every specialist lane in the `lanes` rule (.agent/kit.json → lanes). Required = a trigger fired; name it.
When unsure, mark it required. Rules: docs/process/Lanes.md. Delete this table if the project has none. -->

| Specialist lane | Required? | Trigger that fired / reason not needed | Gate |
|---|---|---|---|
| | required / not needed | | blocking / advisory |

**Chain for this ticket:** _e.g. Product → Architect → UI/UX → QA matrix → Developer → UI/UX (verify) → Peer Review → QA_

## Slicing

<!-- Standard/Complex only. Rules: docs/process/Slicing.md -->

| Measure | Estimate |
|---------|----------|
| Mergeable / deployable units | |
| Production LOC (excl. tests, generated) | |
| Focused human hours | |
| Independent AC clusters | |

**Call:** _Sliced into N → [Slices](Slices.md)_ · or · _Not sliced — reason: …_

## Research

| Source | Finding | Date |
|--------|---------|------|
| Existing code / sibling module | | |
| Library or framework docs (version) | | |
| Checked fact (schema, version, deployed state) — evidence line | | |

## Teaching notes

Coaching: light · covered _…_ · check _solid / shaky / skipped_ · revisit _…_ — see `docs/process/Coaching.md`

-

## Sign-off

| Phase | Status | Date | Notes |
|-------|--------|------|-------|
| Product | — | | |
| Architect | ⏳ Draft | | |

**To approve:** reply `Approved — proceed to Developer` (QA matrix draft first on Standard/Complex).

## Links

- Product: [Product](Product.md) · Next: [Developer](Developer.md) · QA: [QA](QA.md) · Decisions: [Decisions](../../Decisions.md)
