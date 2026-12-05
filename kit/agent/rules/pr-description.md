---
name: pr-description
description: How to write a pull request description — plain English, Overview / Changes / Testing / Notes, rewritten at HEAD. Use whenever creating or updating a PR body.
always_apply: true
---

# PR description standard

Full guidance and a worked example: `docs/process/PR-Descriptions.md`. Template: `.github/pull_request_template.md`.

## The reader

A teammate who has not seen this branch. After the description they should be able to **predict what the diff
looks like** and know **what to check**. Write for them, not for the person who wrote the code.

## Shape

```markdown
<ticket link>

## Overview     — 1–3 plain sentences: what this changes and why it exists
## Changes      — bullets by file or area; concrete, one line each
## Testing      — only what was actually run
## Notes        — risk, deploy order, dependencies, open items (omit if none)
```

Delete any empty section. `## How to review` (a reading order) earns its place only on diffs above ~500 lines.

**Sliced ticket:** link the sub-issue and the parent on the first line, say "Part N of M" in the Overview, and under
`## Notes` link the PR before and after and name, in words, the contract this part relies on or provides.

## MUST

- **Rewrite the whole body at HEAD.** One narrative of the branch as it stands. Never append a section per review
  round or commit.
- **Plain English.** Short sentences, active voice, expand jargon on first use.
- **Budget ~400 words.** Past ~5,000 characters you're writing a design doc: put it in the spec and link it.
- **Report only testing you ran.** Unverified post-merge checks go under `## Notes` as unchecked boxes, labeled.

## MUST NOT

- Commit SHAs as headings, pasted commit messages, or a changelog of review rounds.
- Defect tables re-litigating review, mutation matrices, forensics, or "why the old approach was wrong" essays —
  those belong in the spec or the review thread.
- Internal lane shorthand (`S2`, `F3`, `RR1`, `BRT`) — name the thing in words.
- Intermediate states the branch passed through. Only HEAD ships.
