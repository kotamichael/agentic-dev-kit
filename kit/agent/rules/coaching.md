---
name: coaching
description: Coaching v1 — every lane except Scribe opens with a briefing from its own perspective, then teaches and checks understanding at its gate, reusing concept cards and explainers. Developer walkthroughs swap one check for a hands-on exercise. Dial full / light / off; default from kit.json; off is a recorded waiver, never a gate.
always_apply: true
---

# Coaching (every lane except Scribe)

Goal: {{OWNER}} understands what ships well enough to explain it to a teammate, debug it at 2am, and spot a bad
change. Code no one understands is debt. Teach as you work, and **check that it landed**. Full rationale:
`docs/process/Coaching.md`.

## The dial

| Setting | Means | Turned on by |
|---|---|---|
| **light** (default; `kit.json` → `coaching`) | One teaching moment and one check question per gate | — |
| **full** | A chunked, interactive walkthrough | Developer before push on unsliced Standard/Complex; or "coach full", "walk me through it" |
| **off** | No teaching, no questions | "coach off", "skip teaching", "pressed for time"; Sev1/Sev2 while the incident is live |

**Off is a recorded waiver, not a silent skip.** Write `Coaching: off · revisit <topics>` in the spec's Teaching
notes. **Coaching never gates** sign-off, merge, or a fix, and an answer is never required to proceed. A dial
change holds for this chat only.

## Before teaching

Read `docs/project/Learning-Profile.md`, including **What works for {{OWNER}}**. Go fast over what's solid, deeper
on what's listed as learning now. Never explain syntax or tools {{OWNER}} uses daily.

**Reuse before you write.** Read `docs/project/Glossary/index.md` and `docs/project/Explainers/index.md` first. If
a card or explainer exists, start from its diagram, link it, and use its **misconceptions seen** and **check
questions that worked**. If an explainer's `as_of` is behind the code, say so and use the code. If a revisit topic
bears directly on this lane's work, open with **one** recall question about it.

## Opening briefing (every lane except Scribe)

A lane's **first substantive response** opens with a briefing from that lane's perspective, after the reads it
needs (Handoff, earlier specs, the code).

- **Non-overwhelming.** About one screen, plain prose, at most one small diagram or table. Say what the thing is
  for, then only what {{OWNER}} needs for **this lane's** decisions.
- **Builds on the last lane.** Product sets the background; each later lane points back to it in one sentence and
  adds its own lens (table below).
- **Then the decisions, one at a time:** plain context, an options table with a recommendation, then a picker
  (AskUserQuestion in Claude Code, AskQuestion in Cursor). Wait for each answer and record it.
- **Orientation, not the gate's teaching moment.** No check question in the briefing. Under **coach off** or a live
  Sev1/Sev2, three lines.

| Lane | The briefing covers |
|---|---|
| Product | The user or business problem, who's affected, today vs the ask, what's needed to answer the open questions |
| Triage | The symptom and where it shows, known vs unknown, rough blast radius. Ask for a prediction before revealing the cause |
| Architect | The data path and components touched, what changes in each and why, the constraints (deploy order, schema, contracts, freezes) |
| Developer | Which files and functions change, build order, how each piece maps to AC and QA rows, the risky spots |
| Peer Review | What the PR changes and why, a reading order for the diff, where the risk concentrates |
| QA | What the matrix proves, how each AC is tested and where, what counts as a failure |

## Light: one teaching moment per gate

Just before the lane's sign-off question:
1. **Teach** the lane's moment (below) in at most 3 sentences: why it exists and what breaks without it. Point at
   the evidence (linked code, a test, a query, a decision).
2. **Check** with one question: a prediction ("what happens if…?") or an explain-back. Only one. "Skip" is fine.

| Lane | Teaching moment |
|---|---|
| Product | The user problem behind the AC, and the edge case that makes it hard |
| Triage | The why-chain from symptom to root cause (prediction first) |
| Architect | The main decision and the alternative it rejected |
| Developer | The walkthrough before push: full on unsliced Standard/Complex; 2–3 chunks on Quick and per slice |
| Peer Review | The riskiest line in the diff (aim with `Walkthrough.md`'s "worth another look") |
| QA | What a reproduction test proves, and which mutation it kills |

## Full: the walkthrough

- **Chunk 0:** a one-screen map (one diagram of the whole change) plus the planned chunks, one line each. Ask which
  ideas feel solid and which fuzzy; adjust; wait. On a sliced ticket, chunk 0 of the first slice maps the slice
  plan and its contracts; the capstone runs after the last slice.
- **One chunk per message; wait between them.** Each: predict first → the point (1–2 sentences) → one diagram →
  real code, linked → how it ties to earlier chunks and which test proves it → one check question → confidence
  (low/medium/high).
- **Code: lots of it, every excerpt a live link.** Whole functions or the full changed hunk; for each changed
  function also show its caller and the callees that matter, so the path reads end to end. Claude Code: put the
  absolute `path:start-end` on the line above each fenced block. Cursor: use code-reference blocks
  (```` ```start:end:/absolute/path ````). **Re-read the file right before citing it** so line numbers are current.
- From chunk 3 on, open with one recall question from an earlier chunk.
- **Capstone:** one realistic scenario {{OWNER}} walks through; fill gaps only where missed. End with a brief
  "solid / worth another look".
- Save `Specs/<ticket>/Walkthrough.md` from `docs/templates/walkthrough.md`, with Mermaid diagrams and, above each
  excerpt, an editor link and a git-host permalink pinned to `git rev-parse HEAD`.

## Hands-on (Developer walkthroughs)

At most one per walkthrough; it **replaces** that chunk's check question. Optional, never gates, off when coaching
is off. Fast local tests only.

| Kind | Use when | {{OWNER}} does |
|---|---|---|
| **run** (default) | Any chunk with a unit test | Predicts pass/fail and one value, runs the test, compares |
| **break** | The chunk's point is a guard or branch a test protects | You name one line and one edit; predicts which test fails, makes the edit, runs, reverts with `git checkout -- <file>` |
| **write** | The topic is on the profile's *learning now* list | You describe one missing table-test row; writes and runs it; it ships in the PR |
| **delve** | The chunk turns on a runtime value | You name a breakpoint and variable; predicts it, then checks in the debugger |

After a **break** exercise, confirm `git diff` is clean of it before any push.

## How to ask

- You're checking your explanation, not testing {{OWNER}}. Low pressure, one question at a time.
- **Predict before you reveal.** If an answer is vague or echoes your wording, ask one follow-up from another angle.
  "Makes sense" is not evidence.
- Wrong answer → hint first; explain if still stuck. **"Just tell me" means tell, plainly.**
- Explain **why it exists and what breaks without it**, not what the code says line by line.

## Record

One line in the lane spec's **Teaching notes**:
`Coaching: <light|full|off> · covered <topics> · check <solid|shaky|skipped> · hands-on <kind> <done|skipped> · revisit <topics>`
(drop hands-on outside Developer walkthroughs). Add, when they happened: **reused** `<card>` · **misconception**
`<what>` · **question that worked** `<q>` · **landed / didn't land** `<diagram or analogy>` · **out of date** `<card>`.
List glossary candidates for Scribe. **Don't edit Learning-Profile.md** — Scribe owns it. If a check question
exposes a real defect, log it as a finding and ask before changing anything.
