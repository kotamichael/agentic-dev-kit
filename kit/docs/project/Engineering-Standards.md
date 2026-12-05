---
type: standards
project: {{PROJECT}}
version: 1
researched: <date>
---

# {{PROJECT}} — Engineering Standards v1

> Stack-specific rules for writing code here. Researched <date> for the stack in `docs/project/Stack-Decision.md`
> (official style guides, framework docs, and known pitfalls — sources in § Reference).
> **Developer** reads § Must-follow and § AI failure modes before writing code and self-checks the diff against
> them before the walkthrough. **Peer Review** walks new and changed lines against both. Untouched legacy code is a
> follow-up, not a fix (Constitution MUST 1).

## Commands

<!-- Mirror .agent/kit.json → checks. The handoff check runs these. -->

| Purpose | Command | Runs in CI? |
|---|---|---|
| Install | | |
| Format | | |
| Lint / static analysis | | |
| Type-check | | |
| Unit tests | | |
| Integration tests | | |
| End-to-end tests | | |
| Build | | |
| Run locally | | |

## Test layers

The **Type** vocabulary for QA matrices. Label a test by how it actually runs.

| Type | Means here | Where files live / naming | How it runs | In CI? |
|---|---|---|---|---|
| unit | No network, no real backing services; collaborators faked | | | |
| integration | Real backing service (database, queue, local emulator) | | | |
| e2e | The running app driven from the outside (browser, CLI, HTTP) | | | |
| contract | Interface between components or with an external API | | | |
| CI | Verified by the pipeline itself (build, lint, type-check) | | | yes |
| post-deploy | Checked against a deployed environment | — | run request on prod | no |
| manual | A human follows written steps | — | | no |

## Must-follow

<!-- Numbered so reviews and proposals can cite them ("#4"). Each: rule · why · short example. Keep to rules that
prevent real defects or real confusion; style the formatter enforces doesn't belong here. -->

1. **<rule>** — _why it matters here._
   ```text
   good / bad example
   ```
2.

## AI failure modes

<!-- What coding agents characteristically get wrong in this stack, and the concrete check. Researched at bootstrap,
grown from review findings. -->

| # | Failure mode | Check |
|---|---|---|
| A1 | _e.g. uses an API from an older major version_ | _check against the pinned version's docs_ |
| A2 | _e.g. invents a config option or package that doesn't exist_ | _verify in the registry / docs before use_ |
| A3 | _e.g. swallows errors to make a test pass_ | |

## Waivers

A finding that is intentional gets a row here **and** the same reason in that ticket's `Developer.md`. A
suppression comment or config exclusion without a row is a BLOCKING review finding (Constitution MUST NOT 2).

| Date | Rule / linter | File / scope | Reason | Ticket | Approved by |
|---|---|---|---|---|---|
| | | | | | |

## Reference (read on demand)

<!-- Longer guidance, links to official style guides and docs (with versions), project conventions too detailed for Must-follow. -->

-

## Evolving the standard

Lanes propose; Scribe queues; only {{OWNER}} amends. A proposal comes from evidence: a review finding the
standard didn't cover, a rule that misfired, a root cause a rule should have caught, a surviving mutant that
points at a test pattern. Lanes write `Standards proposal: <#N | new> · <change> · evidence <link>`
in Teaching notes; Scribe copies it here. Accepted changes bump the version.

### Proposed amendments

| Date | Gate · ticket | Proposal | Evidence | Decision |
|---|---|---|---|---|
| | | | | |

### Changelog

| Version | Date | Change |
|---|---|---|
| 1 | <date> | Initial standards from bootstrap research |
