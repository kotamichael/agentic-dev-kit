---
type: process
version: 1.0
---

# Coaching: understanding what ships

> **Purpose:** the code going to production should be code {{OWNER}} can explain to a teammate, debug at
> 2am, and spot a bad change to. Every lane except Scribe teaches as it works and checks that the teaching
> landed. Short by default; waivable when time is tight. The always-on rule `.agent/rules/coaching.md` is
> the operational half of this document.

---

## Why

AI writes code faster than people absorb it. The gap has a name — **comprehension debt**: tests pass and the
code looks clean, but nobody can say why it's shaped the way it is. What the evidence says (sources in
[Why](Why.md)):

| Finding | What it means here |
|---|---|
| In a randomized trial, developers learning a library with AI scored 17% lower on comprehension, worst on **debugging**. Those who asked conceptual questions or asked for explanations kept their learning; those who delegated didn't | The interaction pattern decides whether you learn. Lanes invite conceptual questions and explanations, and checks aim at debugging |
| Unguarded AI help raised practice scores but lowered exam scores once removed; a tutor prompt with guardrails removed most of the harm | Help that does the thinking for you feels like learning and isn't. Prompt design matters |
| Strict Socratic-only tutors did **worst** — more frustration, lower comprehension than direct explanation plus context | Don't stonewall. Explain plainly when asked; use questions to *check*, not to withhold |
| Expertise reversal: what helps a novice hurts an expert | Adapt depth to what {{OWNER}} already knows — hence the Learning Profile |
| Retrieval practice and spaced practice are the highest-utility learning techniques | Predict-first and explain-back questions are retrieval; the revisit queue is spacing |
| Predict → Run → Investigate → Modify → Make beats reading alone | {{OWNER}} runs and changes real code once per walkthrough |
| Teach-back: "you're checking how well you explained it, not testing the person" | The tone of every check question |
| A program is a theory in its programmers' heads; the text alone doesn't carry it | Why this is about ownership, not just learning |

## Design in one table

| Choice | Why |
|---|---|
| **Three-position dial, light by default** | Most gates get one short teaching moment and one question — about a minute. Full walkthroughs happen at defined points |
| **Off is a recorded waiver** | Waiving is written down; skipping silently isn't. The topic goes on the revisit queue, so the debt stays visible |
| **Never a gate** | Coaching doesn't block sign-off, merge, or an incident fix. An answer is never required to proceed |
| **One teaching moment per lane, chosen for that lane** | Each lane teaches what it uniquely knows |
| **Questions check, they don't withhold** | Strict Socratic tutoring hurts |
| **A learner profile** | Adapt depth, and carry the revisit queue across chats |
| **One hands-on exercise per walkthrough, swapped for a check** | Running and changing code teaches more than answering about it; swapping keeps length the same |
| **Scribe keeps the record and doesn't teach** | One owner for the profile and glossary, so lanes don't overwrite each other |

---

## The dial

| Setting | Means | Turned on by |
|---|---|---|
| **light** (default; `kit.json` → `coaching`) | One teaching moment and one check question per gate | — |
| **full** | A chunked, interactive walkthrough | Developer before push on unsliced Standard/Complex; or "coach full", "walk me through it" |
| **off** | No teaching, no questions | "coach off", "skip teaching", "pressed for time"; Sev1/Sev2 while the incident is live |

Under **off**, write `Coaching: off · revisit <topics>` in the spec's Teaching notes. On Sev1/2, offer a
walkthrough after the incident. A dial change holds for the current chat only.

## Before teaching

- Read `docs/project/Learning-Profile.md`, including **What works**. Go fast over what's listed as solid,
  deeper on what's listed as learning now. Never explain syntax or tools {{OWNER}} uses daily.
- **Reuse before you write.** Read `docs/project/Glossary/index.md` (concept cards) and
  `docs/project/Explainers/index.md` (component explainers). Each lists notes with a one-line description; open
  only the ones that bear on what you're teaching. Start from an existing card's diagram and its
  **misconceptions seen** and **check questions that worked**. If an explainer's `as_of` is behind the code,
  say so and use the code.
- If a revisit topic bears directly on this lane's work, open with **one** recall question about it, then
  get on with the work.

## Opening briefing (every lane except Scribe)

A lane's **first substantive response** opens with a briefing from that lane's perspective, before findings,
questions or a plan. Do the reads first (Handoff, earlier specs, the code); the briefing tops the reply that
reports them.

- **Non-overwhelming.** About one screen, plain prose. One small diagram or table is fine; no walls of
  `file:line`. Say what the thing is for, then only what {{OWNER}} needs for **this lane's** decisions.
- **Builds on the last lane, doesn't repeat it.** Product sets the background; each later lane points back in
  a sentence and adds its own lens.
- **Then the decisions, one at a time.** For each: plain context, an options table with a recommendation,
  then a picker (the agent's ask-a-question tool). Wait for the answer before the next. Record each answer.
- **Orientation, not the gate's teaching moment.** No check question in the briefing. Under coach off or a
  live Sev1/2, cut it to three lines.

| Lane | The briefing covers |
|---|---|
| Product | The user or business problem, who's affected, today vs the ask, what {{OWNER}} needs to answer the open questions |
| Triage | The symptom and where it shows, known vs unknown, rough blast radius. Ask for a prediction before revealing the cause |
| Architect | The path through the system and components touched, what changes in each and why, and the constraints: deploy order, schema, contracts, any change freeze |
| Developer | The shape of the change: files and functions, build order, how each piece maps to AC and QA rows, risky spots |
| Peer Review | What the PR changes and why, a reading order for the diff, where risk concentrates |
| QA | What the matrix proves: how each AC is tested, what runs where, what counts as a failure |

## Light: one teaching moment per gate

Just before the sign-off question:

1. **Teach** the lane's moment in at most 3 sentences: why it exists and what breaks without it. Point at the
   evidence (a linked code excerpt, a test, a query, a decision).
2. **Check** with one question — a prediction ("what happens if…?") or an explain-back ("in a sentence,
   why…?"). Then ask for sign-off as usual. "Skip" is a fine answer.

| Lane | Teaching moment | A good check question |
|---|---|---|
| Product | The user problem behind the AC, and the edge case that makes it hard | "If we had to cut one AC, which, and what would users notice?" |
| Triage | The why-chain from symptom to root cause, with evidence | Before revealing: "Given this log line, where would you look next?" |
| Architect | The main decision and the alternative it rejected | "If we'd picked the alternative, what breaks first?" |
| QA | What a reproduction test proves, and which mutation it kills | "If I make this mutation, which test fails?" |
| Developer | The walkthrough before push (below) | The capstone scenario |
| Peer Review | The riskiest line in the diff, aimed by Walkthrough.md's "worth another look" | "What happens if this runs twice, or out of order?" |

## Full: the walkthrough

Full on unsliced Standard/Complex; 2–3 chunks on Quick and per slice. On a sliced ticket, chunk 0 of the
first slice maps the whole slice plan and its contracts; the capstone runs after the last slice.

- **Chunk 0:** a one-screen map (one diagram of the whole change) plus the planned chunks, one line each.
  Ask which ideas feel solid and which fuzzy, adjust, and wait.
- **One chunk per message; wait between them.** Each chunk: predict first → the point (1–2 sentences) → one
  diagram (ASCII in chat) → real code, linked → how it ties to earlier chunks and which test proves it → one
  check question → a confidence rating (low/medium/high).
- **Code: lots of it, every excerpt a live link.**
  - Show whole functions or the full changed hunk, with enough context to read in place. Split past ~80
    lines at a natural seam.
  - For each changed function, also show where it's **called from** and what it **calls into** that
    matters, as short linked excerpts. Trace the path end to end.
  - **In Claude Code:** put the absolute `path:start-end` on the line above each fenced block so the terminal
    makes it clickable.
  - **In Cursor:** use code-reference blocks (```` ```start:end:/absolute/path ````), not language-tagged
    blocks, so a click opens the file at those lines.
  - **Line numbers must be current.** Re-read the file right before citing it.
- From chunk 3 on, open with one recall question from an earlier chunk.
- **You run it:** when the evidence includes a read the agent ran, offer it as an exercise: {{OWNER}}
  predicts the output, runs the same read, compares. Optional.
- **Capstone:** one realistic scenario {{OWNER}} walks through, with you filling gaps only where needed. End
  with an honest, brief "solid / worth another look".
- **Save `Specs/<ticket>/Walkthrough.md`** from `docs/templates/walkthrough.md`, with Mermaid diagrams. Above
  each code excerpt put two links: an **editor link** (`vscode://file/<absolute path>:<line>` or
  `cursor://file/<absolute path>:<line>` — works now but follows the file as it changes) and a **permalink
  pinned to the commit SHA** on the git host (`<repo URL>/blob/<sha>/<path>#L<start>-L<end>` on GitHub;
  `/-/blob/` on GitLab — stable forever once pushed). Use `git rev-parse HEAD` when you write it.

## Hands-on (Developer walkthroughs)

{{OWNER}} runs or changes real code **once per walkthrough**. It **replaces** that chunk's check question,
never adds one. Offer it with the excerpt and the exact command on screen. Optional, never gates, off when
coaching is off. Prefer fast unit tests (the project's single-test command is in
`docs/project/Engineering-Standards.md`); integration tests may need credentials.

| Kind | Use when | {{OWNER}} does | ~Time |
|---|---|---|---|
| **run** (default) | Any chunk with a unit test | Predicts pass/fail and one concrete value, runs the test, compares | 1–2 min |
| **break** | The chunk's point is a guard or branch a test protects | You name one line and one edit. {{OWNER}} predicts which test fails and its message, makes the edit, runs the tests, undoes it with `git checkout -- <file>` | 2–3 min |
| **write** | The topic is on the profile's *learning now* list | You leave one test case out and describe it in words. {{OWNER}} writes and runs it; it ships in the PR | 3–5 min |
| **delve** | The chunk turns on a runtime value (null, zero value, wrapped error) | You name the breakpoint line and variable. {{OWNER}} predicts it, then checks it in the debugger | 2–3 min |

- **Clean tree before push.** After a **break** exercise, run `git diff` and confirm the edit is gone. A
  **write** case is reviewed like any other code.
- Don't do the exercise for {{OWNER}}. Hint with the line when stuck; give the answer plainly when asked.

## How to ask (both modes)

- You're checking your explanation, not testing {{OWNER}}. Low pressure, one question at a time.
- **Predict before you reveal.** A corrected guess teaches more than an answer read once.
- **Listen to the answer.** Vague, echoing your wording, or right for the wrong reason → one follow-up from
  a different angle. "Makes sense" is not evidence.
- **Wrong answer → hint first** (point at the line, the moment in the timeline), then explain.
- **Don't stonewall.** "Just tell me" means tell, plainly.
- Explain **why it exists and what breaks without it**, not what the code says line by line.
- Keep it two-way: ask the questions this lane genuinely needs answered, too.

## Record

- One line in the lane spec's **Teaching notes**:
  `Coaching: <light|full|off> · covered <topics> · check <solid|shaky|skipped> · hands-on <run|break|write|delve> <done|skipped> · revisit <topics>`
  (drop the hands-on field outside Developer walkthroughs).
- For harvest, note when they happen: **reused** `<card or explainer>` · **misconception** `<what was
  thought>` · **question that worked** · **landed / didn't land** `<diagram type or analogy>` · **out of
  date** `<card or explainer>`.
- List glossary candidates for Scribe. **Don't edit `Learning-Profile.md`** — Scribe owns it.
- If a check question exposes a real defect, say so plainly, log it as a finding in the spec, and ask before
  changing anything. Coaching is not review.

---

## Artifacts

| Artifact | Owner | Holds |
|---|---|---|
| Spec **Teaching notes** | Each lane | The `Coaching:` line + harvest notes |
| `Specs/<ticket>/Walkthrough.md` | Developer | The full walkthrough |
| `docs/project/Learning-Profile.md` | Scribe | Solid · learning now · revisit queue · what works · log |
| `docs/project/Glossary/<term>.md` | Scribe | Concept cards: why it exists, one diagram, misconceptions, check questions, seen in |
| `docs/project/Explainers/<component>.md` | Scribe | How a component works **today**, updated at HEAD after merges |

## The knowledge loop: reuse first, harvest after

Without this, every walkthrough starts from scratch and every good explanation is buried in one ticket.

```mermaid
flowchart LR
  C[Concept cards] --> T[Lane teaches]
  E[Explainers] --> T
  P[What works] --> T
  T --> N[Teaching notes + Walkthrough.md]
  N --> S[Scribe harvests]
  S --> C
  S --> E
  S --> P
```

- **Concept cards** are created when a concept was actually taught, never in advance, so misconceptions are
  observed, not guessed. One standard diagram per concept; improve it, don't add a second.
- **Explainers** describe what ships, at HEAD (`as_of` + a history row), never intermediate states.
- Every card and explainer has a one-line `description` (what it is · "Use when …") listed in its folder's
  `index.md`, so agents pick from the index instead of grepping.
- A topic moves to **Solid** in the profile only after two solid checks on different days.

The parts that compound are **misconceptions seen** and **check questions that worked**: the next lesson on
the same concept starts from what confused {{OWNER}} last time and the question that caught it.
