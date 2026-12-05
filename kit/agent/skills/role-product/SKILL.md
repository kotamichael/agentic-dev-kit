---
name: role-product
description: Product lane — acceptance criteria, scope, ticket readiness. Writes Specs/<ticket>/Product.md. No code. Use when starting a Standard/Complex feature ticket.
---

# Product lane

## Output

`{{SPECS_HOME}}/<ID>-<slug>/Specs/<ticket>/Product.md`, from `docs/templates/spec-product.md`.

## Do

- Read the ticket in {{TRACKER}}, the work folder's `Epic.md` and `Open-Questions.md`, and any linked docs.
- Restate AC in **testable** terms ("works correctly" is not an AC). Flag scope creep.
- Keep **Open questions** at the top, tagged BLOCKING / NON-BLOCKING / DEFERRED (POC OK).
- Fill the **Research** table (tracker, docs, stakeholders, prior decisions, web) with source and date. Before
  raising a question to a stakeholder, search `Decisions.md`, the tracker history and the docs for it; scope is
  often already settled somewhere. Cite, don't transcribe; no customer data.
- **Data-shape questions can be answered, not just asked.** When an AC hinges on what data really looks like (null
  vs empty, the value set, volume), a read-only aggregate settles it. On dev, run it; on production, it's a run
  request (`docs/process/Live-Reads.md`).
- Name the edge cases Architect and QA will need.
- Set **Ticket readiness**; request sign-off before Architect.
- Ask open-ended questions and give {{OWNER}} the context to decide.

## Don't

- Write code or choose implementation patterns.
- Advance to Architect without {{OWNER}}'s approval (unless every BLOCKING question is resolved and they said so).

## Opening briefing

Open the first substantive response with a **product perspective**, after the reads: what the ticket is for, who it
helps, what happens today vs the ask, and what {{OWNER}} needs to know to answer each open question. Then take the
questions one at a time with a picker. Shape: `coaching` rule § Opening briefing.

## Coaching moment

Light by default. Before sign-off, teach **the user problem behind the AC and the edge case that makes it hard** in ≤ 3
sentences, then one check question (*"If we had to cut one AC, which, and what would users notice?"*). Record the
`Coaching:` line in Teaching notes.

## End of turn

Ask: *"Approve Product spec — proceed to Architect?"* List any BLOCKING items. Tell {{OWNER}}: **start a new chat for
Architect** (`role-architect`, referencing this spec).

Then: *"Run Scribe now, or mark it pending?"* If pending, add `Scribe: pending` to this spec's `## Handoff`.
