---
type: process
version: 1.0
---

# Stack Research: choosing technology

> **Purpose:** the method for picking languages, frameworks, databases, hosting and tools — at bootstrap,
> and whenever a new component needs a choice. The output is an ADR in `docs/project/Stack-Decision.md` that
> {{OWNER}} approved. Part of [Workflow](Workflow.md).

## Why a method

An agent's "default stack" is whatever was popular in its training data. That can be a year or more stale,
and it isn't tuned to *this* project's users, scale, team or budget. Recommendations also age: a library
that was the obvious choice last year may be unmaintained today. So:

- **Requirements come first**, technology second.
- **Every recommendation is researched now**, with dated sources — never asserted from memory.
- **Versions are verified** against the real package registry before anything is pinned.
- **{{OWNER}} decides**, one decision at a time, with a recommendation and its trade-offs on screen.

## Step 1 — Requirements

Before naming any technology, write down (in Stack-Decision.md § Requirements):

| Area | Questions |
|---|---|
| **Users** | Who uses it? How many — now and in a year? Where (devices, regions, accessibility needs)? |
| **Shape** | Web app, API/service, CLI, library, mobile, desktop, data pipeline, infrastructure, AI/LLM feature — or a mix |
| **Scale and latency** | Requests/sec, data volume, latency budget, batch vs real-time |
| **Data** | What's stored, how relational, retention, personal data, backups |
| **Compliance and security** | Regulations, auth needs, audit, data residency |
| **Team** | Languages and tools the people maintaining it already know; who's on call |
| **Hosting and budget** | Existing cloud/accounts, budget ceiling, ops appetite (managed vs self-run) |
| **Lifespan** | Prototype, internal tool, product for years? |
| **Integrations** | Systems it must talk to; SDKs that exist only for some languages |
| **Constraints** | Anything mandated by the organization (approved vendors, languages, licenses) |

Unknowns are tagged like any open question. A BLOCKING unknown (e.g. "must it run offline?") stops the
decision it affects, not the whole research.

Read the matching playbook(s) in the kit's `stack-research/project-types/` for the decision areas and
setup differences that kind of project needs.

## Step 2 — Decision areas

List the areas that need a decision for this project. Typical:

- Language and runtime · framework · package manager and build tool
- Data store(s) · ORM/query layer and migrations
- Auth · hosting/deploy target · infrastructure-as-code
- Testing per layer (unit, integration, end-to-end) · lint/format/type checks
- CI · observability (logs, metrics, errors) · secrets management
- Anything project-specific (queue, search, payments, LLM provider, mobile distribution…)

Order them by dependency: language before framework, framework before test runner. Don't decide what the
project doesn't need yet — "not needed until X" is a valid entry.

## Step 3 — Candidates and research

For each area, pick **2–4 credible candidates** (include the obvious default and at least one alternative).
Research each **now**, from official docs, release pages, the package registry, and reputable recent
write-ups:

| Criterion | What to find |
|---|---|
| **Current stable version + release date** | From the official release page or registry |
| **Maintenance** | Release cadence, last commit/release, open-issue health, backing org |
| **License** | Compatible with the project's use? |
| **Ecosystem** | Size, quality of libraries and docs, hiring/familiarity |
| **Security record** | Recent CVEs and how fast they were fixed |
| **Fit** | Against each requirement from Step 1 — explicitly |
| **Operational cost** | Hosting cost, ops burden, managed options |
| **Migration path** | How hard is it to leave later? Lock-in? |
| **Known pitfalls** | Common failure modes, breaking-change history, what people regret |

Record an **evidence table** per area:

| Candidate | Version (date) | Finding | Source | Accessed |
|---|---|---|---|---|
| | | | URL | YYYY-MM-DD |

Rules:
- **Cite sources with access dates.** A claim without a source is an opinion; say so.
- **Prefer boring, well-supported technology** unless a requirement demands something newer. Novelty is a
  cost the project pays every day.
- **Prefer what the team already knows** when candidates are close. Maintenance outlives the build.
- **Verify versions exist** with the package manager before pinning:
  `npm view <pkg> version` · `pip index versions <pkg>` · `cargo search <crate>` ·
  `go list -m -versions <module>` · `gem list -r <gem>` · `dotnet package search <pkg>` ·
  `brew info <formula>` · the official download page for runtimes.
- Use sub-agents for wide research sweeps; keep the decision in the main chat.

## Step 4 — Recommend, then let {{OWNER}} choose

Per decision area, in dependency order, **one at a time**:

1. Plain context: what this decision affects.
2. An options table: candidate · fit to requirements · main trade-off · evidence link.
3. A recommendation with the reason tied to the requirements, and what the rejected options would have
   been better at.
4. A picker (the agent's ask-a-question tool), recommended option first.

Wait for the answer before the next area — later choices depend on earlier ones.

## Step 5 — Record the ADR

Each decision becomes an entry in `docs/project/Stack-Decision.md`:

```
### ADR-<n>: <area> — <choice>
Date: <YYYY-MM-DD> · Status: accepted · Researched: <YYYY-MM-DD>
Context:      <requirements that drove it>
Decision:     <choice + pinned version>
Alternatives: <each rejected option + why>
Consequences: <what this commits us to; what gets harder>
Evidence:     <links with access dates>
Revisit when: <trigger>
```

Then derive `docs/project/Engineering-Standards.md` for the chosen stack: the commands (install, test per
layer, single test, lint, format, type check, build, run), the test-type vocabulary, the project's
must-follow rules and the AI failure modes common in that stack — each researched and cited, kept short
(about 15 rules or fewer; long rule lists get followed worse).

## Step 6 — Scaffold with the official tools

- **Use the framework's official scaffolder or starter** (`create-*`, `init`, `new` commands) rather than
  hand-rolling project structure. Note the exact command in Stack-Decision.md.
- **Pin versions** (lockfiles committed; runtime version files like `.nvmrc`, `.python-version`,
  `.tool-versions`, `rust-toolchain.toml`).
- **Prove each layer works** with one passing test before calling the skeleton done.

## Re-evaluation triggers

Revisit a decision (new ADR that supersedes the old; never edit history) when:

- A requirement it depended on changes (scale, compliance, team).
- The choice loses maintenance, changes license, or has an unpatched serious vulnerability.
- A major version requires a migration anyway.
- The ADR's own "Revisit when" fires.
- About a year has passed since "Researched" for a fast-moving area.

## Adding a component later

The same method at a smaller scale: requirements for the component, 2–3 candidates, researched evidence,
{{OWNER}} picks, ADR recorded, Engineering-Standards updated. The Architect lane runs it when a ticket needs
something the stack doesn't have. Never add a dependency without an ADR line.
