---
type: process
version: 1.0
applies_to: "{{PROJECT}}"
---

# Agentic Development Workflow

> **Purpose:** how humans and AI agents build {{PROJECT}} together. Work moves through role-based **lanes**,
> each writing a **spec** and stopping at a **gate** for {{OWNER}}'s sign-off. A **constitution** holds the
> rules nobody breaks. Coaching makes sure {{OWNER}} understands what ships.
>
> The always-on agent rule (`.agent/rules/workflow.md`) is the condensed, operational half of this document.
> This is the full version, with the reasons.

---

## Overview

| Place | Holds | Does not hold |
|---|---|---|
| **Repo code** | Code, tests, CI, config | Long-form narrative or decision history (Constitution MUST NOT 5) |
| **`docs/process/`** | How we work (this folder) | Project facts |
| **`docs/project/`** | Constitution, stack decisions, engineering standards, glossary, explainers, learning profile | Per-ticket detail |
| **`{{SPECS_HOME}}/`** | Epics, bugs, lane specs, open questions, decisions, sessions | Code |
| **`.agent/`** | Always-on rules, lane skills, guard hook, handoff check, `kit.json` | Prose that belongs in docs |
| **{{TRACKER}}** | The ticket, its status, sub-issues | Specs |

{{OWNER}} routes context. Agents read the lane spec they're pointed at, update specs as they learn, and ask
for sign-off at each gate.

## Layout

```
{{SPECS_HOME}}/<ID>-<slug>/
├── Epic.md                ← rollup + ticket table (Bug.md for a standalone bug)
├── Open-Questions.md      ← master list across lanes
├── Decisions.md           ← append-only; superseded entries struck through
├── Learnings.md           ← surprises worth keeping
├── Handoffs.md            ← stakeholders and copy-ready asks (when other people are involved)
├── Sessions/              ← one note per lane chat with real work
└── Specs/<ticket>/
    ├── Product.md         ← features; on bugs, replaced by Triage.md
    ├── Triage.md          ← bugs only
    ├── Architect.md
    ├── Slices.md          ← sliced Standard/Complex only
    ├── Developer.md
    ├── Review.md
    ├── QA.md
    ├── Walkthrough.md     ← Developer's walkthrough before push
    ├── Run-Requests.md    ← reads only {{OWNER}} may run
    ├── History.md         ← superseded rounds, moved out of lane specs
    └── Evidence/          ← bulky output, linked from specs
```

Templates live in `docs/templates/` (`spec-product.md`, `spec-architect.md`, …).

---

## Work sizing

Not every ticket needs every lane. **Sizing says which lanes run.**

| Size | When | Chain |
|---|---|---|
| **Quick** | Small, clear AC, one file or a mirror of an existing change | Architect → Developer → [Peer Review optional] → QA. Product **waived** (say so in Architect.md; don't create an empty Product.md) |
| **Standard** | New component, several files, an integration | Product → Architect → QA matrix → Developer → Peer Review → QA verify |
| **Complex** | Cross-team, new infrastructure, many unknowns | Standard + Handoffs + external sign-off |
| **Bug** | Tracker type is Bug | **Triage** replaces Product. Sized by severity (Sev1–4), not lane count. See [Bug-Intake](Bug-Intake.md) |

Architect states the size in Architect.md. **Slicing says how much each lane chat takes on** — see
[Slicing](Slicing.md).

## Lanes

| Lane | Skill | Responsibility | Writes |
|---|---|---|---|
| **Product** | `role-product` | AC in testable terms, scope, readiness. No code | `Product.md` |
| **Triage** | `role-triage` | Bugs only: reproduce, root-cause, severity, blast radius, regression window. No fix design | `Triage.md` |
| **Architect** | `role-architect` | Where the change goes, patterns to mirror, behavior delta, test strategy, sizing, slice plan | `Architect.md`, `Slices.md`, `Decisions.md` |
| **Developer** | `role-developer` | Implement one slice, run the handoff check, walk {{OWNER}} through it before push, open the PR | `Developer.md`, `Walkthrough.md` |
| **Peer Review** | `role-reviewer` | Diff health, scope, constitution, human-eyes callouts, teaching. Does not approve merge | `Review.md` |
| **QA** | `role-qa` | Test matrix from AC, adversarial verification, post-deploy checks | `QA.md` |
| **Scribe** | `role-scribe` | Audit trail: sessions, decisions, learnings, open-question rollup, coaching record | `Sessions/`, rollups |

Invoke a lane with `/role-<name>` in Claude Code or `@role-<name>` in Cursor. One lane per turn unless
{{OWNER}} combines them.

**Specialist lanes.** A project can add lanes for recurring risks the core lanes don't cover well: UI/UX,
security, privacy, financial correctness, performance, compliance, model evals. Each one is registered in `kit.json`
→ `lanes` with its position, triggers and gate. Architect.md § Lanes decides per ticket which ones run. The bootstrap
proposes them from the intake. Full rules and the `new_lane.py` tool: [Lanes.md](Lanes.md).

---

## Phase gates

Each lane advances only after {{OWNER}} explicitly approves it.

```
Product ─► Architect ─► (QA matrix) ─► Developer ─► Peer Review ─► Human LGTM ─► Teammate approval ─► QA verify ─► Merge
```

- **Sign-off** is a plain reply: `Approved — proceed to Architect`. Record it in the spec's sign-off table.
- **Human LGTM** is {{OWNER}}'s own read of the PR after Peer Review. The review lane's verdict rests on it.
- **Teammate approval** applies when `kit.json` → `teammate_approval` is true: a ticket's **first PR** needs
  a review and approval from a human teammate before it moves to Ready for QA. An agent never supplies it.
  **A push resets it** — after pushing to an approved PR, ask the reviewer to re-approve in the same turn,
  and check the approval is current before merge. On a solo project (`teammate_approval: false`), a
  fresh-chat Peer Review plus {{OWNER}}'s LGTM is the gate.
- **Constitution MUST rules** block merge if violated.

### Open questions

| Tag | Meaning |
|---|---|
| **BLOCKING** | Must be resolved before merge (Constitution MUST 3) |
| **NON-BLOCKING** | Resolve before the ticket closes |
| **DEFERRED (POC OK)** | May proceed to a scaffold or spike, never to merge |

Open questions sit at the **top of each lane spec** and roll up into the epic's `Open-Questions.md`.
Strike through when resolved and link the `Decisions.md` entry. A lane may scaffold with deferred
questions; it may not merge with BLOCKING ones.

---

## Fresh chat per lane

Long chats rot: models degrade as context fills with old turns, and a chat that wrote the code is the
worst judge of it. **Start a new chat when the lane changes.**

| Moving to | New chat? | Read first |
|---|---|---|
| Triage (bugs) | Yes | The bug report + Bug-Intake |
| Architect | Yes | Product.md (Triage.md on bugs) |
| Developer | Yes | Architect.md + Developer.md (+ Slices.md) |
| Peer Review | **Yes — never the Developer chat** | Architect + Developer specs + Walkthrough + PR |
| QA verify | **Yes — never the Developer or Reviewer chat** | Product AC + QA.md + PR |
| Next slice, any lane | **Yes — one chat per slice per lane** | Slices.md + previous slice's Handoff + this slice's rows |
| Integration QA | Yes | Slices.md + QA.md + every slice PR |

Agents must tell {{OWNER}} to open a new chat at each handoff. A fresh chat only helps if what it reads is
lean — hence specs at HEAD (below).

## QA before implement

On **Standard/Complex** tickets:

1. QA drafts the test matrix from Product AC **before** Developer writes code.
2. Developer implements against that matrix.
3. QA verifies in a **separate chat** from Developer — adversarially.

On **Quick** tickets the matrix can be drafted in the Architect chat; verification still happens in a new
QA chat after the PR. Test **Type** labels must match how the test actually runs (`unit`, `integration`,
`e2e`, `post-deploy`, `manual`); the project's vocabulary is in `docs/project/Engineering-Standards.md`.

---

## Slicing (summary)

Full rules in [Slicing](Slicing.md). Architect slices Standard/Complex work when any trigger fires: more
than one mergeable or deployable unit · est. **> ~400 production LOC** · **> ~4 focused hours** · AC
clusters that ship alone. Each slice is one behavior, independently testable, with its own PR and tracker
sub-issue (created only after {{OWNER}} approves the plan). `Slices.md` carries the **cross-slice
contracts**. New scope after a lane signs off becomes a new slice. At **~800 prod LOC** or a **third round**,
stop and ask "re-slice or continue?"

## Specs at HEAD

A lane spec describes **the current state**, not the history of how it got there.

- Budget **~500 lines** per lane spec. Past ~1,000, move history out before handing to the next lane.
- When a new round starts, **rewrite** the affected sections. **Move, don't delete**: superseded rounds go to
  `History.md`, bulky output to `Evidence/`, linked from the spec. Evidence for MUST 4 stays reachable.
- Every lane spec opens with a one-screen **`## Handoff`**: done · next · BLOCKING · what to read. Fresh chats
  read Handoffs first and open History only when they need it.

Why: specs that grew every round reached the better part of a megabyte, and every "fresh" chat started by
reading all of it. That undoes what a fresh chat buys.

## Sub-agents for read-heavy work

Sweeps across sibling code, log trawls, reading old history: hand them to a sub-agent that returns a short
summary. The lane chat keeps its attention for decisions.

---

## Board moves

The lane that reaches a step moves the card **in the same turn**. Status names come from `kit.json` →
`tracker.board`. Review rounds never move a card backward.

| Status (kit.json key) | Moved when | By |
|---|---|---|
| `in_progress` | Developer **first** picks up the ticket | Developer |
| `in_review` | {{OWNER}}'s human LGTM is recorded | Peer Review (Developer when review is waived on Quick) |
| `ready_for_qa` | A teammate approves the first PR (or, solo, at the LGTM) | Whichever lane sees it |
| `done` | Merged and released, immediate post-deploy checks pass | QA, then whoever ships |

The card stays `in_progress` through Developer, Peer Review and fix rounds until the LGTM.
**Delayed post-deploy checks don't hold the card** (e.g. "verify after tomorrow's batch run"): QA.md's
Handoff lists them with the earliest date each can run, and a failure reopens the ticket. **A delayed check
waits on time, not on work** — a backfill or any step an AC needs that hasn't run yet holds the card.

Slices move on their own; the parent shows the slice furthest behind. See [Slicing](Slicing.md).

---

## Bugs (summary)

Full workflow in [Bug-Intake](Bug-Intake.md). A feature starts with a requirement; a bug starts with an
**unknown**. Triage replaces Product: **reproduce before you diagnose; diagnose before you fix.**

```
Sev3/4:  Triage → Architect → QA repro test → Developer → Peer Review → QA verify → release
Sev1/2:  Triage → Developer → QA (repro + verify) → release   (Architect waived, review async)
```

Constitution **MUST 4**: a fix merges only with a test that fails on the unfixed code and passes on the
fixed code, both directions evidenced in QA.md. Silent corruption outranks loud failure. A workaround lowers
severity but doesn't close the ticket. Bad data already written makes a backfill its own AC.

## New epics (summary)

Before the first ticket of a new body of work, run [Epic-Intake](Epic-Intake.md): pull from {{TRACKER}},
scaffold the work folder, map stakeholders and dependencies, stub Product specs, roll up open questions.
No code. It ends by naming the first ticket and lane.

---

## Research

Before planning or coding, Product and Architect:

1. Check the tracker, existing code and sibling patterns, project docs, and prior decisions
   (`Decisions.md`, `docs/project/Stack-Decision.md`, chat or email threads the team uses). **Search for a
   prior decision before asking a person**; if the answer is already written down, cite it.
2. Use the web when it helps, especially for versions, APIs and current best practice — and check what you
   find against the installed version or official docs (MUST 6).
3. Log each finding in the spec's **Research** table: source, finding, date. Cite chat threads as
   place · author · UTC time, paraphrased, with no personal data.
4. Tier each unknown BLOCKING / NON-BLOCKING / DEFERRED.
5. When stuck, ask {{OWNER}}: "Should I ask <person>, search <place>, or proceed on this assumption?"

**Checkable facts get checked** (MUST 6): schema, versions, data formats and units, what's deployed. An
assumption that could have been checked is not an open question. One that can't be checked is BLOCKING.

New technology choices follow [Stack-Research](Stack-Research.md) and are recorded as ADRs.

## Live reads

Some reads are too sensitive for an agent: production data, secrets, customer records. Constitution
**MUST 5**: the agent writes a **run request** and {{OWNER}} runs it. Tiers, template and evidence rules:
[Live-Reads](Live-Reads.md).

## Teaching

Every lane except Scribe teaches and checks understanding at its gate, so {{OWNER}} can explain, debug and
defend what ships. Dial light (default) / full / off; never a gate; waivers recorded. See
[Coaching](Coaching.md).

## Pull requests and releases

PR bodies follow [PR-Descriptions](PR-Descriptions.md): rewritten at HEAD, never appended to. Promotion to
production follows [Release](Release.md).

---

## Session workflow

**Start.** Open the work folder and the relevant lane spec. Name the lane: `/role-architect` (Claude Code)
or `@role-architect` (Cursor), and point it at the spec.

**During.** Update open questions and Research as you learn. Append to `Decisions.md` and `Learnings.md`
when a choice or surprise lands.

**End.** At every lane's sign-off the agent asks: **"Run Scribe now, or mark it pending?"** Scribe may run
in the same chat, since it records and doesn't judge. If deferred, the lane adds `Scribe: pending` to its
spec's Handoff; Scribe clears it on sync. A lane chat never ends with Scribe skipped silently: without it
the decisions log, the coaching record and the session history drift, and specs at HEAD can't rebuild them.

## Scribe

Scribe writes the session note, appends Decisions and Learnings (striking through superseded entries,
never deleting), syncs the open-question rollup, keeps `Slices.md` status and actuals current, rolls
coaching lines into `docs/project/Learning-Profile.md`, and harvests concept cards and explainers.
Scribe doesn't teach or quiz.

## Retrospectives

| When | Required? |
|---|---|
| After the first ticket merges | Yes |
| After the second | Optional |
| Epic close | Yes — also re-test the slicing thresholds and review the process changelog |

Use `docs/templates/retrospective.md`. Turn action items into tracker issues or process amendments.

---

## Evolving the process

This process is meant to change as you learn.

- **Process change:** edit the doc in `docs/process/` (and the condensed rule in `.agent/rules/` or the
  lane skill in `.agent/skills/` if it's operational), then run `python3 .agent/sync_rules.py` to regenerate
  the Claude Code and Cursor copies. Add a line to the project's `CHANGELOG` or a Decisions entry saying what
  changed and why.
- **Constitution change:** {{OWNER}} approves it; add a row to the Constitution's amendment log with the date
  and the reason. Agents may propose amendments; they never make them.
- **Standards change:** lanes propose (`Standards proposal: <#N | new> · <change> · evidence <link>` in Teaching
  notes); Scribe queues it in `Engineering-Standards.md`; {{OWNER}} decides.
- **Re-test numbers** (slice thresholds, budgets) at each epic retro and when the default model changes.
