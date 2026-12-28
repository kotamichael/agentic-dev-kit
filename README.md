# agentic-dev-kit

A portable, tech-agnostic setup for building software with AI coding agents (Claude Code, Cursor, or anything that
reads `AGENTS.md`) **with a human firmly in the loop**. One prompt points an agent at [`BOOTSTRAP.md`](BOOTSTRAP.md),
and it scaffolds a project that has:

- **Lanes.** Product → Architect → Developer → Peer Review → QA, plus Triage for bugs and Scribe for the record. Each
  lane runs in a fresh chat, writes a spec, and stops at a sign-off gate. **Specialist lanes** (UI/UX, security,
  privacy, financial correctness, performance, compliance, model evals, or one you design) are proposed from the
  bootstrap prompt and intake, registered per project, and inserted into a ticket's chain only when its triggers fire.
- **Guardrails.** A fail-closed hook (`.agent/hooks/guard.py`) plus deny rules. Agents can't push to protected
  branches, force-push, merge PRs, publish packages, apply infrastructure, deploy to production, post as the human, or
  read secrets. Sensitive reads turn into **run requests** that the human runs and answers.
- **Review discipline.** A test matrix before code, bug fixes that need a test that fails before and passes after,
  "no handoff report, not done", no green-by-cheating, PR descriptions rewritten at HEAD, and slicing big work into
  PRs of about 400 lines or fewer.
- **Coaching.** Every lane briefs, teaches one thing and checks that it landed, so the human can explain and debug
  what ships.
- **Researched stack choices.** The bootstrap classifies the project (web app, API, CLI, library, mobile, data
  pipeline, desktop, infrastructure, AI/LLM app, or other). It researches current options for each decision area,
  verifies versions, and lets the human pick, recording each choice as an ADR. Nothing comes from habit.

## Use it

On any machine with `git` and `python3` (3.9+):

```bash
git clone <this repo's URL> ~/agentic-dev-kit
```

Then open your agent in the folder where the project should live (or in an existing repo), and paste:

```text
Read ~/agentic-dev-kit/BOOTSTRAP.md and follow it to scaffold a new project in ./<project-folder>.
Owner: <your name>. Project: <name>.
What it is: <a few sentences: what it does, for whom, any constraints you already know — hosting, deadline,
languages your team knows, compliance>.
```

More variants (adopt an existing repo, bootstrap without a stack in mind, upgrade) are in [`PROMPTS.md`](PROMPTS.md).

The agent works through the bootstrap one decision at a time. It installs the guardrails first, asks you to restart
the session so they load, interviews you on requirements, researches the stack, tailors the rules, builds a walking
skeleton that passes its own checks, and ends by naming the first ticket and lane.

## What's in this repo

| Path | What | Installed into a project? |
|---|---|---|
| `BOOTSTRAP.md` | The step-by-step procedure the bootstrap agent follows | No (read from here) |
| `PROMPTS.md` | Copy-paste prompts | No |
| `stack-research/lanes/` | Specialist-lane catalog: signals, registry entry, checklists, QA rows, P-rule candidates | No (read at bootstrap) |
| `stack-research/project-types/` | Per-project-type playbooks: decision areas, test layers, walking skeleton, guard additions, candidate rules | No (read at bootstrap) |
| `scripts/install.py` | Installs or upgrades the kit into a project (standard-library Python) | No |
| `scripts/check_kit.py` | Lints this repo: placeholders, JSON, guard tests, optional private-term scan | No |
| `kit/agent/` | Always-on rules, lane skills, the run-request skill, guard, handoff check, rule sync → `.agent/` | Yes |
| `kit/docs/process/` | The full process: Workflow, Slicing, Bug-Intake, Epic-Intake, Coaching, Live-Reads, PR-Descriptions, Release, Stack-Research, Why | Yes (kit-owned) |
| `kit/docs/templates/` | Spec templates for every lane, plus epic, bug, ADR, session, retro, glossary card, explainer, run requests | Yes (kit-owned) |
| `kit/docs/project/` | Seeds: Constitution, Overview, Stack-Decision, Engineering-Standards, Learning-Profile, Decisions, … | Yes (project-owned) |
| `kit/AGENTS.md`, `kit/CLAUDE.md`, `kit/claude/`, `kit/cursor/`, `kit/github/` | Agent entry points, editor settings, PR template | Yes (project-owned; settings merged) |

**Kit-owned** files are replaced on upgrade. **Project-owned** files are written once and then belong to the
project; the installer never overwrites them.

## What a scaffolded project looks like

```
my-app/
├── AGENTS.md                 ← facts every agent loads: what it is, stack, commands, layout
├── CLAUDE.md                 ← @imports AGENTS.md and the always-on rules
├── .agent/
│   ├── kit.json              ← owner, tracker, branches, checks, coaching dial
│   ├── rules/                ← workflow · coaching · pr-description (source) · lanes (generated roster)
│   ├── skills/role-*/        ← the seven core lanes + any specialist lanes (source of truth)
│   ├── skills/run-request/   ← task skill: hand a sensitive read to the human
│   ├── new_lane.py, lane-template/ ← add / list / retire specialist lanes
│   ├── hooks/                ← guard.py + guard.json + test_guard.py · handoff_check.py
│   └── sync_rules.py         ← regenerates .claude/skills and .cursor/rules from the above
├── .claude/settings.json     ← guard hook + deny rules (Claude Code)
├── .cursor/hooks.json, rules/← guard hook + generated rules (Cursor)
├── docs/
│   ├── process/              ← how we work
│   ├── templates/            ← spec templates
│   ├── project/              ← Constitution, Stack-Decision (ADRs), Engineering-Standards, Learning-Profile, Glossary, Explainers
│   └── work/<ID>-<slug>/     ← epics and bugs: Epic.md, Open-Questions, Decisions, Sessions/, Specs/<ticket>/<Lane>.md
└── .github/pull_request_template.md
```

## How the pieces enforce each other

| Layer | Enforces | Can an agent change it? |
|---|---|---|
| Constitution (`docs/project/Constitution.md`) | The rules, in words. Peer Review and QA block merge on a violation | Only with the owner's approval (amendment log) |
| Guard hook + `guard.json` | Writes and sensitive reads, at the tool-call level, in Claude Code and Cursor | No: deny rules plus the guard protect `.agent/hooks/`, `.claude/settings.json`, `.cursor/hooks.json` |
| Handoff check | Tests, lint and types pass before a lane hands off; the report header is pasted and checked against the PR head | The checks list lives in `kit.json`; loosening it is a review BLOCKING |
| Lanes + fresh chats | Separation of duties: the reviewer and QA never share a chat with the author | — |
| CI + branch protection | The final gate on the git host | Owner-configured (bootstrap step 10) |

The guard is a **backstop**, not the rule. It reads command strings, so a script or a package script can hide a
command. The playbooks add the common deploy scripts to `guard.json`, and the Constitution covers the rest.

## Customizing the kit itself

- Change the process: edit `kit/docs/process/` and `kit/agent/`, bump `VERSION`, add a `CHANGELOG.md` row, and run
  `python3 scripts/check_kit.py`.
- In a project, the owner upgrades with `python3 ~/agentic-dev-kit/scripts/install.py --target . --upgrade`
  (the guard blocks agents from running it).
- A project can evolve its own copy: edit `.agent/rules` or `.agent/skills`, then run `python3 .agent/sync_rules.py`.
- Add a specialist lane to a project: `python3 .agent/new_lane.py add …` (see `docs/process/Lanes.md`).

## Requirements

- `git`, and `python3` 3.9+ on the PATH that the editor uses. Hooks use only the standard library.
- Claude Code (project `.claude/settings.json` hooks and skills) and/or Cursor (project `.cursor/hooks.json` and
  `.cursor/rules`). Other agents get `AGENTS.md` and the docs, but no hook enforcement.
