# Playbook — Other project types

For projects the specific playbooks don't cover: games, embedded/firmware, browser extensions, chat bots, static
documentation sites, scientific/research code, hardware integrations, plugins for another product. Use this generic
frame, and borrow from the closest playbook(s).

## First, find the nearest neighbours

| Project | Borrow from |
|---|---|
| Browser extension | web-app (UI, testing) + desktop-app (store review, permissions, signing) |
| Chat bot / integration | api-service (webhooks, idempotency) + ai-llm-app if it uses a model |
| Documentation site | web-app (static generation, hosting) + library-sdk (docs from code) |
| Game | desktop-app / mobile-app (distribution), plus engine choice below |
| Embedded / firmware | cli-tool (cross-compilation, artifacts) + infrastructure (device fleet updates) |
| Research / notebooks | data-pipeline (reproducibility, data handling) |
| Plugin for another product | library-sdk (host API compatibility, versioning) |

## Generic decision areas

Research each that applies; skip what doesn't.

1. **Platform and runtime** — where does it run, and what does that platform constrain (store rules, hardware, host app API)?
2. **Language and core framework or engine** — team skills, platform support, ecosystem, long-term maintenance. Name options only after research.
3. **Data and state** — what is stored, where, for how long; privacy implications.
4. **Interfaces** — who or what talks to it; the contract for each.
5. **Build and distribution** — artifacts, signing, stores or registries, updates.
6. **Testing strategy** — which layers are possible on this platform (simulators, hardware-in-the-loop, golden files, property-based tests).
7. **Observability** — how you learn it's broken in the field.
8. **Security and permissions** — the smallest permission set; secrets handling.
9. **Release and rollback** — how a bad release is undone, and how fast.

For each: ask the owner, research candidates, present options with a recommendation, record a D-section in
`Stack-Decision.md`.

## Test layers

Start from the defaults (unit · integration · e2e · CI · post-deploy · manual) and rename or drop layers to match what
the platform allows. Record the result in `Engineering-Standards.md` § Test layers.

## Walking skeleton

The thinnest path that exercises every layer the project will have: real entry point → one piece of real logic → real
storage or output → built into the real distribution artifact, with one automated test per available layer, all
passing in CI. Generated with the platform's official template where one exists.

## CI essentials

Lint · build · tests per layer · produce the distributable artifact · anything that publishes waits for a human.

## Guard additions (`guard.json`)

Identify every command that **ships** (publish, upload, flash a device fleet, deploy, submit) → Never. Every command
that **reads production or user data** or **prints credentials** → Hand to owner. Every file that **holds a credential
or signing key** → secret path. Add a test case for each in `test_guard.py`.

## Constitution P-rule candidates

Derive from the nearest playbooks, plus: "P-MUST: a release can be rolled back, and the rollback path is written down
before the first release."

## Release model

Write it down in `docs/process/Release.md` § This project before the first release: how an artifact is built, who
approves, how it reaches users, how it's rolled back.
