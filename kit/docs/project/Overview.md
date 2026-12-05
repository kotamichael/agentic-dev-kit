---
type: overview
project: {{PROJECT}}
updated: <date>
---

# {{PROJECT}} — Overview

> The one page a new person (or a fresh agent chat) reads first. Keep it current; Scribe updates it when a
> component is added or removed.

## What it is

_One paragraph: what {{PROJECT}} does, for whom, and why it exists._

## Users

| Who | What they do with it | What they care about most |
|---|---|---|
| | | |

## Project type

_From the bootstrap classification (e.g. web-app + api-service). Playbooks used: …_

## Components

```mermaid
flowchart LR
  U[user] --> A[component] --> B[(store)]
```

| Component | Path | What it does | Explainer |
|---|---|---|---|
| | | | `docs/project/Explainers/…` |

## Environments

| Environment | Purpose | URL / location | Deployed how | Agent access tier |
|---|---|---|---|---|
| local | development | | | Agent runs |
| dev / preview | | | | Agent runs (no secrets, no personal data) |
| production | | | | Metadata only; everything else Hand to {{OWNER}} |

## Key decisions

- Stack: `docs/project/Stack-Decision.md`
- Standards: `docs/project/Engineering-Standards.md`
- Rules: `docs/project/Constitution.md`
- Project-wide decisions: `docs/project/Decisions.md`

## Glossary

Domain and technical terms: `docs/project/Glossary/index.md`

## Where work lives

Tracker: {{TRACKER}} · Specs: `{{SPECS_HOME}}/` · Process: `docs/process/Workflow.md`
