---
name: run-request
description: Run request — hand a production, secret or customer-data read to {{OWNER}}. Template, how to write one that's easy to run and answer, waiting, and recording the evidence. Use whenever a read falls in the Hand-to-{{OWNER}} tier (workflow rule § Live reads).
---

# Run request

A task skill, not a lane: load it inside whatever lane needs the read. Which reads are {{OWNER}}'s: the workflow rule
§ Live reads (always on). Tiers per tool and evidence rules: `docs/process/Live-Reads.md`.

## Template

Append one block per request to `Specs/<ticket>/Run-Requests.md`, copied from `docs/templates/run-requests.md`:

```
### <ticket>-RR<n> · <lane> · status: open
Claim:      <the one thing the answer confirms or refutes>
Where:      <tool · environment · account/context/connection · VPN?>
Run:        <exact command or query, copy-paste ready>
Safe:       <read-only verb · aggregates / IDs / status only · no secrets printed · bounded (LIMIT, --since)>
Expect:     <output shape, e.g. "one row, integer n">
Paste back: <the deciding value first, then the rest — answers only, never raw output>
Blocks:     <the sign-off or row that waits on this, or "nothing — informational">
```

## Write it so it's easy to run and answer

- **Deciding value first.** The value the claim hinges on goes first in `Paste back`, on its own line, with its possible
  answers spelled out (`feature_enabled: true / false / absent`). When the answer arrives, read that line before the
  rest. A general "looks good" doesn't cover it.
- **Absolute time ranges.** Give a start and an end, never "last hour" or "since the deploy": the request may be
  answered days later. Name any moment that must fall inside the range (the deploy, a clock change).
- **Time ranges for a UI** go on one line {{OWNER}} can paste into the tool's time box, in {{OWNER}}'s local time zone,
  with UTC beside it as a note. Evidence lines stay in UTC.
- **Name the target.** Pass the environment, server or context explicitly in the command. A CLI's default target may be
  production; check it in the code or `--help`, not only the README.
- **Let the command do the work.** Have it compute the count, order or verdict and print one line. Try that reduction on
  made-up input first. Don't hide the tool's stderr: a silent failure looks like an empty answer.
- **Few steps.** For a UI, use the fewest searches that settle the claim and give a fill-in line:
  `before: total=__ error=__ · after: total=__ error=__`.
- **Prove the measurement.** If the claim is that something is missing or wrong, ask for the same check on a known-good
  case. If that control fails too, suspect the account, database or filter before the system.

## Hand it over

1. Number it: the next free `RR<n>` in the ticket's file. Set `status: open` and leave `Answer` and `Evidence` as the
   template has them.
2. Tell {{OWNER}} in one line: `RR <ticket>-RR3 open · <claim>`. Batch what the next step needs into one message. Keep
   going on anything that doesn't depend on it.
3. While a request is open, check the file at the start of every turn. If it's holding up a sign-off, remind {{OWNER}}
   once, in one line, then stop asking.
4. When it's answered, copy the `Evidence` line into the lane spec:
   `Run by {{OWNER}} · <UTC> · <where> · <command> · → <answer>`.
5. If it's `declined`, or the command that ran isn't the one in `Run`, the claim stays **unverified**. Say so.

**The file is the default, not a gate.** If {{OWNER}} answers in chat, record
`Run by {{OWNER}} (chat) · <UTC of the message> · <where> · <command> · → <answer>` in the lane spec and carry on. Leave
the block open and say so in one line, so {{OWNER}} can close it later.

## Must not

- Run the read yourself. If you did, the result is not evidence: discard it and write the request.
- Change `status`, `Answer` or `Evidence` in the file. They are {{OWNER}}'s.
- Put raw output, customer values or secrets in the file. It's committed.
