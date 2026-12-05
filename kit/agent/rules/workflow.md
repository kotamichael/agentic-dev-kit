---
name: workflow
description: Agentic workflow v1 — lane specs, gates, right-sizing, slicing + context budget, fresh chats, constitution, live reads, peer review, bug triage. Applies to all work in {{PROJECT}}.
always_apply: true
---

# {{PROJECT}} workflow (agentic dev kit v1)

{{OWNER}} is the human in the loop: signs off each lane, runs sensitive reads, merges, and ships.
Settings: `.agent/kit.json`. Full process: `docs/process/Workflow.md`.

## Where things live

| Artifact | Path |
|---|---|
| Constitution (MUST / MUST NOT, project rules, live-read table) | `docs/project/Constitution.md` |
| Stack decisions (ADRs) · engineering standards · test layers | `docs/project/Stack-Decision.md` · `docs/project/Engineering-Standards.md` |
| Work folders (epics, bugs) | `{{SPECS_HOME}}/<ID>-<slug>/` with `Epic.md` or `Bug.md`, `Open-Questions.md`, `Decisions.md`, `Learnings.md`, `Handoffs.md`, `Sessions/` |
| Lane specs | `{{SPECS_HOME}}/<ID>-<slug>/Specs/<ticket>/` — `Product` · `Triage` · `Architect` · `Slices` · `Developer` · `Review` · `QA` · `Walkthrough` · `Run-Requests` · `History` `.md`, plus `Evidence/` |
| Templates | `docs/templates/spec-<lane>.md` and friends |
| Process docs | `docs/process/` — Workflow, Slicing, Bug-Intake, Epic-Intake, Coaching, Live-Reads, PR-Descriptions, Release, Stack-Research |
| Glossary · explainers · learning profile | `docs/project/Glossary/` · `docs/project/Explainers/` · `docs/project/Learning-Profile.md` |
| Tracker | {{TRACKER}} — board statuses in `kit.json` → `tracker.board` |

Read the active lane spec (its `## Handoff` first), the Constitution and Engineering-Standards before implementing.

## Lanes

Product · **Triage (bugs)** · Architect · Developer · Peer Review · QA · Scribe → skills `role-product`, `role-triage`, `role-architect`, `role-developer`, `role-reviewer`, `role-qa`, `role-scribe` (`/role-x` in Claude Code, `@role-x` in Cursor). One lane per chat unless {{OWNER}} combines them.

**Specialist lanes** (UI/UX, security, financial correctness, …) are registered per project in `kit.json` → `lanes`. The always-on `lanes` rule lists them, their triggers and their place in each chain. Architect.md § Lanes decides which ones a ticket needs; a required **blocking** lane's sign-off gates the next lane. Rules: `docs/process/Lanes.md`.

## Work sizing

| Size | Chain |
|---|---|
| **Quick** | Architect → Developer → [Peer Review optional] → QA (Product waived) |
| **Standard** | Product → Architect → QA matrix → Developer → Peer Review → QA verify |
| **Complex** | Standard + Handoffs + external sign-off |
| **Bug** | Triage first, sized by severity (below) |

State sizing in Architect.md. Don't create an empty Product.md when waived.

## Phase gates

Product → Architect → Developer → Peer Review → Human LGTM → [Teammate approval] → QA → merge. Each needs {{OWNER}}'s explicit sign-off unless the open item is **DEFERRED (POC OK)**.

- Open-question tags: **BLOCKING** (blocks merge) · **NON-BLOCKING** (resolve before close) · **DEFERRED (POC OK)** (may scaffold). They live at the top of each lane spec and roll up to the work folder's `Open-Questions.md`.
- **Teammate approval** (only when `kit.json` → `teammate_approval` is true): the ticket's first PR needs a teammate's approval on the git host before Ready for QA. Never from an agent. A push resets it: after pushing to an approved PR, draft the re-approval ask in the same turn and check the approver list before merge. On a solo project, a fresh-chat Peer Review plus {{OWNER}}'s LGTM is the gate.
- Constitution MUST violations block merge.

## Fresh chat per lane (enforce)

When advancing, tell {{OWNER}}: **"Start a new chat for <next lane>."** Peer Review never continues a Developer chat; QA never continues a Developer or Reviewer chat. Next slice = new chat per lane. A fresh chat reads lean specs, so keep them at HEAD.

## QA before implement (enforce)

Standard/Complex: QA drafts the test matrix from Product AC **before** Developer codes; QA verifies in a separate chat. Quick: the matrix may be drafted in the Architect chat.

## Slicing and context budget (enforce)

Full rules: `docs/process/Slicing.md`.
- **Architect slices Standard/Complex work** when any trigger fires: more than one mergeable or deployable unit (one slice each, always) · est. **> ~400 production LOC** (excluding tests and generated code) · **> ~4 focused hours** · AC clusters that ship alone. Target ≤ ~400 prod LOC per slice, vertical, one PR each, foundation first. Plan in `Slices.md` with **cross-slice contracts** and merge order. Over a trigger but not sliced → one-line reason in Architect.md.
- **Per slice:** Developer → Peer Review → Human LGTM → QA verify, each a new chat. One QA matrix per ticket, rows tagged by slice. The last slice's review adds a **seam check**; **Integration QA** (new chat) runs cross-slice and post-deploy rows.
- **Scope growth** after a lane signs off on a slice → a **new slice** by default. **Re-size checkpoint:** ~800 prod LOC in a slice, a 3rd Developer/review round, or a Quick ticket past ~400 LOC / 5 files → stop and ask {{OWNER}} *"re-slice or continue?"*; record it in Decisions.md.
- Each slice is a tracker sub-issue, created by Architect **only after {{OWNER}} approves the slice plan**. PRs say "part N of M", never vault ids like `S2`.
- **Specs at HEAD (every ticket):** a lane spec describes current state, ~500 lines, and opens with a one-screen `## Handoff` (done · next · BLOCKING · read). New round → rewrite; move superseded rounds to `History.md` and bulky output to `Evidence/` (linked, never deleted).
- **Sub-agents** for read-heavy work inside a lane (sibling sweeps, log trawls, old history); keep the lane chat for decisions.

## Live reads (enforce)

Constitution **MUST 5**. Tiers and the per-tool table: `docs/process/Live-Reads.md` + Constitution § Live-read tiers.

| Tier | What | Who |
|---|---|---|
| **Agent runs** | Code, git history, CI logs, local and dev environments, schemas, docs, public web — reads that return no secrets and no customer data | Agent |
| **Hand to {{OWNER}}** | Every production read (logs, DB, cloud consoles, traces), customer or personal data, secrets, credentials, env dumps, anything you're unsure about | {{OWNER}}, outside the agent session |
| **Never** | Agent-lane writes to production or shared external systems (MUST NOT 3) | Nobody |

**When in doubt, hand it over.** Stop that line of work, write a run request, and keep going on anything that doesn't depend on it. If the answer gates a sign-off, the claim is **BLOCKING** until answered. Batch what the next step needs into one message.

```
### <ticket>-RR<n> · <lane> · status: open
Claim:      <the one thing the answer confirms or refutes>
Where:      <tool · environment · account/context/connection>
Run:        <exact command or query, copy-paste ready>
Safe:       <read-only verb · aggregates / IDs / status only · no secrets printed · bounded>
Expect:     <output shape, e.g. "one row, integer n">
Paste back: <exactly which values — answers only, never raw output>
```

Append it to `Specs/<ticket>/Run-Requests.md` and name it in chat. {{OWNER}} answers in the file or in chat; record `Run by {{OWNER}} · <UTC> · <where> · <command> · → <answer>` in the lane spec. If you ran a hand-over read yourself, the result is not evidence: discard it. **Re-run rule:** a BLOCKING finding resting on an agent-run read alone gets an {{OWNER}} re-run before it gates sign-off or is posted anywhere (unless a failing test or `file:line` also supports it). The guard hook (`.agent/hooks/guard.py`) backs this up; it's a backstop, not the rule.

## Checks before handoff (enforce)

Constitution **MUST 7** and **MUST NOT 2**. `python3 .agent/hooks/handoff_check.py run` runs the checks in `kit.json` and writes `.agent/reports/handoff-<branch>.txt`. Paste its header and `RESULT` line into Developer.md at the HEAD you push. **No report, not done.** Never go green by cheating: no weakened, skipped or deleted tests, no loosened lint or CI config, no suppression without a waiver recorded in Engineering-Standards.md § Waivers.

## PR descriptions (enforce)

Any turn that creates or updates a PR body follows the `pr-description` rule, whatever the lane. Rewrite the body at HEAD.

## Board moves (enforce)

The lane named moves the card in the same turn it reaches the step. Review rounds never move a card backward.

| Status (`kit.json` → `tracker.board`) | Moved when | By |
|---|---|---|
| `in_progress` | Developer first picks up the ticket | Developer |
| `in_review` | {{OWNER}}'s human LGTM is recorded | Peer Review (Developer when review is waived) |
| `ready_for_qa` | Teammate approval lands (or LGTM on a solo project) | Whoever sees it |
| `done` | Merged and shipped, immediate post-deploy checks pass | QA, then whoever ships |

A delayed check that waits only on time doesn't hold the card. A pending step that an AC needs, like a backfill, does.

## Bug tickets (enforce)

Bug → `docs/process/Bug-Intake.md`. **Triage replaces Product.** Reproduce before you diagnose; diagnose before you fix. An unreproduced bug is BLOCKING.

```
Sev3/4:  Triage → Architect → QA repro test → Developer → Peer Review → QA verify → release
Sev1/2:  Triage → Developer → QA (repro + verify) → release   (Architect waived, review async)
```

Silent corruption outranks loud failure at the same volume. A workaround lowers severity but doesn't close the ticket. Expedited still goes through a PR and CI. **MUST 4:** a fix merges only with a test that fails on the unfixed code and passes on the fixed code, both directions evidenced in QA.md; a documented post-deploy substitute is allowed and recorded in Triage.md; skipping is not. Bad data already written → a backfill is its own AC.

## New epic

`docs/process/Epic-Intake.md`: pull from {{TRACKER}}, scaffold the work folder, stakeholders, Handoffs, dependency graph, Product stubs, Open-Questions rollup. No code. End by naming the first ticket and lane.

## Release

`docs/process/Release.md`. Branches in `kit.json` → `branches`. Agents never merge, deploy, publish or apply (MUST NOT 3); they draft the PR, the release notes and the run requests for post-deploy checks.

## Research and teaching

- Research before planning: tracker, existing code and siblings, docs, prior decisions (search `Decisions.md` and history before asking), and the web for anything version- or ecosystem-dependent. Log each in the spec's Research table with source and date. **Checkable facts get checked** (MUST 6).
- Teach and check per the always-on `coaching` rule. Promote recurring terms to `docs/project/Glossary/`.
- New technology or a new component → `docs/process/Stack-Research.md` and an ADR in Stack-Decision.md before code.

## After work

Update specs, Open-Questions and sign-off tables. **Scribe runs per lane chat (enforce):** at every lane's sign-off, ask *"Run Scribe now, or mark it pending?"* If it's deferred, add `Scribe: pending` to that spec's `## Handoff`. Never skip it silently.

Retrospectives: after the first ticket merges, and at epic close (`docs/templates/retrospective.md`).
