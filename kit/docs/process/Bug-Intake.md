---
type: process
version: 1.0
---

# Bug Intake

> **Purpose:** how a defect moves from "something is broken" to a verified fix. Triage lane, severity gate,
> and the bug reproduction test. Part of [Workflow](Workflow.md).

## When to use

- A {{TRACKER}} ticket of type **Bug** is assigned to you
- Something is broken in an environment and you're about to start digging
- A feature ticket turns out to be a defect in disguise

For a new body of feature work, use [Epic-Intake](Epic-Intake.md). For a normal feature ticket, start at
Product (or Architect, if Quick).

---

## Why bugs need their own chain

A feature ticket starts with a **requirement**. A bug ticket starts with an **unknown**.

You can't write acceptance criteria, size the work, or design tests for a fix until you know what is
actually broken and why — and the reporter's stated cause is often not the real one. So the Product lane is
**replaced**, not skipped, by a lane whose whole job is to close that unknown: **Triage**.

Two rules follow, and they are the substance of this document:

1. **Reproduce before you diagnose; diagnose before you fix.**
2. **The reproduction becomes a failing test that gates the merge.** A test that doesn't fail before the fix
   didn't reproduce the bug — it just agrees with the patch.

Both are established practice (bug reproduction tests in program repair; hypothesis-and-timebox debugging);
see [Why](Why.md).

---

## The chain

```
   Sev1 / Sev2 (expedited):
   Triage ─► Developer ─► QA (repro + verify) ─► release
   Architect waived · peer review async · post-deploy verification blocking

   Sev3 / Sev4 (standard):
   Triage ─► Architect ─► QA repro test ─► Developer ─► Peer Review ─► Human LGTM ─► QA verify ─► release
```

| Lane | On a bug | Output |
|---|---|---|
| ~~Product~~ | **Replaced by Triage** — the report is the AC | — |
| **Triage** | Reproduce, root-cause, severity, blast radius, regression window | `Triage.md` |
| Architect | Fix approach, blast-radius containment, backfill decision | `Architect.md` |
| QA (draft) | **Bug reproduction test first**, then the regression matrix | `QA.md` |
| Developer | Minimal fix against the failing test | `Developer.md` |
| Peer Review | Does the test actually fail without the fix? Is the fix at the root cause? | `Review.md` |
| QA (verify) | Repro test now passes; regression and post-deploy rows | `QA.md` |
| Scribe | Session note and Learnings — bugs are the richest source of learnings | `Sessions/` |

**Fresh chat per lane** matters even more here: a chat that proposed a fix is the worst possible judge of
whether the fix addresses the root cause.

---

## Severity

Set in Triage, explicitly, with a one-line reason. Severity drives the chain, not how urgent it feels.

| Sev | Test | Chain |
|---|---|---|
| **Sev1** | Production down, or user-facing data actively wrong with no workaround. Damage ongoing | Expedited |
| **Sev2** | Production degraded — a subset of users affected, work silently dropped, a consumer blocked. Damage accumulating but bounded | Expedited |
| **Sev3** | Wrong behavior with a workaround, or non-production only. No accumulating damage | Standard |
| **Sev4** | Cosmetic, cleanup, low impact | Standard (or backlog) |

**Two adjustments that are easy to get wrong:**

- **Silent corruption outranks loud failure** at the same volume. A crash gets noticed; a job quietly
  writing wrong values does not, and every hour adds rows to the eventual backfill.
- **A deployed workaround lowers severity but does not close the ticket.** It stops the bleeding, which
  buys the root-cause fix a normal chain. Record the workaround in Triage.md so nobody re-triages the masked
  symptom.

### Expedited track (Sev1/Sev2)

Still a **PR through CI** — never a hotfix pushed straight to a protected branch. Promote normally if the
integration branch is releasable; if it carries work that can't ship, a Sev1/2 is reason enough to ask the
release owner for a cherry-picked release branch ([Release](Release.md)).

**Waived:** the Architect spec (record the waiver in Triage.md) and *synchronous* peer review — the reviewer
runs after merge and findings become follow-ups. Coaching goes off while the incident is live; offer a
walkthrough afterwards.

**Never waived:** the bug reproduction test, QA verification, the release scope audit, and post-deploy
verification.

---

## The bug reproduction test (the gate)

> **A bug fix does not merge without a test that fails on the unfixed code and passes on the fixed code.**

This is Constitution **MUST 4**. In practice:

| Who | Does |
|---|---|
| **Triage** | Produces the reproduction and names the test layer it belongs in |
| **QA** | Writes it as row 1 of the matrix, marked **BRT**, *before* Developer starts |
| **Developer** | Runs it on the unfixed code, records that it **failed** (pastes the output in Developer.md), then fixes until it passes. If it passes before any change, it doesn't reproduce the bug: stop and go back to Triage |
| **Peer Review** | Confirms the test genuinely exercises the defect — not a test written afterwards to match the patch. Missing pre-fix failure output is BLOCKING |
| **QA verify** | Confirms both directions are evidenced |

**When no unit, integration or end-to-end test can express it** — an infrastructure defect, a cache
topology bug, a deploy-order race — say so in Triage.md and substitute a **documented post-deploy
reproduction**: the exact log query, probe command, or read-only SQL that showed the bug, re-run after
deploy. Substituting is a judgment call that gets written down; skipping is not available. If the probe
reads production or another sensitive source, it's a **run request** ([Live-Reads](Live-Reads.md)), and the
before and after are {{OWNER}}'s answers.

**Bad data already written?** Then a backfill is in scope and is its own AC. Triage's "how many bad rows"
query becomes QA's before/after backfill check. Production data changes follow [Release](Release.md) §
Production data changes.

---

## Layout

A standalone bug gets its own work folder, same shape as an epic but thinner:

```
{{SPECS_HOME}}/<ID>-<slug>/
├── Bug.md                 ← report, verdict, severity, root-cause summary, fix status
├── Open-Questions.md
├── Learnings.md
├── Specs/<ticket>/
│   ├── Triage.md
│   ├── Architect.md       ← omit when waived (Sev1/Sev2)
│   ├── Developer.md
│   ├── Review.md
│   └── QA.md
└── Sessions/
```

If the bug belongs to an existing epic, nest the spec folder in that epic and skip `Bug.md`.

### When triage fans out

Deep bugs often need more than one deployable change. Then:

- `Bug.md` carries the **ticket table** and the **deploy order**.
- **Triage happens once, at the parent.** Sub-issues don't re-triage.
- Each sub-issue runs its own chain starting at **Architect**.
- The **bug reproduction test** belongs to whichever sub-issue makes the observed symptom go away; the
  others still need their own regression coverage.
- A fan-out sub-issue that is Standard and over the slice triggers is sliced like any ticket
  ([Slicing](Slicing.md)), as siblings if the tracker can't nest.

---

## Copy-paste agent prompt

In a new chat — not a Developer or QA chat:

```
Triage: <ticket> — follow docs/process/Bug-Intake.md and /role-triage (@role-triage in Cursor).

1. Pull the ticket from {{TRACKER}} (report, steps, expected vs actual, links, comments, sub-issues)
2. Scaffold {{SPECS_HOME}}/<ID>-<slug>/ per Bug-Intake § Layout
3. Reproduce — smallest deterministic path; record environment, fixtures, timestamps, exact commands
4. Root cause with evidence for each step; say what you ruled out
5. Severity Sev1–4 with a reason; blast radius, including whether bad data is already written
6. Regression window — git log on the suspect path, deploy history, first log occurrence, first human report
7. Verdict + sizing; say whether Architect is waived
8. Name where the bug reproduction test should live and hand it to QA
9. Session note in Sessions/

Do not design or write the fix. Read-only against every environment.
Production, secrets, customer data: write run requests for me; don't run them.
Tell me which lane and which new chat comes next.
```

---

## Triage checklist

### Phase 1 — Pull the report
- [ ] Ticket: description, steps, expected vs actual, environment, reporter
- [ ] **Comments and sub-issues** — bugs accumulate context outside the description
- [ ] Linked tickets — duplicate? Regression from a recent merge?
- [ ] Any workaround already deployed? Record it; it changes severity and the repro steps
- [ ] **The conversation behind the ticket.** Bugs usually start in chat or email; the ticket is a summary.
      Find the first report: exact wording, first timestamp (a regression-window input), workarounds people
      posted, others who hit it (a blast-radius input). A chat message is a *report*, not evidence —
      reproduce it anyway
- [ ] Prior art: `Learnings.md`, past sessions, similar code

### Phase 2 — Reproduce
- [ ] Smallest deterministic path; exact commands
- [ ] Target environment named (fixtures differ between environments)
- [ ] Evidence artifact: a failing test (ideal), a log query, a probe's output, or read-only SQL for a
      stored-state defect. A production artifact is a run request
- [ ] **If not reproduced:** every attempt recorded, BLOCKING open question raised

### Phase 3 — Diagnose
- [ ] Root cause located to `file:line`, with evidence for each step in the why-chain
- [ ] Hypotheses **ruled out**, written down
- [ ] Reporter's stated cause confirmed or explicitly contradicted
- [ ] Constitution check — was a MUST rule violated, and is that the bug?

### Phase 4 — Size the damage
- [ ] Severity Sev1–4 + reason
- [ ] Blast radius: who, how loud, what downstream; sibling call sites with the same defect
- [ ] **Is bad data already written?** Count it with a read-only aggregate, not an estimate. If > 0, backfill
      is its own AC
- [ ] Rate/volume from your observability tool
- [ ] Regression window: last known good, first known bad, suspect change — or "unknown, always broken" when
      that's the honest answer

### Phase 5 — Hand off
- [ ] Verdict: CONFIRMED · CONFIRMED (CAUSE UNKNOWN) · CANNOT REPRODUCE · WORKS AS DESIGNED · DUPLICATE ·
      ENVIRONMENT/DATA · NOT OURS
- [ ] Sizing; Architect waived or not
- [ ] Reproduction test layer named for QA
- [ ] Fan-out decided, with deploy order, if the fix is multi-change
- [ ] Session note
- [ ] **New chat** for the next lane

---

## What bug intake is not

| Don't | Why |
|---|---|
| Write the fix | Triage closes the unknown; Architect and Developer close the gap |
| Mutate anything, anywhere | Read-only lane (MUST NOT 3); sensitive reads are run requests (MUST 5) |
| Trust the reporter's root cause | It's a hypothesis with a human attached. Verify it |
| Skip the repro because the cause "looks obvious" | The obvious cause and the real one diverge most often on bugs that look easiest |
| Fix adjacent problems found while digging | MUST 1, minimal diff. File them as follow-ups |
| Close a Sev1 at the workaround | The workaround isn't the fix; it buys the fix a normal chain |
| Close with "probably X" | An unverified cause is a BLOCKING open question |
