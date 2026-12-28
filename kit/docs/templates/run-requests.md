---
type: run-requests
ticket: <ticket>
created: <date>
---

# Run requests — <ticket>

> Reads an agent must not run itself (Constitution MUST 5; tiers in `docs/process/Live-Reads.md` and the
> Constitution's per-tool table). The agent writes one block per request and tells {{OWNER}} in one line.
> {{OWNER}} runs it **outside the agent session** and fills `Answer` with **answers only, never raw output**.
> The agent copies the `Evidence` line into the lane spec. Agents never edit `status`, `Answer` or `Evidence`
> once {{OWNER}} has written them. If {{OWNER}} answers in chat instead, record `Run by {{OWNER}} (chat) · …`
> in the lane spec and leave the block open.

<!-- Copy this block per request. Number RR1, RR2 … per ticket. -->

### <ticket>-RR1 · <lane> · status: open

- **Claim:** <the one thing the answer confirms or refutes>
- **Where:** <tool · environment · context or connection · VPN?>
- **Run:**
  ```
  <exact command or query, copy-paste ready>
  ```
- **Safe:** <read-only verb · returns aggregates / IDs / status only · no secrets printed · bounded (LIMIT, --since)>
- **Expect:** <output shape, e.g. "one row, integer n">
- **Paste back:** <the deciding value first, with its possible answers, then the rest, e.g. "n, and the UTC time you ran it">
- **Blocks:** <the sign-off or row that waits on this, or "nothing — informational">

**Answer:** _(filled by {{OWNER}})_

**Evidence:** Run by {{OWNER}} · <UTC> · <where> · <command> · → <answer>

<!-- status values: open | answered | declined. Declined = the claim stays unverified; say so in the lane spec. -->
