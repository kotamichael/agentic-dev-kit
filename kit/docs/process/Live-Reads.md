---
type: process
version: 1.1
---

# Live reads and run requests

> **Purpose:** who runs which reads against live systems, and how an agent hands a sensitive read to
> {{OWNER}}. This is Constitution **MUST 5** (sensitive reads) and **MUST NOT 3–4** (no agent writes, no
> secrets). Applies to every lane, every tool, every environment.

## Why

Anything an agent reads lands in model context, and often in specs that are committed and synced. A
production query that returns customer records, an env dump that prints a database password, a log line with
an email address — once read, it's out. And agents can't reliably tell a read from a write in every tool:
some "read" commands have side effects, and some tools reach production with no guard at all. So the rule is
about **who** runs a read, not just what it does.

## Three tiers

| Tier | Who runs it | Covers |
|---|---|---|
| **Agent runs** | The agent, in its session | Reads against **non-production** environments that return no secrets and no personal or customer data: code and repo search, local runs, dev deploy state and logs, schemas and DDL, aggregate counts on dev, CI logs, public docs. Production **metadata** only if the project explicitly lists it (e.g. deploy status, version, aggregate metrics with no user-identifying dimension) |
| **Hand to {{OWNER}}** | {{OWNER}}, outside the agent session, from a **run request** | Every other production read in any tool: raw logs, traces, events, production SQL, resource specs. Any read that returns personal or customer data, credentials, secrets or environment variables. Privacy/data-subject requests. Shell or exec into a running workload. Anything behind a "really?" flag |
| **Never** | Nobody from an agent lane | Writes to production or shared external systems (MUST NOT 3): deploys, infra apply, data changes, publishing packages, merging PRs, posting messages as a human. Agents draft; humans act |

**When in doubt, it's Hand to {{OWNER}}.** The cost is one round trip. Getting it wrong puts a secret or a
customer record into model context and into the repo.

## Default classification by tool category

Each project fills its own **per-tool table** in `docs/project/Constitution.md` at bootstrap (and updates it
when a tool is added). Start from these defaults:

| Category | Agent runs | Hand to {{OWNER}} | Never (agent) |
|---|---|---|---|
| **Local code, tests, build** | Everything | — | — |
| **Git host / CI** | Read PRs, issues, pipelines, job logs, search code | Logs from production deploy jobs if they print secrets | Merge PRs, push to protected branches, change settings, post comments as the human (draft them) |
| **Issue tracker** | Read tickets; move cards per the board rules | — | Delete or bulk-edit |
| **Cloud CLI** (any provider) | Non-prod project reads with no secrets | Any production-project command; any secrets-manager command in any project | Create, update, delete, apply |
| **Kubernetes / orchestration** | Non-prod: get, describe, logs, events | Production anything beyond listed metadata; reading Secret objects anywhere; exec/attach/port-forward to prod | apply, delete, scale, rollout, edit |
| **Databases** | Non-prod: schema, EXPLAIN, aggregates, IDs, always `LIMIT` | Every production query; any query returning personal data | INSERT, UPDATE, DELETE, DDL, grants — in any environment (migrations ship as code) |
| **Observability** (logs, metrics, traces) | Non-prod queries scoped by environment; aggregate production metrics if listed | Production log lines, traces and events; any unscoped query | Create/edit monitors and dashboards |
| **Secrets managers, `.env` files, credential stores** | — | Reading, listing or pulling any secret | Writing secrets |
| **SaaS admin consoles / APIs** (payments, email, auth providers) | Sandbox/test-mode reads | Live-mode reads | Any live-mode write |
| **Chat / email** | Read team channels the project lists, for research | Mailboxes, customer-facing channels | Sending anything |
| **Package registries / deploy platforms** | Read versions and metadata | — | Publish, deploy, promote, roll back |

The guard hook (`.agent/hooks/guard.json`) encodes the project's version of this table.

---

## The run request

When a read is Hand to {{OWNER}}, the agent **stops that line of work** and writes a run request. Work that
doesn't depend on the answer continues. If the answer gates a sign-off, the claim is **BLOCKING** until
{{OWNER}} answers. Batch the requests the next step needs into one message; on a live Sev1/2, put them first.

```
RUN REQUEST <ticket>-RR<n> · <lane>
Claim:      <the one thing the answer confirms or refutes>
Where:      <tool · environment · context or connection · VPN?>
Run:        <exact command or query, copy-paste ready>
Safe:       <read-only verb · returns aggregates / IDs / status only · no secrets printed · bounded (LIMIT, --since)>
Expect:     <output shape, e.g. "one row, integer n" or "version 1.4.2, 3/3 ready">
Paste back: <the deciding value first, then the rest, e.g. "n, and the UTC time you ran it" — answers only, never raw output>
```

Agents load the **`run-request` skill** (`/run-request` in Claude Code, `@run-request` in Cursor) to write one. It holds
the drafting rules: deciding value first, absolute time ranges, an explicit target, one-line output.

### Flow

1. **Write it down.** Append the block to `Specs/<ticket>/Run-Requests.md` (template
   `docs/templates/run-requests.md`), numbered `<ticket>-RR1`, `-RR2`, … with `status: open` in the block heading and an
   empty answer section.
2. **Name it in chat**, in one line: `RR <ticket>-RR3 open · <claim>`. Keep going on anything that doesn't
   depend on it.
3. **{{OWNER}} runs it** outside the agent session — ideally piping the output through a filter so only the
   asked-for values remain — and answers either in the file (fills `Answer` and `Evidence`, and changes the heading's
   `status:` to `answered` or `declined`) or in chat.
4. **Record the evidence** in the lane spec:
   `Run by {{OWNER}} · <UTC> · <where> · <command> · → <answer>`.
   A chat answer is recorded as `Run by {{OWNER}} (chat) · <UTC of the message> · …`.
5. **Agents never write the answer or status fields** for {{OWNER}}. On `declined`, the claim stays
   unverified; say so.

Make queries **answer-shaped**: an aggregate, an ID list, a status. "Paste back the count" is safe; "paste
back the output" usually isn't.

## Evidence lines

| Read | Evidence line |
|---|---|
| Agent ran it | `Agent · <UTC> · <tool · environment> · <command> · → <result>` |
| {{OWNER}} ran it | `Run by {{OWNER}} · <UTC> · <where> · <command> · → <answer>` |
| SQL (either) | also the connection name and the exact SQL |
| Log query (either) | also the exact query and time window |

**If an agent runs a Hand-to-{{OWNER}} read itself, the result is not evidence.** Discard it, keep it out of
the specs, and write the run request.

## Re-run before posting

A **BLOCKING** finding that rests on an **agent-run read alone** (any environment) gets a re-run by
{{OWNER}} before it gates a sign-off or gets posted anywhere outside the specs (a PR thread, the tracker, a
drafted message). The evidence line then reads `Agent · … · re-run by {{OWNER}} <UTC> · → <answer>`. No
re-run is needed when a failing test or a `file:line` reference also supports the finding.

## Integration-test credentials

Some tests need real credentials. The pattern:

1. {{OWNER}} writes the credentials into a mode-600 file **outside the repo** (e.g. in a mode-700 directory
   under the system temp folder) and tells the agent the path.
2. The agent **sources it by path** into the test command only:
   `set -a && . /path/to/creds.env && set +a && <test command>`.
3. The agent never `cat`s, greps, echoes, copies or commits the file (MUST NOT 4).

## The guard hook backs this up

`.agent/hooks/guard.py` is a fail-closed pre-tool hook (Claude Code and Cursor). It blocks shell commands
and tool calls that match the project's **never** and **human** patterns, reads of credential files, and
writes to the guard itself, and tells the agent to write a run request instead. Its rules live in
`.agent/hooks/guard.json`; its tests in `.agent/hooks/test_guard.py`.

**The hook is a backstop, not the rule.** It reads the command string only. A script file, a command built
from variables, or a tool it doesn't know still falls under these rules alone. If the hook blocks something,
don't look for another way to run it — write the run request or ask. Changing the hook's config is a
deliberate edit by {{OWNER}}, recorded in the Constitution's amendment log.
