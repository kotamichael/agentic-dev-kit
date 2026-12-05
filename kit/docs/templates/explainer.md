---
type: explainer
description: "<what this component does, one line>. Use when <situations that need it>."
component: <repo, package or service>
as_of: <commit sha> · <date>
updated: <date>
---

<!--
A component explainer describes how a component works TODAY. A ticket's Walkthrough.md explains a change;
this explains the current state. Scribe updates it at HEAD after each merge that changes the component, so it
never describes intermediate states. Lanes read it before teaching about this component. Add it to Explainers/index.md.
-->

# <component>

> **As of** `<sha>` · <date>. Built from: _tickets / walkthroughs_.

## In one paragraph

_What it does, for whom, and the one idea that makes it work._

## Map

```mermaid
flowchart LR
  A[caller] --> B[component] --> C[(store)]
```

## How it works

<!-- 3–6 short sections: the point, a diagram if it earns one, the key code with path:line @ as_of. -->

### <part>

## Invariants

| Invariant | Proven by (test) |
|---|---|
| | |

## Failure modes and what you'd see

| What goes wrong | What the code does | Log line / metric / error |
|---|---|---|
| | | |

## Concepts used

-

## History

| Date | Ticket | What changed |
|---|---|---|
| | | |
