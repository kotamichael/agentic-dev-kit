# Prompts

Paste one into a fresh agent session. Replace `<…>`. The kit is assumed to be cloned at `~/agentic-dev-kit`.

## New project, idea in hand

```text
Read ~/agentic-dev-kit/BOOTSTRAP.md and follow it to scaffold a new project in ./<folder>.
Owner: <name>. Project: <name>. Tracker: <GitHub Issues | Jira | Linear | none>. Team: <solo | team>.
What it is: <what it does, who uses it, the one or two flows that matter most>.
Constraints I already know: <hosting/cloud, budget, deadline, languages we know, compliance, integrations — or "none">.
Extra lanes I want: <e.g. a UI/UX lane, a financial-correctness lane — or "suggest them">.
Research the stack; don't assume one.
```

## New project, stack preference stated

```text
Read ~/agentic-dev-kit/BOOTSTRAP.md and follow it to scaffold ./<folder>.
Owner: <name>. Project: <name>. What it is: <…>.
I'm leaning toward <stack>. Treat that as a candidate, not a given: research it against the alternatives for my
requirements, tell me if something fits better, and let me choose.
```

## Adopt an existing repository

```text
Read ~/agentic-dev-kit/BOOTSTRAP.md and follow it in ADOPT mode for this repository.
Owner: <name>. Work on a branch and end with a PR. Record the existing stack as inherited ADRs with evidence,
and research only the gaps (missing test layers, CI, lint, guard rules).
```

## Resume after the restart in step 2

```text
Continue ~/agentic-dev-kit/BOOTSTRAP.md from step 3 for this project. Run the guard canary first.
```

## First epic after bootstrap

```text
Epic intake for <ID or title>: follow docs/process/Epic-Intake.md. No code. End by telling me which ticket to start
and which lane.
```

## Add or retire a specialist lane later

```text
Propose a <name> specialist lane for this project per docs/process/Lanes.md: position, gate, triggers, checklist.
Use the agentic-dev-kit catalog at ~/agentic-dev-kit/stack-research/lanes/ if one fits. Don't add it until I approve.
```

## A single ticket

```text
/role-product <ticket or description>        # Standard / Complex feature (Claude Code)
/role-architect <ticket>                     # Quick ticket
/role-triage <bug report or link>            # any bug
```

In Cursor, use `@role-product` and so on.

## Upgrade the kit in a project (the owner runs this, not the agent)

```bash
git -C ~/agentic-dev-kit pull
python3 ~/agentic-dev-kit/scripts/install.py --target . --upgrade
python3 .agent/hooks/test_guard.py && git diff --stat
```
