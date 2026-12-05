---
type: process
version: 1.0
---

# Slicing and context budget

> **Purpose:** keep every lane chat working on a bounded amount of change, so Developer, Peer Review and QA
> each do focused work. Part of [Workflow](Workflow.md).

## Why this exists

Two failure modes show up again and again in agent-assisted work:

1. **Tickets grow inside one PR.** Scope keeps getting folded into an open PR as "phase 2", "one more
   thing", "while we're here". One real example: a single PR went through ~14 developer rounds and 6+
   review passes, reaching +2,000 lines across 20 files. What followed was voided verdicts, a commit no
   lane ever reviewed, a 40,000-character PR body, and "complete" reported against a broken build. In the
   same period, three AI review passes called another PR ready before a human found a race. Small
   single-concern tickets passed in one round with none of this.
2. **Specs accumulate every round.** That same ticket's spec folder grew to nearly 1 MB. Every fresh lane
   chat read it before touching code, which undoes most of what a fresh chat buys.

The research agrees. Review quality falls with diff size: the SmartBear/Cisco study puts the ceiling at
200–400 lines, Google says ~100 lines is reasonable and 1,000 is too large, and LLM reviewers' accuracy drops
sharply on large diffs. Every model degrades as context fills with noise, even far from the window limit
("context rot"). A big window is room, not focus.

The research also argues **against over-splitting**: work split across agents makes conflicting implicit
decisions. So: **slice where review and verification need it, and keep the design coherent in one place —
`Slices.md`.** Sources: [Why](Why.md).

## When the Architect slices

Applies to **Standard / Complex** tickets, and to bug sub-issues sized Standard or bigger. Quick tickets
don't slice.

**Slice if any of these are true:**

| Trigger | Measure |
|---|---|
| More than one independently mergeable or deployable unit | Library release → consumer upgrade; migration → code; backfill; more than one repo. **One slice per unit, always** |
| Estimated production diff over **~400 LOC** | Excludes tests, generated code, fixtures, vendored files |
| More than **~4 focused hours** of human work | Agent reliability drops from dependable to a coin flip on longer tasks |
| AC clusters that ship and verify alone | Each cluster can be tested without the others |

**Slice target:** ≤ ~400 production LOC, 100–300 ideal. One coherent behavior, independently testable, with
its own tracker sub-issue and PR.

**Don't slice when** the pieces would leave an intermediate state that can't be tested or deployed safely,
or when splitting by layer (model → API → UI) would leave each slice untestable on its own. Prefer
**vertical slices** with a small **foundation slice** first (shared types, schema migration, API contract).

**Not slicing is allowed; it's written down.** A Standard/Complex ticket over the triggers that stays whole
records a one-line reason in `Architect.md` § Slicing.

## The slice plan — `Specs/<ticket>/Slices.md`

Owned by Architect, from `docs/templates/spec-slices.md`. It holds:

- **Slice table:** id, goal, ACs and QA rows covered, files, estimated prod LOC, depends on, PR, status,
  actuals (prod LOC, review rounds) filled at merge.
- **Cross-slice contracts:** the interfaces, data shapes and invariants later slices rely on. This is what
  stops slices from making conflicting implicit decisions. Changing a contract mid-flight is an Architect
  decision, recorded in `Decisions.md`.
- **Merge and deploy order.**
- **Scope changes** and re-size checkpoint answers.

## Every slice is a tracker sub-issue

A slice is real work with its own PR, review and release notes, so {{TRACKER}} tracks it.

- **Create after approval only.** Architect drafts the slice table; once {{OWNER}} approves the plan, create
  one sub-issue per slice (title `<parent title> — part N: <goal>`, same labels/fields as the parent,
  assigned to {{OWNER}}) and record each key in `Slices.md`. Never create them before approval.
- **No nesting?** Some trackers can't nest sub-issues. If the ticket being sliced is already a sub-issue,
  create the slices as **siblings** under the same parent and keep `Slices.md` in the original ticket's
  spec folder.
- **Per sub-issue:** its own branch, one PR, its own release notes, its own board moves.
- **Spec layout:** the parent keeps `Product.md`, `Architect.md`, `Slices.md` and the one `QA.md` matrix.
  Each slice gets `Specs/<parent>/<subissue>-<slug>/` with its own `Developer.md`, `Review.md`,
  `Walkthrough.md` and `Evidence/`. Per-slice QA verdicts go into the parent matrix and link to that slice's
  Evidence.
- **Names:** `S1`, `S2` are spec shorthand. PR descriptions and the tracker use the sub-issue key and "part N
  of M" — reviewers outside the lane can't decode `S2`.

### Board moves for slices

Same scheme as every ticket ([Workflow](Workflow.md) § Board moves), plus a "ready to begin" state if your
board has one. Each sub-issue moves on its own; log each move in `Slices.md`.

| Status | Moved when |
|---|---|
| Ready to begin (optional) | Slice plan approved; a dependent slice waits here until the one before it merges |
| `in_progress` | The slice's first Developer chat starts; stays through Peer Review and fix rounds |
| `in_review` | {{OWNER}}'s LGTM recorded |
| `ready_for_qa` | Teammate approval of the slice PR (or the LGTM, on a solo project) |
| `done` | Released and verified |

The **parent shows the slice furthest behind.** It goes to `done` only after **Integration QA** passes:
released means shipped, done means proven.

## How lanes run on a sliced ticket

```
Architect (Slices.md) ──► QA matrix (whole ticket, rows tagged by slice)
   │
   └─► for each slice, in order:
         Developer (new chat) ──► Peer Review (new chat, this slice's diff only)
           ──► Human LGTM ──► QA verify this slice's rows (new chat) ──► merge
   │
   └─► Integration QA (new chat): cross-slice rows + post-deploy ──► production release
```

- **Developer:** one chat per slice. Read `Slices.md`, the previous slice's Handoff, and this slice's QA
  rows. Build only this slice. If it needs a contract change, **stop and send it to Architect** — don't
  quietly redesign.
- **Peer Review:** reviews this slice's diff against the contracts. A diff that changes a contract without an
  Architect decision is BLOCKING. On the **last** slice, add a **seam check**: read every slice's Handoff and
  the combined `git diff --stat`, and confirm the contracts held end to end.
- **QA:** one matrix for the ticket, drafted before any slice starts. A **Slice** column (`S1`, `S2`, … or
  `INT`) says which verify chat owns each row. Cross-slice and post-deploy rows go to Integration QA.
- **Release:** one production release after Integration QA, carrying every slice. If deploy order needs
  separate releases (library before consumer), release per deployable, in order. See [Release](Release.md).
- **Coaching:** a 2–3 chunk walkthrough per slice. Chunk 0 of the **first** slice maps the whole plan and its
  contracts, because the contracts carry the risk between slices. The capstone comes after the last slice
  and spans all of them.

## Stacked PRs (provisional — verify on one repo first)

When a slice builds on an earlier slice that hasn't merged yet, the later slice's PR can target the earlier
slice's branch, and the git host should retarget it when the earlier PR merges.

This behaves differently across hosts and settings. **Until it's verified on this repo**, merge the earlier
slice first, then branch the next slice from the integration branch. Slower, but known-safe. The first
sliced ticket that needs stacking tests it on one repo: Does retargeting happen? Does the diff shrink to the
later slice's own changes? Do CI and approvals survive? Record the answer in `Decisions.md`.

## Scope growth: the gate that matters most

Most overload comes from scope added **after** a lane signed off.

- **New scope after any lane signs off on a slice becomes a new slice by default**, with its own Developer,
  Review and QA chats. Fold it into the current slice only while that slice's lanes are still open **and**
  it stays under budget. Reopening a reviewed PR spends several approvals to save one ticket.
- **Re-size checkpoint.** The active lane stops and asks {{OWNER}} **"re-slice or continue?"** when a slice:
  - passes **~800 production LOC** — where follow-up fixes after merge tend to jump, or
  - starts a **third** Developer or review round.

  Record the answer in `Decisions.md` either way. Continuing is a fine answer; it just has to be a decision.
- **Quick tickets that grow** past ~400 production LOC or 5+ files are re-sized at the checkpoint, not
  waved through as "still Quick".

## Context budget: specs at HEAD (all ticket sizes)

The same rule as PR descriptions, applied to lane specs.

- **A lane spec describes the current state.** When a new round starts, rewrite the affected sections to
  match HEAD. **Move, don't delete**: superseded rounds go to `Specs/<ticket>/History.md`; bulky evidence
  (command output, payload captures, long tables) goes to `Evidence/`, linked from the spec. Evidence
  required by MUST 4 stays reachable.
- **Budget ~500 lines per lane spec.** Past ~1,000, move history out before handing to the next lane.
- **Every lane spec opens with a `## Handoff`** of one screen or less: what's done, what's next, open
  BLOCKING items, and what to read. Recall is best at the start of a context, so the Handoff goes first.
- **Read-heavy work goes to a sub-agent** (sibling-code sweeps, log trawls, old history). It returns a
  summary; the lane chat keeps its attention for decisions.

## Re-test the thresholds

These numbers are a starting point, calibrated from experience and published research, not from your
model or your codebase. At each epic retro, and whenever the default model changes, Scribe tabulates slice
prod LOC against review rounds and escaped defects. If small slices aren't paying for their coordination
cost, raise the thresholds; if big ones keep escaping defects, lower them. Record the change here.
