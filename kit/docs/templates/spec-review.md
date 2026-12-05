---
type: spec
lane: review
ticket: <ticket>
status: draft
created: <date>
---

# Peer Review — <ticket>

> **Purpose:** Diff sanity, constitution compliance, spec scope, human-eyes callouts, teaching. Not AC verification (that's [QA](QA.md)).
> Runs in a **fresh chat**, never the Developer's. Re-reviews **rewrite** this file at HEAD; prior rounds → History.md.
>
> **Slice:** _part N of M of <ticket> — [Slices](../Slices.md)_ (delete if not sliced)

## Handoff

- **Done:**
- **Next:**
- **BLOCKING:**
- **Read:**

## Open questions

- [ ] **BLOCKING** —
- [ ] **NON-BLOCKING** —

## Review summary

| Field | Value |
|-------|-------|
| PR | #NN · `branch` → `base` · head `<sha>` |
| Sizing | Quick \| Standard \| Complex |
| Complexity | small \| standard \| large (prod LOC excl. tests/generated: N) |
| Round | 1 |
| Verdict | READY FOR HUMAN LGTM \| CHANGES REQUESTED \| BLOCKED |

## Reading order

1. _file — why first_
2.

## Findings

| ID | Sev | Location | Finding | Rule / spec ref |
|----|-----|----------|---------|-----------------|
| F1 | BLOCKING / SUGGEST / NIT | `file:line` | | |

> **BLOCKING:** constitution violation, scope creep, missing required tests, CI or lint weakened, a correctness bug. **SUGGEST:** pattern drift, standards miss in new code, PR description gap. **NIT:** style — never blocks.

## Critical path traced

_One path end to end (e.g. auth boundary, retry/idempotency, data write):_

## Human eyes needed

_Only where human judgment matters: domain/policy, security boundary, ambiguous tradeoff, novel pattern, correctness the spec is silent on._

| Urgency | Location | Why human | Suggested reviewer | Questions to answer |
|----------|----------|-----------|-------------------|---------------------|
| before merge \| before prod \| info | `file:line` | | role or name | |

## Design tradeoffs

_Skip if the diff follows established patterns with no real fork._

### Tradeoff 1 — _short title_

| | |
|--|--|
| **Choice** | What the code does |
| **Alternative** | What the convention or a sibling would do |
| **Pros** | |
| **Cons** | |
| **Recommendation** | SUGGEST \| BLOCKING — reviewer's take |

## Constitution check (`docs/project/Constitution.md`)

- [ ] MUST 1 — Minimal diff
- [ ] MUST 2 — Mirrors existing patterns / Stack-Decision
- [ ] MUST 3 — No open BLOCKING questions
- [ ] MUST 4 — Bug reproduction test (bugs only)
- [ ] MUST 5 — No agent-run sensitive reads used as evidence
- [ ] MUST 6 — Checkable claims checked
- [ ] MUST 7 — Handoff report at PR head (`@ <sha>` matches)
- [ ] MUST NOT 1–5
- [ ] Project rules (P-MUST / P-MUST NOT)

## Engineering-Standards check (new and changed lines only)

- [ ] Must-follow rules walked against the diff
- [ ] AI failure modes checked
- [ ] Self-check line present in Developer.md
- [ ] Each new waiver has a reason that holds up

## Scope vs behavior delta

_Does the diff match Architect's ADDED / MODIFIED / REMOVED? Anything riding along?_

## CI / test audit

- [ ] No weakened, skipped or deleted tests; no loosened thresholds
- [ ] No lint/CI config changes or suppression comments without a recorded waiver
- [ ] Test Type labels match how the tests actually run (Engineering-Standards § Test layers)
- [ ] New logic has tests at the layer Architect named

## Bug fixes — three checks (delete if not a bug)

1. **Does the test reproduce the bug?** Would it fail on the unfixed code? Developer.md must carry the pre-fix failing output — missing = BLOCKING.
2. **Is the fix at the root cause Triage named?** If not, either Triage was wrong (say so) or the fix is in the wrong place.
3. **Is the blast radius covered?** Sibling call sites, concurrent case, already-written bad data (backfill).

## Sliced ticket (delete if not sliced)

- [ ] Cross-slice contracts honored — a contract change without an Architect decision is BLOCKING
- [ ] Last slice only — **seam check:** every slice's Handoff and the combined diff stat read; contracts held end to end

## PR description check

- [ ] Rewritten at HEAD (no per-round sections, no SHAs as headings, no lane shorthand, under ~5,000 characters) — `docs/process/PR-Descriptions.md`

## Teaching notes

Coaching: light · covered _…_ · check _solid / shaky / skipped_ · revisit _…_ — see `docs/process/Coaching.md`

_1–3 callouts: pattern name, why it's done this way here, sibling reference. Flag glossary promotions for Scribe._

-

**Riskiest line:** `file:line` — _why; this is the line the human LGTM should rest on._

## Sign-off

| Phase | Status | Date | Notes |
|-------|--------|------|-------|
| Peer Review | ⏳ Draft | | |
| Human LGTM ({{OWNER}}) | — | | |
| Teammate approval | — | | _if the project requires one_ |
| QA | — | | |

**To approve:** reply `Review approved — ready for human LGTM` (or list BLOCKING items).

## Links

- [Architect](Architect.md) · [Developer](Developer.md) · [Walkthrough](Walkthrough.md) · [QA](QA.md)
