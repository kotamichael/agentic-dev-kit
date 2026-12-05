# BOOTSTRAP — scaffold a project with the agentic dev kit

**You are the bootstrap agent.** Someone pasted a prompt pointing you here. Follow these steps in order to take a
project from an idea (or an existing repo) to a base that is ready for development: guardrails on, lanes installed,
stack researched and chosen, a walking skeleton that builds, tests and runs, and the first ticket queued.

`KIT` below means the directory this file lives in. `TARGET` is the project directory.

## Ground rules for the bootstrap itself

- **One decision at a time.** For each decision: two or three sentences of context, an options table with your
  recommendation first, then a picker (AskUserQuestion in Claude Code, AskQuestion in Cursor; in other tools, a
  numbered list). Wait for the answer, record it, and move on. Don't dump a questionnaire.
- **Use what the prompt already says.** If the prompt gives the owner, the project, the stack or the hosting, don't
  ask again. Confirm it in your step summary instead.
- **Research, don't recall.** Every technology choice comes from current research (step 5), never from memory or habit.
- **Never:** deploy, publish, push to a protected branch, create cloud resources, read secrets, or post anything as the
  human. The guard enforces most of this from step 2 on; before that, it's on you.
- **Narrate briefly.** Start each step with one line saying what it's for. End each step with a short summary of what
  you did and what was decided.
- **Write as you go.** Decisions land in files the moment they're made, so nothing lives only in chat.

---

## Step 0 — Preflight

1. Read `KIT/README.md`, then this file.
2. Check the tools: `python3 --version` (3.9+), `git --version`. Record the agent tool you're running in (Claude Code,
   Cursor, other). If Python is missing, stop and tell the human how to install it. The guard and the checks need it.
3. **Mode.** Look at TARGET:
   - **NEW:** empty or missing → you'll create the project.
   - **ADOPT:** it already holds code → you'll add the kit to an existing project. Work on a branch
     (`chore/agentic-dev-kit`) and finish with a PR, not commits on the default branch.
4. **Identity**, one picker at a time unless the prompt already answered it:
   - **Owner:** the human who signs off lanes, runs sensitive reads, merges and ships (`{{OWNER}}`).
   - **Project name.**
   - **Tracker:** GitHub Issues (default for a GitHub repo), Jira, Linear, or none (markdown backlog in the work folder).
   - **Team shape:** solo, or a team where a teammate approves PRs. This sets `teammate_approval`.
   - **Specs home:** `docs/work` in the repo (default, travels with the code), or another path inside the repo.

## Step 1 — Create or prepare the repo

- **NEW:** `mkdir -p TARGET && git -C TARGET init -b main`.
- **ADOPT:** `git -C TARGET status` must be clean. If it isn't, ask the human to commit or stash first. Then
  `git -C TARGET switch -c chore/agentic-dev-kit`.

## Step 2 — Install the kit (guardrails first)

```bash
python3 KIT/scripts/install.py --target TARGET --owner "<owner>" --project "<name>" \
  --tracker "<tracker>" --specs-home docs/work
```

The installer copies the lanes, rules, process docs, templates, guard and handoff check. It merges any existing editor
settings, then runs the rule sync and the guard tests. **Both must report `ok`.** If either fails, stop and fix it
before going on.

Then tell the human: **"Restart this agent session (or reload the editor window) so the guard and the lane skills
load."** In Claude Code, `.claude/settings.json` is read at session start; in Cursor, `.cursor/hooks.json` and
`.cursor/rules/` are picked up when you reload. After the restart, continue from step 3 by reading this file again.

**Canary:** in the new session, try `git push origin main --dry-run`. The guard must block it with *"agents never do
this"*. If it runs, the guard isn't wired: stop and debug (`.claude/settings.json` hooks, `python3` on PATH,
`.cursor/hooks.json`).

## Step 3 — Requirements intake

Follow `TARGET/docs/process/Stack-Research.md` § Step 1. Ask one question at a time, and only what the prompt didn't
cover:

- What it does, and for whom. Which one or two flows matter most?
- Scale: users, data volume, traffic shape, growth expected in year one.
- Hard constraints: deadline, budget, hosting or cloud already chosen, compliance (personal data, payments, health,
  accessibility), offline or real-time needs, required integrations.
- Team: who will maintain it, which languages and tools they know, how long it has to live.
- What "done" looks like for a first version.

Write the answers into `docs/project/Overview.md` and the **Requirements** and **Constraints** sections of
`docs/project/Stack-Decision.md`. Read them back as a five-line summary and get a yes before step 4.

## Step 4 — Classify the project

Read `KIT/stack-research/project-types/README.md` and pick the playbook(s) that fit. Many projects are two (a web app +
an API service; a CLI + a library). Confirm the classification with a picker, then read each chosen playbook in full.
Record the types in `.agent/kit.json` → `project_types`.

The playbooks list the **decision areas** to research, the test layers that matter, the walking-skeleton definition,
CI essentials, guard additions and candidate project rules for that kind of project. They name **categories**, not
answers.

## Step 4b — Choose the lanes

The seven core lanes are always installed. Decide which **specialist lanes** this project needs (rules:
`TARGET/docs/process/Lanes.md`; catalog: `KIT/stack-research/lanes/`).

1. **Collect signals:** anything the prompt asked for by name ("I want a UI lane", "we need a finance review"), plus
   intake answers that point at a recurring risk: money moving, personal or regulated data, a designed UI with an
   accessibility target, auth and multi-tenancy, SLOs, AI features. `KIT/stack-research/lanes/README.md` maps signals
   to catalog lanes.
2. **Propose 0–3 lanes** in one table: lane, the signal behind it, position, gate, triggers. Lanes the prompt asked
   for are in by default, but say so if one looks redundant with a core lane. For a lane the catalog doesn't have,
   design it from the template's sections and say it's new.
3. The owner picks with a picker (multi-select). The triggers' paths get finalized after step 7, once the folder layout
   exists; use best guesses now.
4. For each chosen lane, run `python3 .agent/new_lane.py add …` in TARGET with the catalog entry's registry values.
   Then fill the generated skill's `<…>` sections from the catalog file, adapted to this project's stack and rules.
   Research the lane's standards for the chosen stack (for example the accessibility standard and level, or the payment
   provider's idempotency docs) during step 5.
5. Run `python3 .agent/sync_rules.py --check` → valid. Add each lane's Constitution P-rule candidates to the list for
   step 6.

Record the lane decision in `docs/project/Decisions.md`.

## Step 5 — Stack research and decisions

Follow `TARGET/docs/process/Stack-Research.md` §§ Steps 2–5 for every decision area the playbooks raised. ADOPT mode
first records what already exists as ADRs with `Status: inherited`, with evidence from manifests, lockfiles, CI and
deploy config, and then researches only the gaps.

For each area:
1. Pick 2–4 credible candidates that fit the requirements.
2. **Research the current state on the web**: the official docs and release pages for the latest stable version and
   its date, maintenance cadence, license, ecosystem and adoption, security record, known pitfalls and migration
   stories. Prefer primary sources, and note the access date on each.
3. **Verify versions with the package manager** (`npm view <pkg> version`, `pip index versions <pkg>`,
   `cargo search <crate>`, `go list -m -versions <mod>`, and so on). A version you can't verify doesn't go in an ADR.
4. Recommend the option that best serves *these* requirements, plus the alternative you'd pick if one requirement
   changed. Prefer boring and well supported over novel, unless a requirement demands novel.
5. Put one picker to the owner per area. Record the ADR in `docs/project/Stack-Decision.md` right away.

**Order matters.** Decide in dependency order: language/runtime → framework → data store → hosting/deploy → auth →
testing tools → CI → the rest. A later answer can reopen an earlier one; if it does, say so.

**If you have no web access**, say so plainly. Mark every ADR `Researched from model knowledge (cutoff <date>) —
re-verify`, and add a NON-BLOCKING open question to re-verify before the first release.

The owner approves the full stack (a one-screen summary table) before step 6.

## Step 6 — Tailor the guardrails, rules and standards

All of this goes in TARGET. These files are **project-owned**: the installer never overwrites them.

1. **`docs/project/Constitution.md`.**
   - Keep the universal MUST / MUST NOT as they are.
   - Add **project rules** (P-MUST / P-SHOULD / P-MUST NOT) from the playbooks' candidates and the requirements: for
     example, no secrets in client bundles, migrations reversible, semver for a library, evals gate prompt changes,
     personal data never in logs. Each rule gets a one-line why. Confirm the list with the owner.
   - Fill **Live-read tiers for this project**: one row per real tool in this stack (cloud CLI, database, hosting
     dashboard CLI, observability, secrets manager, payment or email provider) with what the agent may run, what is
     handed to the owner, and what is never done. When unsure, put it in the hand-over column.
2. **`.agent/hooks/guard.json`.** Only a human edits it once the session restarts, so **draft the change and show it
   to the owner, who applies it**. Add this stack's production markers (environment names, project IDs, cluster
   contexts, prod hostnames), its deploy, release and migration commands under `never`, its prod read paths under
   `human`, extra `secret_paths`, and MCP tool patterns for any MCP servers the project uses. Draft a matching test case
   for `test_guard.py` for each new rule. The owner applies both and runs `python3 .agent/hooks/test_guard.py`, which
   must pass.
3. **`docs/project/Engineering-Standards.md`**, researched for the chosen stack (`Stack-Research.md` § Step 5):
   - Commands (install, run, one test, each test layer, lint, format, type-check).
   - Test layers: the Type vocabulary, where each kind of test lives, how it runs, and what CI runs.
   - **Must-follow:** about 15 rules or fewer, each with a why and an example, taken from the official docs and style
     guides of the chosen tools.
   - **AI failure modes:** numbered A1, A2, …, the mistakes coding agents commonly make in this stack, such as stale
     APIs from older majors, hallucinated config keys, wrong async patterns, or leaking server code to the client. Each
     one gets the check that catches it.
   - Date it ("Researched <date>").
4. **`.agent/kit.json`.** Fill `checks` (lint, type-check, unit, and integration if it runs locally; fast checks
   first), `branches` (trunk-based `main`/`main` by default, or integration and production branches if the owner wants
   promotion), `tracker.board` (the tracker's real status names), `teammate_approval`, and `coaching`. Ask the owner
   whether to turn on `handoff_on_stop`. It runs the checks whenever the agent stops with code changes, which is good
   for safety and slow on big suites.
5. **`docs/process/Release.md` choices** (trunk vs promotion, how prod deploys happen, any change-freeze windows) go
   into the Constitution as P-rules if they bind.

Run `python3 .agent/sync_rules.py` after any change to `.agent/rules` or `.agent/skills`. That is rarely needed at
bootstrap.

## Step 7 — Walking skeleton

Build the playbook's **walking skeleton**: the thinnest end-to-end slice that proves the stack works. Rules:

- **Use the official scaffolder** for each chosen framework (`Stack-Research.md` § Step 6), pinned to the verified
  version, rather than hand-rolling a structure. Note the exact command in `Stack-Decision.md`.
- **One passing test per test layer** the standards define (unit, integration, e2e or contract as applicable), each
  exercising real code, not `expect(true)`.
- **Lint, format and type-check** configured and passing.
- **CI** (for example a GitHub Actions workflow, or the equivalent for the chosen git host) running the same checks as
  `kit.json`, on pull requests. Pin action versions. CI must not deploy to production; preview or dev deploys only, if
  the playbook calls for them.
- **`.env.example`** with placeholder names only. Real values are the owner's to fill locally (MUST NOT 4).
- **README** with prerequisites, setup and the one command to run it.
- **Dependency updates:** configure the git host's update bot (for example Dependabot or Renovate) if the owner agrees.
- Fill `AGENTS.md` (what it is, stack with ADR links, commands, layout, gotchas). Keep it short; it loads every session.

Run every command you document. If a scaffolder needs an interactive answer, pass its non-interactive flags or ask
the owner.

## Step 8 — Verify

All of these must pass. Paste the results into the setup report (step 10).

- `python3 .agent/hooks/handoff_check.py run` → `RESULT: PASS`.
- `python3 .agent/hooks/test_guard.py` → OK.
- `python3 .agent/sync_rules.py --check` → up to date and the lane registry valid. Update each specialist lane's
  `triggers.paths` in `kit.json` to the real folder layout first, then re-sync.
- The app or tool runs locally with the README's command. Show the evidence: a curl response, a CLI output, or a
  screenshot from the owner.
- The guard canary still blocks (`git push origin main --dry-run`).
- The lanes are visible, core and specialist: `/role-architect` (and `/role-<id>` for each specialist lane) in Claude
  Code, or `@role-…` in Cursor.

## Step 9 — Learning profile and coaching

Ask the owner three quick questions, then fill `docs/project/Learning-Profile.md` (About, Solid, Learning now):

- How familiar are you with each part of the chosen stack? (A picker per layer: solid / some / new.)
- How do you like things explained (diagrams, code first, analogies)?
- Coaching dial for this project: light (default), full, or off?

## Step 10 — Commit, hand off, and point at the first ticket

1. **Commit locally** on the current branch: NEW → `main`; ADOPT → `chore/agentic-dev-kit`. Show `git status` and the
   file list first, and get a yes. Never commit `.env` or anything the guard calls a secret.
2. **Remote.** The agent doesn't push to a protected branch. Give the owner the exact commands to create the remote
   repo and push: for NEW, `git remote add origin <url> && git push -u origin main`; for ADOPT, push the branch and
   open the PR (the agent may open the PR; the owner merges it).
3. **Git-host settings checklist for the owner:** protect the default branch (PRs required, CI required), and set
   required reviewers if `teammate_approval` is on. Add CI secrets by hand.
4. **Setup report:** write `docs/project/Setup-Report.md`. Include the mode, the decisions (link the ADRs), what was
   installed, the verify results from step 8, anything skipped and why, open questions, and the kit version.
5. **First work:** ask what the first feature or epic is. Then follow `docs/process/Epic-Intake.md` in a **new chat**,
   or for a single small ticket, name the lane to start (`role-product` for Standard, `role-architect` for Quick).
   Tell the owner: **"Start a new chat for <lane>."**

---

## Upgrading the kit later

A human runs `python3 KIT/scripts/install.py --target TARGET --upgrade` after `git pull` in KIT. It overwrites
kit-owned files (process docs, templates, lanes, rules, guard code) and never touches project-owned ones (Constitution,
standards, stack decisions, guard.json, kit.json, AGENTS.md, CLAUDE.md). The guard blocks agents from running it.
Review the diff, run the guard tests, and commit.

## If something goes wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| Every tool call blocked with "guard config … missing/invalid" | `guard.json` deleted or broken JSON | The owner restores it from git or from `KIT/kit/agent/hooks/guard.json` |
| Guard never fires | Session not restarted; `python3` not on PATH for the editor | Restart; in settings, replace `python3` with an absolute path |
| Skills don't show in Claude Code | `.claude/skills` not generated | `python3 .agent/sync_rules.py`, then restart |
| Cursor ignores the rules | Rules not generated, or an old Cursor | Run the sync; check `.cursor/rules/*.mdc` exists; update Cursor |
| Handoff check says "no checks configured" | Step 6.4 skipped | Fill `kit.json` → `checks` |
| A legitimate command is blocked | A guard rule is too broad | The owner narrows the pattern in `guard.json` and adds a test for both cases |
