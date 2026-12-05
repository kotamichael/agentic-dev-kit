---
type: spec
lane: triage
ticket: <ticket>
status: draft
created: <date>
---

# Triage Spec — <ticket>

> **Purpose:** Establish *what is actually broken*, *why*, and *how bad* — before anyone designs a fix.
> Bug tickets only; replaces the Product spec. Workflow: `docs/process/Bug-Intake.md`.

## Handoff

- **Done:**
- **Next:**
- **BLOCKING:**
- **Read:**

## Verdict

**Status:** ⏳ In triage
<!-- CONFIRMED | CONFIRMED (CAUSE UNKNOWN) | CANNOT REPRODUCE | WORKS AS DESIGNED | DUPLICATE | ENVIRONMENT/DATA | NOT OURS -->

**Severity:** Sev_ — _(one line: why this severity)_

**Sizing:** Quick / Standard / Complex · **Architect waived?** yes (Sev1/2) / no

## Open questions

- [ ] **BLOCKING** —
- [ ] **NON-BLOCKING** —
- [ ] **DEFERRED (POC OK)** —

> An unreproduced bug is **always** BLOCKING.

## Resolved

## The defect

| | |
|---|---|
| **Reported by** | |
| **Observed** | _what actually happens_ |
| **Expected** | _what should happen, and per what — AC, contract, docs, prior release_ |
| **First seen** | |
| **Environment** | local / dev / staging / prod |

## Reproduction

**Reproduced:** yes / no

_Smallest deterministic path. Exact commands, fixture IDs, timestamps, environment. Someone else must be able to run it._

```
1.
2.
3.
```

**Artifact** — what a reviewer can re-run or re-query:

| Kind | Reference |
|------|-----------|
| Failing test | `path/to/test::name` |
| Log / metric query (with time window) | |
| Read-only SQL (aggregate) | |
| Fixture / record ID | _(note environment — dev IDs are not prod IDs)_ |

A prod reproduction is a run request (Constitution MUST 5): write it in [Run-Requests](Run-Requests.md); {{OWNER}} runs it.

**If not reproduced** — every attempt, so the next person doesn't repeat them:

| Tried | Result |
|-------|--------|
| | |

## Root cause

**Cause:** _the defect in code or config — not the symptom._

**Location:** `path/to/file:LINE`

**Why chain** — keep asking until the next answer is outside the diff. Evidence per step; a step without evidence is an open question.

| # | Why | Evidence |
|---|-----|----------|
| 1 | | |
| 2 | | |
| 3 | | |

**Ruled out:**

-

## Blast radius

| Question | Answer |
|---|---|
| Who / what is affected? | |
| Loud failure or silent corruption? | |
| **Is bad data already written?** | yes / no — if yes, a **backfill** is in scope as its own AC |
| Downstream consumers affected? | |
| Sibling call sites with the same flaw? | |
| Workaround available / deployed? | |
| Rate / volume | _n over period — cite the query_ |

> Silent corruption outranks loud failure at the same volume. A deployed workaround lowers severity; it doesn't close the ticket.

## Regression window

| | |
|---|---|
| **Last known good** | _commit / release / date_ |
| **First known bad** | |
| **Suspect change** | _PR / commit, or "unknown — always broken"_ |
| **How established** | `git log` / blame, CI and deploy history, first log occurrence, first human report |

## Fix constraints (not the fix)

_Boundaries the fix must respect — Architect (or Developer on Sev1/2) decides the approach._

-

## Handoff to QA — the bug reproduction test

_The reproduction above becomes row BRT in QA.md: it must fail before the fix and pass after (Constitution MUST 4)._

| Layer | File | Why that layer |
|-------|------|----------------|
| unit / integration / e2e / post-deploy | | |

**Substitute (only if no automated test can express it):** _the exact post-deploy probe, and why no test can._

## Research

| Source | Finding | Date |
|--------|---------|------|
| Ticket / linked issues | | |
| Logs / metrics | | |
| Code / git history | | |
| First report (channel · author · UTC · link — paraphrased) | | |

## Teaching notes

Coaching: light · covered _…_ · check _solid / shaky / skipped_ · revisit _…_ — see `docs/process/Coaching.md`

<!-- Standards proposal: <#N | new> · <rule that should have caught it> · evidence <link> -->

## Sign-off

| Phase | Status | Date | Notes |
|-------|--------|------|-------|
| Triage | ⏳ Draft | | |
| Architect | — | | _waived if Sev1/Sev2_ |

**To approve:** reply `Approved — proceed to Architect` (or `… to Developer` when Architect is waived).

## Links

- Bug rollup: [Bug](../../Bug.md) · Next: [Architect](Architect.md) · [QA](QA.md)
