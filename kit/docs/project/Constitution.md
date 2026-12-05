---
type: constitution
project: {{PROJECT}}
version: 1
created: <date>
---

# {{PROJECT}} Constitution

Non-negotiable constraints for work on {{PROJECT}}, by humans and agents alike. Every lane reads this before
working; a violated MUST blocks merge.

- **Universal rules** (MUST 1–7, MUST NOT 1–5) come from the agentic-dev-kit and apply to every project. Change
  them only deliberately, with an amendment log row.
- **Project rules** (P-MUST, P-SHOULD, P-MUST NOT) are added at bootstrap from the stack, the domain and the
  project-type playbooks, and grow as the team learns. Append; link the rationale to a Decisions entry.

Only {{OWNER}} amends this file. Agents propose amendments in a lane spec's Teaching notes; Scribe queues them.

---

## MUST (non-negotiable)

1. **Minimal diff.** One ticket per branch. No drive-by refactors, renames or unrelated changes; adjacent problems become follow-up tickets.
2. **Mirror existing patterns.** New code copies an established pattern in this codebase before inventing one. In a greenfield repo, `docs/project/Stack-Decision.md` and `docs/project/Engineering-Standards.md` are the pattern.
3. **BLOCKING questions gate merge.** An unresolved **BLOCKING** open question means no merge approval. Scaffolding with a question tagged **DEFERRED (POC OK)** is fine.
4. **No bug fix without a reproduction test.** A defect fix merges only with a test that **fails on the unfixed code and passes on the fixed code**, both directions evidenced in `QA.md`. Where no automated test can express the defect, a **documented post-deploy reproduction** (the exact query, probe or command) substitutes, re-run after deploy, with the reason recorded in `Triage.md`. Substituting is written down; skipping is not available.
5. **Sensitive live reads are run by {{OWNER}}, never by an agent.** Production reads beyond the metadata listed below, anything returning customer or personal data, credentials, secrets or environment values: the agent writes a **run request** (claim, where, exact command, why it's safe, expected shape, what to paste back) in `Specs/<ticket>/Run-Requests.md`, and {{OWNER}} runs it outside the agent session and pastes back answers only. If an agent runs such a read itself, the result is not evidence. **When in doubt, it's a run request.** A BLOCKING finding resting only on an agent-run read gets a {{OWNER}} re-run before it gates sign-off or is posted anywhere. Process: `docs/process/Live-Reads.md`.
6. **Checkable facts get checked.** Schemas, library versions and APIs, units and formats (timestamps, currencies, encodings), deployed state: verify against the source and cite the evidence. An assumption that can't be verified is a **BLOCKING** open question, not a guess.
7. **Checks pass before handoff.** The project's checks (`.agent/kit.json` → `checks`) pass at the HEAD being pushed, and the handoff report (`python3 .agent/hooks/handoff_check.py run`) is pasted into `Developer.md`. No report, not done.

## MUST NOT

1. **Merge with failing tests, or without QA coverage of every acceptance criterion.**
2. **Go green by cheating.** No weakening, skipping or deleting a test to pass; no loosening lint, type-check or CI config; no suppression comment without a recorded waiver (`docs/project/Engineering-Standards.md` § Waivers) and the same reason in `Developer.md`.
3. **Write to production or shared external systems from an agent lane.** Deploys, production data changes, infrastructure apply, publishing packages or releases, merging pull requests, and outbound messages posted as a human (chat, email, issue or PR comments) are human actions. Agents **draft**; humans send and ship.
4. **Read, print or commit secrets.** Credential files and secret stores are off limits to agents. When a test needs credentials, {{OWNER}} writes them to a file outside the repo and gives the agent the path; the agent sources it into the command and never displays, greps or copies it. `.env`-style files are never committed; an `.env.example` with placeholder values is.
5. **Put narrative or decision history in code comments.** Comments explain non-obvious behavior and invariants. Who decided what, when, and why lives in the specs and `Decisions.md`.

---

## Project rules (filled at bootstrap)

<!-- Seeded from docs/project/Stack-Decision.md, the project-type playbooks' "constitution P-rule candidates",
and the domain (privacy, payments, safety, regulated data). Each rule: one line, then a short why. -->

### P-MUST

1. _…_

### P-SHOULD

1. _…_

### P-MUST NOT

1. _…_

---

## Live-read tiers for this project

Constitution MUST 5 and MUST NOT 3, per tool. **When in doubt, Hand to {{OWNER}}.** Bootstrap fills one row per
tool the project actually uses; add rows when a tool is adopted.

| Tool | Agent runs | Hand to {{OWNER}} (run request) | Never (from an agent lane) |
|---|---|---|---|
| Code, git history, local builds and tests | All | — | Force-push, pushing to protected branches, rewriting shared history |
| Git host and CI (PRs, issues, pipelines, job logs) | All reads | — | Merging PRs, posting comments as {{OWNER}}, changing settings or secrets |
| Local / dev environment | Reads that return no secrets and no personal data; aggregate counts | Env dumps, secret values | — |
| Production (servers, databases, logs, traces, cloud consoles) | Status and metadata only, when listed here explicitly | Every other read | Every write |
| Secrets and credentials (files, vaults, CLI `secrets` commands) | — | Existence or match/mismatch per key name, never values | Reading or printing values |
| Customer / personal data, in any environment | — | Aggregates and IDs only | Raw values into chat, specs or commits |
| Package registries, app stores, release tools | Reads (versions, metadata) | — | Publish, upload, release |

---

## Enforcement

This text is the rule; tooling is the backstop.

- **Deny rules** in `.claude/settings.json` remove the tools and paths agents must never touch (credential files,
  publish and deploy commands, edits to the guard itself).
- **One fail-closed hook**, `.agent/hooks/guard.py`, configured by `.agent/hooks/guard.json`, runs before shell
  commands, file reads and MCP tool calls in Claude Code (`.claude/settings.json`) and Cursor (`.cursor/hooks.json`).
  It blocks Never-tier writes outright and turns Hand-to-{{OWNER}} reads into a run-request message. **The Cursor
  IDE relies on the hook alone.**
- The hook reads the command string only. A script file, a command assembled from variables, or a tool it doesn't
  know still falls under these rules alone. Changing `guard.json` is a deliberate edit by {{OWNER}}, followed by
  `python3 .agent/hooks/test_guard.py`.

---

## Amendment log

| Date | Change |
|------|--------|
| <date> | v1 — from agentic-dev-kit: universal MUST 1–7, MUST NOT 1–5; project rules added at bootstrap |
