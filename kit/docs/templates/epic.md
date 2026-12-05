---
type: epic
id: <ID>
tracker: {{TRACKER}}
status: active
created: <date>
updated: <date>
---

# <ID> — <title>

> Work folder: `{{SPECS_HOME}}/<ID>-<slug>/`. Intake: `docs/process/Epic-Intake.md`.

## Open questions (rollup)

→ Full list: [Open-Questions](Open-Questions.md)

**Blocking:**

**Non-blocking:**

**Deferred (POC OK):**

## Problem

_What pain exists today? Who is affected?_

## Approach

_High-level solution in plain language._

**Data path:** _source → … → destination_

## Tickets

| Ticket | Title | Status | Spec folder | Sizing (draft) | Start with |
|--------|-------|--------|-------------|----------------|------------|
| | | draft | [Specs/<ticket>](Specs/<ticket>/) | Quick / Standard / Complex | Product / Architect |

## Dependency graph

```mermaid
flowchart LR
  A[ticket A] --> B[ticket B]
```

_Note parallel lanes and deploy order._

## Acceptance criteria (epic level)

1.
2.

## Stakeholders

| Who | Role | Notes |
|-----|------|-------|
| | Business owner | |
| | Verifier | |
| | Other teams | See [Handoffs](Handoffs.md) |

## Retrospectives (scheduled)

| After | Required |
|-------|----------|
| First ticket merges | Yes |
| Second ticket merges | Optional |
| Epic closes | Yes |

Template: `docs/templates/retrospective.md`

## Related

- [Open-Questions](Open-Questions.md) · [Decisions](Decisions.md) · [Learnings](Learnings.md) · [Handoffs](Handoffs.md) · [Sessions](Sessions/)
- Constitution: `docs/project/Constitution.md`
