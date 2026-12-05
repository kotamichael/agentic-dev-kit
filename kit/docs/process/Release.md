---
type: process
version: 1.0
---

# Release

> **Purpose:** how verified work reaches production, how it's checked once there, and how production data
> changes happen. Branch names come from `.agent/kit.json` → `branches` (`integration`, `production`,
> `protected`). Part of [Workflow](Workflow.md).

Agents **prepare** releases: they run the audits, draft the PR and the change notice, and verify afterwards.
**Humans merge to production, deploy, and run data changes** (Constitution MUST NOT 3).

---

## Two flows — pick one at bootstrap

| Flow | When | `kit.json` |
|---|---|---|
| **Trunk-based** (default for new projects) | One long-lived branch; every merge is releasable; deploys from `main` (or from tags) | `integration` = `production` = `main` |
| **Promotion** | An integration branch (`dev`, `develop`, `staging`) deploys to a test environment; production deploys from a separate branch | `integration` = `dev`, `production` = `main` |

### Trunk-based

```
feature branch ─PR─► main ─► (deploy to staging/preview) ─► QA ─► release (tag or deploy) ─► post-deploy QA
```

- Every PR must leave `main` releasable. Unfinished features hide behind a flag or stay on their branch.
- Releases are tags or deploy jobs a human triggers (or CI triggers on a human's merge).
- The **rider audit** below still applies to what's changed since the last release:
  `git log --oneline <last-release-tag>..origin/main`.

### Promotion

```
feature ─PR─► <integration> ─► test deploy ─► QA ─► rider audit ─► <integration> → <production> PR ─► deploy ─► post-deploy QA
```

- Promote with a **normal PR from the integration branch to the production branch**. Keep the integration
  branch on merge (never delete it).
- A **cherry-picked release branch** (`release/<ticket>`) is the exception: only when something on the
  integration branch must not ship, and only with the **release owner's** OK. Cherry-picks drift and cause
  conflicts later; record the decision in `Decisions.md`.

---

## The rider audit (before any production merge)

Whatever ships with your ticket ships under your name. Fetch the production branch explicitly, then:

```bash
git fetch origin <production> <integration>
git diff --stat origin/<production> origin/<integration>
git log --oneline --cherry-pick --right-only origin/<production>...origin/<integration>
```

- **Every other ticket riding along** must be QA'd and OK'd by its owner. List the riders in QA.md § Release
  (and in any change notice).
- **Production-only commits or conflicts** (hotfixes that never reached the integration branch): sync
  `<production>` into `<integration>` by PR first, then promote.
- Shallow clones and single-branch fetches give false history. Check `git rev-parse --is-shallow-repository`
  and fetch the branches you compare.

Developer records the audit; QA re-checks it just before merge.

## Expedited releases (Sev1/Sev2)

Still a PR through CI — never a direct push to a protected branch. Promote normally if the integration branch
is releasable; otherwise a Sev1/2 is reason enough to ask the release owner for a cherry-picked release
branch. The reproduction test, QA verify, rider audit and post-deploy checks are never waived
([Bug-Intake](Bug-Intake.md)).

---

## Post-deploy verification

When AC depends on runtime behavior (what a live endpoint returns, what a job writes, what a user sees):

1. **Confirm the deploy.** The deploy job succeeded; the running version/image/commit matches what you merged;
   dependent services deployed in the right order.
2. **Trigger.** Natural traffic, a test request, a scheduled job, or a documented manual step (written in
   Developer.md).
3. **Observe.** Query your log/observability tool or the database for the expected values. Record the exact
   query, time window, and result in QA.md.
4. **Fixtures differ by environment.** Find sample IDs in the target environment; check filters that might
   skip them.

**Production reads in steps 1–4 are run requests** unless the project lists them as agent-run metadata
([Live-Reads](Live-Reads.md)). Write one per QA row, batched so {{OWNER}} runs them in one sitting.

**Save the baseline before deploy.** When a row says "X unchanged after deploy", record X itself before the
deploy (the query and its result), not just its name.

On Standard/Complex tickets with runtime AC, post-deploy rows are **blocking**. On Quick tickets they're
optional unless an AC requires live verification.

### Delayed checks

- **Delayed checks don't hold the card.** Once the release is live and the immediate checks pass, move the
  card to `done` even if a check must wait (e.g. "after tomorrow's nightly job"). QA.md's Handoff lists each
  delayed check with the earliest date it can run; a failure reopens the ticket.
- **A delayed check waits on time, not on work.** A backfill, baseline load, or any step an AC needs that
  hasn't run yet **holds** the card until it's done.

---

## Change freezes (optional project rule)

Some organizations freeze production changes (holidays, launches, audits). If yours does, add it at
bootstrap as a dated project rule, for example:

> **P-MUST 1 — Change freeze 2026-11-20 → 2027-01-04.** Every production change (merge, config change,
> migration, backfill) needs an approved change notice before it ships, Sev1/2 included. Agents draft the
> notice; {{OWNER}} submits it; someone else approves it. Sunsets 2027-01-05.

A pending or declined notice is BLOCKING on the release. Record the notice link and approval in QA.md §
Release. Remove the rule when it sunsets.

---

## Production data changes

A backfill, correction or cleanup of production data is a **human-run** change with the same rigor as code.

| Rule | Detail |
|---|---|
| **Code in a PR by default** | A migration, one-off job or script, reviewed like any change, with a dry-run mode that reports what it would touch |
| **Hand-run SQL only when small** | A bounded number of rows (the project sets the limit, e.g. ≤ 1,000), by {{OWNER}}, in a transaction |
| **Undo designed in** | Know how to reverse it before you start: a backup table created by migration, a reversible update, or a recorded before-image |
| **Before/after evidence** | The "how many bad rows" query from Triage, run before (→ N) and after (→ 0), recorded as run-request evidence |
| **Change notice** | If a freeze or change-control rule applies |

Agents write the script, the dry-run, the verification queries and the run requests. They never execute the
change. Record in QA.md: dry-run count · run link or transcript summary · verify count.
