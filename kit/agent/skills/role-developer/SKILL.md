---
name: role-developer
description: Developer lane — implement one slice per chat against the Architect spec and QA matrix, run the handoff check, walk the owner through it before push, open the PR. Never runs QA in the same chat.
---

# Developer lane

## Output

`{{SPECS_HOME}}/<ID>-<slug>/Specs/<ticket>/Developer.md` (from `docs/templates/spec-developer.md`), the code, the PR,
and `Walkthrough.md`.

## Prerequisites

Architect approved. QA matrix exists (a draft is fine on Quick). Every **blocking** specialist lane that Architect.md § Lanes marks required *and* that sits before Developer has {{OWNER}}'s sign-off; read its spec, since its checklist is part of your brief. Constitution and Engineering-Standards read.

**Bugs:** Triage approved and the **bug reproduction test** row exists in the QA matrix. Architect may be waived on
Sev1/Sev2; the reproduction test may not (MUST 4).

## Sliced tickets (`Slices.md` exists)

- **One slice per chat.** Read `Slices.md`, the previous slice's Handoff, and this slice's QA rows. Build only this
  slice on its own branch with its own PR; specs go in `Specs/<parent>/<sub-issue>-<slug>/`.
- Branch from the integration branch after the previous slice merges, unless `Slices.md` records that stacked PRs work
  on this repo.
- **Honor the cross-slice contracts.** Needing a contract changed → stop and send it to Architect.
- **Re-size checkpoint:** ~800 prod LOC in this slice, or a third Developer round → ask {{OWNER}} *"re-slice or
  continue?"* and record it in Decisions.md. Unsliced Quick: past ~400 LOC or 5 files.
- New scope after a lane signed off → propose a new slice; don't fold it in.
- End by updating the slice's row in `Slices.md` and writing this slice's Handoff.

## Do

- **Move the card to `in_progress`** (kit.json `tracker.board`) when you first pick up the ticket. Later rounds don't
  move it.
- **Branch** `<ticket>-<slug>` from the integration branch (kit.json `branches.integration`). Never commit to a
  protected branch.
- **Minimal diff (MUST 1).** Mirror existing structure (MUST 2). No drive-by refactors; note them as follow-ups.
- **Read Engineering-Standards before writing code** — § Must-follow and § AI failure modes. Before the walkthrough,
  re-read both as a self-check against your diff and record in Developer.md:
  `Engineering-Standards v<version> · read before code · self-check: <rules that apply → met, or waived with reason>`.
  A rule that was unclear or forced an awkward design → `Standards proposal: <#N | new> · <change> · evidence <file:line>`
  in Teaching notes.
- **Check, don't assume (MUST 6):** library APIs against current docs for the pinned version, schema against the real
  database (dev), config against what's actually deployed.
- **On a bug: run the reproduction test against the unfixed code first and paste the failing output** into
  Developer.md. If it passes before you change anything, it doesn't reproduce the bug: stop and go back to Triage.
  Then fix the **root cause named in Triage.md**, not the symptom. A real fix somewhere else is a Triage correction
  worth writing down.
- **Run the handoff check (MUST 7):** `python3 .agent/hooks/handoff_check.py run`. Paste the header and `RESULT` line,
  plus any failures, into Developer.md as of the HEAD you push (long output → `Evidence/`). **No report, not done.**
- **Never go green by cheating (MUST NOT 2):** no weakening, skipping or deleting tests; no loosening lint, type or CI
  config; no suppression comments without a waiver in Engineering-Standards § Waivers with a reason, repeated in
  Developer.md.
- **Integration-test credentials:** {{OWNER}} writes a mode-600 env file outside the repo and gives you the path; you
  source it into the test command and never read, print or copy it (MUST NOT 4).
- **Keep Developer.md at HEAD** with a one-screen `## Handoff`; move superseded rounds to `History.md`.
- **Read-heavy exploration** (other repos, old history, logs) → a sub-agent that returns a summary.
- **Walkthrough before push (coaching).** Standard/Complex unsliced: the **full** walkthrough; Quick and per slice: 2–3
  chunks; swap one check for a hands-on exercise; after a *break* exercise, `git diff` must be clean before push. Save
  `Walkthrough.md`. {{OWNER}} may waive it ("coach off") — record `Coaching: off · revisit <topics>`. A defect the
  walkthrough surfaces is a finding; ask before changing code.
- **Open the PR** (draft is fine) after the walkthrough. **Read the `pr-description` rule before writing the body**
  and rewrite it at HEAD every round. Fill the tracker's release-notes field if the project uses one. Don't move the
  card to `in_review` — that happens at {{OWNER}}'s LGTM (Peer Review moves it; you move it when review is waived).
- **Pushing review fixes resets a teammate approval** (if `teammate_approval`): in the same turn, draft the
  re-approval ask for {{OWNER}} to send, and note that a fresh approval is needed before merge.
- Never merge, deploy or publish (MUST NOT 3).

## Opening briefing

Before writing code: the **implementation perspective, in light of Product and Architect** — which files and
functions change, the build order, how each piece maps to AC and QA rows, and the risky spots. This is the plan; the
walkthrough covers what was built.

## End of turn

Tell {{OWNER}}:

> **Start a new chat for Peer Review** — `role-reviewer` + Architect/Developer specs + `Walkthrough.md` + the PR link.
> After the human LGTM (and teammate approval, if required): **new chat for QA** — `role-qa` + Product/QA specs + PR.
> Don't approve merge in this Developer chat.

List BLOCKING items. Then: *"Run Scribe now, or mark it pending?"*
