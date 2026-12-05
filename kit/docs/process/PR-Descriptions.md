---
type: process
version: 1.0
---

# PR Description Standard

> Applies to every pull request (merge request on GitLab) in {{PROJECT}}, human- or agent-written. The
> always-on rule `.agent/rules/pr-description.md` is the condensed version.

## Why this exists

The failure this prevents: a PR body that grew one section per review round, each headed by a commit SHA,
until it reached ~40,000 characters — longer than the 24-file diff it described. A reviewer had to read the
whole history of the branch to learn what would actually ship. **The description had become an append-only
changelog instead of a statement of what merges.**

## The reader

Someone who hasn't seen this branch, may not know the epic, and has fifteen minutes. After reading, they
should be able to **predict roughly what the diff looks like** and know **what to check**.

| | Question | Cost if missing |
|---|---|---|
| **What** | What does this change? | Reviewer reads the whole diff to summarize it |
| **Why** | Why is it needed? | Reviewer guesses intent and reviews the wrong thing |
| **Verify** | How do I confirm it works? | A "did you test this?" round trip |

"Why" is the one the diff can never show. It's the most valuable sentence you write.

## Shape

```markdown
<link to the ticket>

## Overview
One to three plain sentences: what this changes, and why it exists.

## Changes
- `path/to/file` — what changed here, in one line
- `path/to/other` — likewise

## Testing
- `<test command>` — passed
- `<lint/build command>` — clean

## Notes
Risk, deploy order, dependencies, open items. Omit if there's nothing.
```

Delete any section that would be empty. Add `## How to review` (a suggested reading order) only when the diff
is large enough that a reviewer wouldn't know where to start — roughly 500+ lines.

The repo's `.github/pull_request_template.md` carries this shape for humans.

## MUST

- **Rewrite the whole body at HEAD.** The body describes the branch as it stands, as if written fresh today.
  When review lands and you push fixes, edit the existing text. Never append `## Review follow-up (7c3d531)`.
- **Plain English.** Short sentences, active voice, expand jargon on first use. If a sentence needs reading
  twice, split it.
- **Budget ~400 words / 2,500 characters.** Past ~5,000 you're writing a design doc — put it in the spec and
  link to it from Notes. Length is not thoroughness.
- **Report only testing you ran.** Green checkmarks on things you didn't run are worse than none. Post-merge
  and QA-owned checks go under Notes as unchecked boxes, labeled as such.

## MUST NOT

- No commit SHAs as headings. History lives in `git log` and the review thread.
- No pasted commit messages. Fifteen commits become one paragraph and a bullet list.
- No forensics: defect tables from review rounds, mutation matrices, query-plan analysis, "why the old
  approach was wrong" essays. Those belong in the spec (`Developer.md`, `Review.md`), the review thread, or
  `Learnings.md`. A one-line pointer is enough.
- No internal lane shorthand (`S2`, `BRT`, `F3`, round numbers). Name the thing in words.
- Don't describe intermediate states the branch passed through. Only HEAD ships.

## Sliced tickets

One PR per slice sub-issue:

- Link the sub-issue **and** the parent on the first line.
- Say "Part N of M" in the Overview.
- Under Notes, link the PRs before and after this one, and name in words the contract this part relies on or
  provides ("adds the `orders.status` column that part 3 reads").
- Use sub-issue keys and "part N", never spec ids like `S2`.

## Worked example

```markdown
[#142](https://github.com/acme/shop/issues/142)

## Overview
Customers could check out with an expired discount code because expiry was only checked when the code was
first applied to the cart. This re-checks expiry at payment time and shows a clear error if the code lapsed.

## Changes
- `src/checkout/discounts.ts` — `validateDiscount` now takes the current time and rejects expired codes
- `src/checkout/submit.ts` — calls `validateDiscount` again just before charging
- `src/checkout/errors.ts` — new `DiscountExpired` error with a user-facing message
- `tests/checkout/discounts.test.ts` — expiry cases, including a code expiring between cart and payment

## Testing
- `npm test` — passed (the new expiry-at-payment test failed before the fix)
- `npm run lint` · `npm run typecheck` — clean

## Notes
- No schema change; safe to deploy any time
- [ ] Post-deploy (QA): apply a code that expires in 2 minutes, wait, pay → expect the expired-code message
```
