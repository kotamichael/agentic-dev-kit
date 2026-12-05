---
type: process
version: 1.0
---

# Epic Intake

> **Purpose:** checklist and agent prompt for kicking off a new body of work — before any per-ticket lane
> (Product, Architect, Developer, QA) starts. Part of [Workflow](Workflow.md).

## When to use

- An epic (or any multi-ticket body of work) lands in {{TRACKER}}
- **Before** opening `role-product` or `role-architect` on its first ticket
- When you want an agent to guide scoping, investigation, stakeholders and setup without missing context

Epic intake is **scaffold + investigation**, not implementation. One chat, no lane chain yet, **no code**,
no PRs.

For a bug, use [Bug-Intake](Bug-Intake.md) instead.

---

## Copy-paste agent prompt

In a new chat (general — not a lane):

```
Epic intake for <epic> — follow docs/process/Epic-Intake.md:

1. Pull the epic and its child tickets from {{TRACKER}} (AC, links, status, assignee)
2. Scaffold {{SPECS_HOME}}/<ID>-<slug>/ from docs/templates/
3. Draft Epic.md (problem, approach, system path, ticket table, dependency graph, retro schedule)
4. Create Open-Questions.md — tag BLOCKING / NON-BLOCKING / DEFERRED (POC OK)
5. Stub Specs/<ticket>/Product.md for each child ticket (AC from the tracker, draft sizing Quick|Standard|Complex)
6. Seed Handoffs.md with stakeholders, contacts, copy-ready asks
7. Log research in Research tables, with sources and dates
8. Flag any conflict with docs/project/Constitution.md, and any new technology that needs Stack-Research
9. Session note in Sessions/

Do not write code or open PRs. Tell me which ticket to start first and which lane (role-product, or role-architect for Quick).
```

---

## Intake checklist

### Phase 1 — Pull context

- [ ] Epic summary, description, AC, labels, stakeholder notes
- [ ] All child tickets: key, title, status, AC, blocks / blocked by
- [ ] Related epics, external tickets, linked docs
- [ ] Prior art in `{{SPECS_HOME}}/`, `Learnings.md`, `docs/project/Glossary/`, `docs/project/Explainers/`
- [ ] **Conversation sweep.** Epics are usually discussed before they're ticketed. Search the team's chat,
      email or meeting notes (whatever the project uses, read-only) for the epic name and keys, 8–12 weeks
      back. Look for: the original ask and who made it, scope already negotiated away, prior attempts,
      decisions made in a thread. Log hits in Research as a paraphrase plus a pointer (place · author · UTC
      time), no personal data

### Phase 2 — Scaffold

Create `{{SPECS_HOME}}/<ID>-<slug>/`:

| File / folder | Template | Purpose |
|---|---|---|
| `Epic.md` | `epic.md` | Rollup, ticket table, dependency graph |
| `Open-Questions.md` | `open-questions.md` | Master question list |
| `Decisions.md` | `decision.md` (per entry) | Append-only choices |
| `Learnings.md` | — | Surprises worth keeping |
| `Handoffs.md` | `handoffs.md` | Stakeholders, copy-ready asks (when other people are involved) |
| `Sessions/` | `session.md` | Audit trail |
| `Specs/<ticket>/Product.md` | `spec-product.md` | One stub per child ticket |

**Folder naming:** `<ID>-<short-slug>`, where `<ID>` is the tracker key.

### Phase 3 — Investigate and document

Work through these **before** declaring the epic ready for ticket 1. Log findings in Research tables and
`Open-Questions.md`.

**System path and code**
- [ ] End-to-end path in plain language (user action or input → components → storage → output/consumer)
- [ ] Repos and modules touched; existing patterns to mirror (MUST 2)
- [ ] Contract changes (APIs, schemas, shared libraries, events) and the deploy order they imply
- [ ] Any component that needs a technology choice → [Stack-Research](Stack-Research.md), recorded in
      `docs/project/Stack-Decision.md`

**Stakeholders and handoffs**
- [ ] **Business owner** — who cares if this ships? (The conversation sweep usually answers this.)
- [ ] **Other teams** — anyone whose system you touch or who consumes your output
- [ ] **Verifier** — who confirms it works in production?
- [ ] Copy-ready handoff text in `Handoffs.md`. Agents draft; humans send (MUST NOT 3)

**Technical unknowns**
- [ ] Data shape, formats and units (timestamps, currency, encodings). Check what's checkable before tagging
      it BLOCKING (MUST 6)
- [ ] Volume and scale; whether a backfill or migration is needed
- [ ] Environments and access — what agents can read, what needs a run request ([Live-Reads](Live-Reads.md))
- [ ] Constitution conflicts

**Shape of the work**
- [ ] Draft sizing for each ticket (Quick / Standard / Complex)
- [ ] Dependency graph (Mermaid) — what can run in parallel, what's sequential
- [ ] Which tickets are likely to need slicing ([Slicing](Slicing.md))
- [ ] Retro schedule: after the first ticket merges, and at epic close

### Phase 4 — Hand off

- [ ] `Epic.md` ticket table complete, with sizing and first lane per ticket
- [ ] `Open-Questions.md` rolled up and tagged
- [ ] Session note written
- [ ] Tell {{OWNER}}: which ticket first, which lane, and **start a new chat** for it

---

## What epic intake is not

| Don't | Why |
|---|---|
| Write code, open branches or PRs | Intake scopes the work; lanes do it |
| Decide architecture | That's the Architect lane, per ticket. Intake records options and unknowns |
| Send messages to stakeholders | Draft them in Handoffs.md; a human sends |
| Create every spec file | Product stubs only. Later lanes create their own specs |
