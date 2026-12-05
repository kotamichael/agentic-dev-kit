# Specialist lanes — catalog

**Kit-only.** The bootstrap agent reads this at BOOTSTRAP step 4/6 to decide which specialist lanes a project
needs. Chosen lanes are generated into the project as skills (`.agent/skills/role-<id>/SKILL.md`, from
`.agent/lane-template/SKILL.md` (created with `python3 .agent/new_lane.py add …`)) and registered in `.agent/kit.json` → `lanes`.

## What a specialist lane is

The seven core lanes (Product, Triage, Architect, Developer, Peer Review, QA, Scribe) cover every ticket. A
**specialist lane** adds expertise the core lanes don't hold deeply enough for a *recurring* kind of risk: money
math, accessibility, threat modeling, regulated data, model quality. It runs only on tickets that trigger it, in its
own fresh chat, writes its own spec, and ends with a verdict.

Like every lane, it reads the Constitution, Engineering-Standards and the earlier specs; it is read-only on
production (MUST 5, MUST NOT 3); it follows coaching (opening briefing, one teaching moment and one check); and it
ends with *"Run Scribe now, or mark it pending?"*

## When to add one

Add a lane when **all** hold:
- The intake names a requirement or domain that creates a **recurring** risk (it will touch many tickets, not one).
- Getting it wrong is expensive or hard to see in review: silent money errors, a locked-out user, a data breach, a
  failed audit, a model regression.
- The checks need **domain judgment**, not just a test row.

## When not to

- **One-off concern** → a QA matrix row, or one line in the Architect spec.
- **A rule that's always true** → a Constitution P-rule (e.g. "money is integer minor units") plus a guard or lint
  check. Rules don't need a lane; judgment does.
- **Avoid lane sprawl.** Aim for **0–3** specialist lanes. Every lane is another chat and another gate per ticket.
  If the owner wants more, make the extras `advisory` and trigger them narrowly by path.

## How the bootstrap picks

Map intake signals to catalog entries. Propose the matches with a picker; the owner chooses. Record the choice and
why in `docs/project/Decisions.md` (a "Lanes" decision); `new_lane.py` writes `kit.json`.

| Intake signal | Lane |
|---|---|
| End users interact through screens; brand or design system; accessibility or legal a11y requirement | [ui-ux](ui-ux.md) |
| Logins, roles, multi-tenant, public internet exposure, payments, file uploads, admin tools | [security](security.md) |
| Personal data about users or customers; analytics/tracking; deletion/export requests; EU/California users | [privacy-data](privacy-data.md) |
| Money moves or is computed: payments, invoices, payouts, balances, pricing, tax, credits | [financial-correctness](financial-correctness.md) |
| Stated latency/throughput targets, SLOs, high traffic, large data, real-time | [performance-reliability](performance-reliability.md) |
| Health, finance, legal, children, education, government; any named regulation or audit | [compliance-regulated](compliance-regulated.md) |
| LLM or ML features: generation, classification, ranking, agents, RAG | [data-ml-evals](data-ml-evals.md) |

Typical sets: a SaaS web app → `ui-ux` + `security`; a payments service → `financial-correctness` + `security`;
a health app → `compliance-regulated` + `privacy-data` + `security` (privacy folds into compliance if the owner
prefers fewer lanes); an internal CLI → none.

## Positions in the chain

`after` names the core step the lane follows; its sign-off (if `blocking`) is required before the next core step.

```
Product ─► [after: product] ─► Architect ─► [after: architect] ─► QA matrix ─► Developer ─► [after: developer]
   ─► Peer Review ─► [after: reviewer] ─► Human LGTM ─► QA verify ─► [after: qa] ─► merge
```

| `after` | Use for | Example |
|---|---|---|
| `product` | Shaping requirements before design | compliance-regulated (which controls apply) |
| `architect` | Design-time review of the plan, before code | ui-ux design pass, security threat model, financial invariants |
| `developer` | Reviewing the built thing before peer review | performance check on the real queries |
| `reviewer` | A specialist second review of the diff | security review of an auth change |
| `qa` | Final verification before merge | evals run on the merged prompt |

**Two touchpoints.** A lane that designs *and* verifies registers **once**, with `"after"` for the design pass and an
optional `"verify_after"` for the verify pass (e.g. ui-ux: `"after": "architect"`, `"verify_after": "developer"`).
The same skill runs both; the verify pass rewrites the same spec at HEAD with a `## Verify` section and its own
verdict. Don't register two entries for one lane.

Architect.md § Lanes lists which specialist lanes a ticket triggers and why (paths, labels or keywords matched, or a
judgment call). Peer Review checks that each triggered blocking lane signed off; QA checks the rows it handed over.

## Blocking vs advisory

- **blocking** — the next core step waits for the lane's sign-off. Use where a miss is costly or irreversible: money,
  auth, personal data, regulated data, a stated SLO, a WCAG commitment.
- **advisory** — findings are recorded and the chain continues; SUGGEST-level items go to Peer Review. Use for
  quality-of-craft concerns or while a lane is new and its triggers are being tuned.
- A lane can be advisory by default and blocking on specific paths: say so in its spec and Architect.md § Lanes.

`sizes` limits which ticket sizes it runs on; Quick tickets skip unless a `paths` trigger matches.

## Writing a lane not in the catalog

Copy any catalog file's shape and fill: id/name · signals · registry entry · position and why · inputs · checklist
(concrete, expert-grade, 8–15 items) · output spec skeleton · verdict vocabulary · rows handed to QA · P-rule
candidates · guard additions · teaching moment · research prompts. Then generate the skill from
`.agent/lane-template/SKILL.md` (created with `python3 .agent/new_lane.py add …`) with those sections. Domain examples: games (balance/economy), hardware/firmware
(safety interlocks), content/editorial (tone, legal review), localization, accessibility-only, data warehouse
(modeling/lineage), DevEx/platform (API ergonomics, breaking changes).

## Research before finalizing a lane

Each lane lists **research prompts**. At bootstrap, look them up for the chosen stack (current standard versions,
the provider's docs, the framework's tooling) and write the results into the lane's skill and
Engineering-Standards, with sources and access dates. Don't freeze a standard version from memory.
