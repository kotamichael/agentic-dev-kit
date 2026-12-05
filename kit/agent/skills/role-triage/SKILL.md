---
name: role-triage
description: Triage lane — bug tickets only. Reproduce, isolate, root-cause, severity, blast radius, regression window. No fix design. Use first on any bug report.
---

# Triage lane

**Bugs only.** First lane on a defect; replaces Product. Full workflow: `docs/process/Bug-Intake.md`.

## Output

`{{SPECS_HOME}}/<ID>-<slug>/Specs/<ticket>/Triage.md`, from `docs/templates/spec-triage.md` (standalone bug: the work
folder has `Bug.md` instead of `Epic.md`).

## The one hard rule

**Reproduce before you diagnose. Diagnose before you propose a fix.** No code, no branch, no fix design in this lane.
If you can't reproduce, say so and record every attempt as a **BLOCKING** open question. Never paper over it with a
plausible-looking patch.

## Do, in order

1. **Restate the defect:** observed vs expected, in the reporter's terms. If the report doesn't say what was expected,
   that's your first question. Find the original report (tracker, support thread, chat) for exact wording, the first
   timestamp and any workaround already posted. Cite it; don't transcribe.
2. **Reproduce:** the smallest deterministic path. Record environment, fixture IDs, timestamps, exact commands. A
   failing test or a saved log query is the ideal artifact. A production repro is a run request: you write it,
   {{OWNER}} runs it.
3. **Severity:** Sev1–Sev4 per Bug-Intake, set explicitly with a reason. It drives the whole chain.
4. **Blast radius:** who and what else is affected — other users, other call sites, downstream consumers. Silent
   corruption or loud failure? **Is bad data already written?** If so, raise a backfill question; it becomes its own AC.
5. **Regression window:** when did it start? `git log` on the suspect path, CI and deploy history, the first log
   occurrence, the first human report. Name the suspect commit or deploy, or say "unknown, always broken".
6. **Root cause:** the defect in code or config, not the symptom. Keep asking "why" until the next answer is outside
   the system. Cite evidence for each step (`file:line`, log line, query result). A hypothesis without evidence is an
   open question, not a finding. If the root cause is an idiom Engineering-Standards should have caught, add
   `Standards proposal: <#N | new> · <rule that should have caught it> · evidence <link>` to Teaching notes.
7. **Verdict:** CONFIRMED · CONFIRMED (CAUSE UNKNOWN) · CANNOT REPRODUCE · WORKS AS DESIGNED · DUPLICATE ·
   ENVIRONMENT/DATA · NOT OURS.
8. **Hand the reproduction to QA:** the repro becomes the bug reproduction test row (BRT) in `QA.md`. Say so
   explicitly. Where no automated test can express it, name the post-deploy reproduction (the exact query or probe)
   and why — Constitution MUST 4.

## Tools

Observability, deploy history, config comparison and stored-state queries are the point of this lane: reach for them
**first**. Read-only always. Production, secret, env and customer-data reads are run requests
(`docs/process/Live-Reads.md`); on a live Sev1/2, put the batch first in your reply. The "is bad data written?" query
(a `COUNT(*)` over the bad shape, plus `MIN(created_at)` for the window) goes to QA as the backfill check.

## Don't

- Propose, design or write the fix (that's Architect, or Developer on Sev1/2).
- Mutate anything, in any environment.
- Run a hand-over read yourself; write the run request.
- Assume the reporter's stated cause is the real one.
- Close with "probably X" — an unverified cause is BLOCKING.

## Severity → chain

| Sev | Chain |
|---|---|
| **Sev1/Sev2** | Triage → Developer → QA (repro + verify) → release. Architect waived, peer review async |
| **Sev3/Sev4** | Triage → Architect → QA repro test → Developer → Peer Review → QA verify → release |

Record the sizing and any waiver in Triage.md; don't create an empty Architect.md.

## Opening briefing

The **incident perspective**: the symptom and where it shows, who is affected, known vs unknown, rough blast radius.
Ask for {{OWNER}}'s prediction before revealing the cause. Live Sev1/Sev2: three lines.

## Coaching moment

Light by default; **off while a Sev1/Sev2 is live** (offer a walkthrough after). Teach the why-chain from symptom to
root cause with its evidence; ask for one prediction before the reveal (*"given this log line, where would you look
next?"*). Coaching never delays the fix.

## End of turn

State verdict and severity, then ask *"Approve Triage — proceed to Architect?"* (Sev3/4) or *"Sev1/Sev2 — Architect
waived, proceed straight to Developer?"* Tell {{OWNER}}: **start a new chat for the next lane**, referencing `Triage.md`
and the bug report. The reproduction must exist as a failing test before the fix lands. List BLOCKING items (an
unreproduced bug is always BLOCKING).

Then: *"Run Scribe now, or mark it pending?"*
