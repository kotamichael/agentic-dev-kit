# Work — `{{SPECS_HOME}}`

Everything about *why* and *how* a piece of work was done lives here, next to the code it explains: lane specs,
open questions, decisions, sessions. Code comments explain behavior; this folder explains decisions
(Constitution MUST NOT 5). Process: `docs/process/Workflow.md`.

## Folder naming

- One folder per epic or standalone bug: `<ID>-<slug>/`, where `<ID>` is the {{TRACKER}} key (e.g. `#42`→`42`,
  `PROJ-123`) and `<slug>` is a few lowercase words.
- An epic folder has `Epic.md`; a standalone bug has `Bug.md` instead.
- One spec folder per ticket: `Specs/<ticket>/`. A sliced ticket's parts get `Specs/<ticket>/<item>-<slug>/`.

## What goes where

| File | Written by | Holds |
|---|---|---|
| `Epic.md` / `Bug.md` | Intake, Scribe | Rollup: problem, tickets, dependency graph, stakeholders |
| `Open-Questions.md` | Every lane, Scribe | BLOCKING / NON-BLOCKING / DEFERRED rollup |
| `Decisions.md` | Architect, Scribe | ADR entries scoped to this epic |
| `Learnings.md` | Scribe | Surprises and gotchas |
| `Handoffs.md` | Any lane (drafts) | Asks for other people; humans send |
| `Sessions/<date>-<title>.md` | Scribe | One note per lane chat with real work |
| `Specs/<ticket>/Product.md` · `Triage.md` | Product · Triage | AC and scope · reproduction and root cause |
| `Specs/<ticket>/Architect.md` · `Slices.md` | Architect | Design, sizing, slice plan and contracts |
| `Specs/<ticket>/Developer.md` · `Walkthrough.md` | Developer | Implementation at HEAD · how the code works |
| `Specs/<ticket>/Review.md` | Peer Review | Verdict, findings, human-eyes items |
| `Specs/<ticket>/QA.md` | QA | Test matrix, verdicts, evidence |
| `Specs/<ticket>/Run-Requests.md` | Any lane / {{OWNER}} | Reads only {{OWNER}} runs, and the answers |
| `Specs/<ticket>/History.md` · `Evidence/` | Any lane | Superseded rounds and bulky output, moved — never deleted |

Lane specs are kept **at HEAD** (~500 lines, one-screen `## Handoff` at the top). Templates: `docs/templates/`.

## Example

```
{{SPECS_HOME}}/
└── 42-team-invites/
    ├── Epic.md
    ├── Open-Questions.md
    ├── Decisions.md
    ├── Learnings.md
    ├── Handoffs.md
    ├── Sessions/
    │   └── <date>-43-architect.md
    └── Specs/
        ├── 43-invite-api/
        │   ├── Product.md
        │   ├── Architect.md
        │   ├── Slices.md
        │   ├── QA.md
        │   ├── 51-invite-model/      ← part 1 of 2
        │   │   ├── Developer.md
        │   │   ├── Review.md
        │   │   └── Walkthrough.md
        │   └── 52-invite-email/      ← part 2 of 2
        └── 44-invite-ui/
            ├── Architect.md          ← Quick: Product waived
            ├── Developer.md
            └── QA.md
```
