---
type: bug
id: <ID>
tracker: {{TRACKER}}
status: active
severity: Sev_
created: <date>
updated: <date>
---

# <ID> — <title>

> Standalone defect. Workflow: `docs/process/Bug-Intake.md`

## At a glance

| | |
|---|---|
| **Verdict** | ⏳ In triage |
| **Severity** | Sev_ — _reason_ |
| **Sizing** | Quick / Standard / Complex |
| **Track** | Standard / Expedited (Sev1–2) |
| **Reporter** | |
| **Components** | |
| **Workaround deployed?** | no / yes — _what, and when_ |
| **Bad data already written?** | no / yes — _backfill scope_ |

## Symptom

_Observed vs expected, one short paragraph in plain language._

## Root cause

_One paragraph. Full evidence chain in [Triage](Specs/<ticket>/Triage.md)._

**Location:** `path/to/file:LINE`

## Fix

_Approach in plain language. Detail in [Architect](Specs/<ticket>/Architect.md)._

## Bug reproduction test (Constitution MUST 4)

| | |
|---|---|
| **Layer** | unit / integration / e2e / post-deploy |
| **Location** | |
| **Fails on unfixed code?** | ⏳ |
| **Passes on fixed code?** | ⏳ |

## Tickets

<!-- Only when triage fanned out into subtasks. Triage happens once, at the parent; each subtask starts at Architect. -->

| Ticket | Title | Status | Spec folder | Sizing |
|--------|-------|--------|-------------|--------|
| | | | | |

**Deploy order:** _A before B, and why._

## Lane status

| Lane | Spec | Status |
|------|------|--------|
| Triage | [Triage](Specs/<ticket>/Triage.md) | ⏳ |
| Architect | [Architect](Specs/<ticket>/Architect.md) | — _waived if Sev1/2_ |
| QA (repro test) | [QA](Specs/<ticket>/QA.md) | — |
| Developer | [Developer](Specs/<ticket>/Developer.md) | — |
| Peer Review | [Review](Specs/<ticket>/Review.md) | — |
| QA (verify) | [QA](Specs/<ticket>/QA.md) | — |

## Related

- [Open-Questions](Open-Questions.md) · [Learnings](Learnings.md) · [Sessions](Sessions/)
