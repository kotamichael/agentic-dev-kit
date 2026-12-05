---
type: walkthrough
ticket: <ticket>
lane: developer
date: <date>
dial: full
head: <sha>
---

# Walkthrough — <ticket>

> How the code in this PR works and how it fits together. Written by the Developer during the walkthrough before push.
> See `docs/process/Coaching.md`. Diagrams are Mermaid (GitHub, GitLab and most editors render them).
>
> **Code links:** above each excerpt put two links — an editor link that opens the file now
> (`vscode://file/<absolute path>:<line>` or `cursor://file/<absolute path>:<line>`) and a git-host permalink
> pinned to the commit (`<repo web URL>/blob/<sha>/<path>#L<start>-L<end>`, resolves once that commit is pushed).
> Use `git rev-parse HEAD` at the time of writing. Re-read the file before citing line numbers.

## 0. Map

```mermaid
flowchart LR
  A[entry point] --> B[component] --> C[(store)]
```

| # | Chunk | One line |
|---|---|---|
| 1 | | |
| 2 | | |

Solid going in: _…_ · Fuzzy going in: _…_

**Reused:** _concept cards and explainers this walkthrough started from (or "none existed")._

---

## 1. <chunk title>

**Predict first:** _the question asked before revealing._

**The point:** _1–2 sentences. Which AC or defect this closes._

```mermaid
sequenceDiagram
  participant A
  participant B
  A->>B: …
```

**Code** — `path/to/file:NN-MM` · [Open in editor](vscode://file/ABSOLUTE/PATH/to/file:NN) · [Permalink @ <short sha>](REPO_WEB_URL/blob/SHA/path/to/file#LNN-LMM)

```text
the whole function or changed hunk, with surrounding context
```

**Called from** — `path/to/caller:NN` · [Open](vscode://file/ABSOLUTE/PATH/to/caller:NN) · [Permalink](REPO_WEB_URL/blob/SHA/path/to/caller#LNN-LMM)

```text
the call line plus a line or two
```

**Calls into** — _same shape, for each callee that matters._

**Ties to:** _earlier chunks · the QA row and test that prove it._

**Check:** _question_ → _answer given_ · **Confidence:** low / medium / high

---

## Hands-on exercise (at most one)

| Kind | Chunk | What {{OWNER}} did | Prediction | Result |
|---|---|---|---|---|
| run / break / write / delve | | | | |

_After a **break** exercise: `git diff` confirmed clean before push._

## Capstone

**Scenario:** _one realistic situation (a retry, a bad input, an outage) walked end to end._

_What {{OWNER}} covered · gaps filled._

## Solid / worth another look

- **Solid:**
- **Worth another look:** _(Peer Review aims extra scrutiny here)_

## Glossary candidates (for Scribe)

-
