---
type: spec
lane: developer
ticket: <ticket>
status: draft
created: <date>
---

# Developer Spec — <ticket>

> **Purpose:** Implementation plan and current state at HEAD. Requires Architect sign-off (or explicit deferrals).
>
> **Slice:** _part N of M of <ticket> — [Slices](../Slices.md)_ (delete if not sliced)

## Handoff

<!-- One screen, kept at HEAD. Superseded rounds → History.md · bulky output → Evidence/ -->

- **Done:**
- **Next:**
- **BLOCKING:**
- **Read:**

## Open questions

- [ ] **BLOCKING** —
- [ ] **NON-BLOCKING** —
- [ ] **DEFERRED (POC OK)** —

## Resolved

## Prerequisites

- [ ] Architect approved: [Architect](Architect.md)
- [ ] QA matrix drafted (Standard/Complex): [QA](QA.md)
- [ ] Branch: `<ticket>-<slug>`
- [ ] Bugs only: reproduction test run against unfixed code — output below

## Plan → AC → QA rows

| Step | Files / functions | AC # | QA rows |
|------|-------------------|------|---------|
| 1 | | | |

## Implementation checklist

- [ ]
- [ ]

## Bug reproduction test — before the fix (bugs only)

```
<failing output against the unfixed code, with the command>
```

## Standards and handoff check

- Engineering-Standards v<version> · read before code · self-check: <rules that apply → met, or waived with reason>
- **Waivers added** (docs/project/Engineering-Standards.md § Waivers): none | <rule · file · reason>
- **Handoff report** at the HEAD being pushed (`python3 .agent/hooks/handoff_check.py run`; header + RESULT + any findings; full report → Evidence/ if long):

```
Handoff check · <UTC> · <repo> @ <sha> (<branch>)
RESULT: PASS
```

## Commands

```bash
# run, test, migrate — what the next person needs
```

## PR

- **Branch:**
- **PR URL:**
- **Description:** rewritten at HEAD per `docs/process/PR-Descriptions.md`
- **Teammate approval:** pending / approved by <name> at <sha> (a push resets it)

## Tracker fields

| Field | Value | Set? |
|-------|-------|------|
| Status | In Progress (moved when Developer first picked it up) | |
| Release / deploy notes | _what changed, deploy impact, post-merge steps, PR link_ | |
| Linked PR | | |

## Teaching notes

Coaching: light · covered _…_ · check _solid / shaky / skipped_ · hands-on _run / break / write / delve · done / skipped_ · revisit _…_ — see `docs/process/Coaching.md`

<!-- Standards proposal: <#N | new> · <change> · evidence <link>  (Scribe queues it; {{OWNER}} amends) -->

-

## Sign-off

| Phase | Status | Date | Notes |
|-------|--------|------|-------|
| Architect | — | | |
| Developer | ⏳ Draft | | |
| Peer Review | — | | |
| Human LGTM | — | | |
| QA | — | | |

**Developer done when:** handoff check passes at HEAD, walkthrough done (or waived), PR open with description at HEAD, BLOCKING questions resolved.

## Links

- [Architect](Architect.md) · [QA](QA.md) · [Walkthrough](Walkthrough.md) · [Sessions](../../Sessions/)
