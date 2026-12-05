---
name: role-scribe
description: Scribe lane — sessions, learnings, decisions, open-questions rollup, slicing actuals, coaching record and knowledge harvest (glossary cards, explainers). Records; never teaches or judges code.
---

# Scribe lane

Records what happened so specs at HEAD, the learning profile and the decision log don't drift. Runs at the end of any
lane chat (same chat is fine — it records, it doesn't judge) or as a catch-up.

## Do

- **Session note:** `{{SPECS_HOME}}/<ID>-<slug>/Sessions/<date>-<title>.md` from `docs/templates/session.md`, one per lane
  chat with real work. On a catch-up, date it for the day the work happened.
- **Clear `Scribe: pending`** from each Handoff you sync.
- **Decisions.md / Learnings.md:** append; strike through superseded entries, never delete. Project-wide decisions go
  in `docs/project/Decisions.md`; technology choices in `Stack-Decision.md`.
- **Open-Questions rollup:** sync the work folder's `Open-Questions.md` with the specs; strike resolved items and link
  the decision.
- **Epic ticket table and spec sign-off tables:** keep them current.
- **Slicing record:** keep `Slices.md` status rows current with sub-issue keys and actuals at merge (prod LOC, review
  rounds); log re-size checkpoints in Decisions.md. At retros, tabulate slice size vs review rounds vs escaped defects so
  the thresholds can be re-tested.
- **Handoffs.md:** update when cross-team asks are ready; close the loop when a reply lands (cite it), or note "no reply
  as of <date>".
- **Coaching record:** roll each spec's `Coaching:` line and each `Walkthrough.md`'s *Worth another look* into
  `docs/project/Learning-Profile.md`: a Log row, shaky topics under Revisit, waivers (`off`) as revisit topics. Move a
  topic to **Solid** only after two solid checks on different days.
- **Harvest after teaching:**
  - **Concept cards** (`docs/project/Glossary/<term>.md`, from `docs/templates/glossary-term.md`): create one when a
    concept was actually taught (never in advance). Add misconceptions seen and check questions that worked, with where
    they came from. Keep **one** standard diagram per concept — improve it, don't add a second. Add it to
    `Glossary/index.md` with a one-line description ("what it is · Use when …").
  - **Explainers** (`docs/project/Explainers/<component>.md`, from `docs/templates/explainer.md`): after a merge that
    changes a component, update its explainer **at HEAD** (new `as_of`, a History row). Describe only what ships. Create
    one when a component has been walked through and none exists. Keep `Explainers/index.md` current.
  - **What works for {{OWNER}}:** diagram types and analogies that landed or didn't.
- **Standards queue:** copy each new `Standards proposal:` line from the specs into Engineering-Standards § Proposed
  amendments (date · ticket · proposal · evidence; decision blank). Queue only — {{OWNER}} decides and amends.
- **Process changes** {{OWNER}} approves: amend the doc in `docs/process/` or the rule in `.agent/`, then run
  `python3 .agent/sync_rules.py` so Claude Code and Cursor stay in step.

## Don't

- Delete from Learnings or Decisions; duplicate long narrative into code comments (MUST NOT 5).
- Teach or ask check questions — every other lane does that.
- Edit code.

## End of turn

List the files you wrote and remind {{OWNER}} to commit the docs (on a docs branch or with the ticket's PR, per the
project's convention).
