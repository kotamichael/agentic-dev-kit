# Lane — Performance and reliability (`perf`)

Budgets, load, failure behavior and capacity, checked against the real queries and calls the change makes.

## Signals in intake

Stated latency or throughput targets · SLOs or uptime commitments · high or spiky traffic · large datasets ·
real-time features · batch jobs with deadlines · costly infrastructure · many downstream dependencies.

## Registry entry

```json
{
  "id": "perf", "name": "Performance & reliability", "skill": "role-perf",
  "after": "developer",
  "triggers": {
    "paths": ["**/queries/**", "**/repositories/**", "**/jobs/**", "**/workers/**", "**/cache/**", "**/migrations/**"],
    "labels": ["performance", "reliability", "slo", "scale"],
    "keywords": ["slow", "latency", "timeout", "retry", "cache", "batch", "bulk", "index", "throughput", "queue"]
  },
  "gate": "advisory",
  "sizes": ["standard", "complex"],
  "output": "Perf.md"
}
```

**Advisory by default; blocking when the project has an SLO or budget** in the Constitution — set `"gate": "blocking"`
at bootstrap in that case.

## Position and why

After Developer: performance is judged on the real code — the actual query plans, call counts and payload sizes — not
on the design. Big design risks (a hot path through an external API) are flagged to Architect in that lane's spec.

## Inputs

Architect.md, Developer.md, the diff, Constitution budgets/SLOs, Engineering-Standards, dev-environment query plans
and metrics (agent-run), production metrics (metadata only, per the live-read table; anything else a run request).

## Checklist

1. **Budget:** the latency/throughput budget for the touched path (from SLO or Product); measured or estimated cost.
2. **Queries:** N+1 patterns, missing indexes (check `EXPLAIN` on dev with realistic volume), unbounded result sets,
   pagination, lock duration, migrations that rewrite large tables.
3. **Calls:** external calls on the hot path; each has a timeout; retries are bounded with backoff and jitter, and only
   for idempotent operations.
4. **Caching:** what's cached, key, TTL, invalidation; stampede protection; correctness when stale.
5. **Payloads:** response and message sizes, compression, over-fetching.
6. **Concurrency and queues:** worker counts, back-pressure, poison messages, ordering assumptions, dead-letter path.
7. **Failure modes:** dependency down/slow → what users see; partial failure; circuit breaking or graceful degradation.
8. **Resource use:** memory growth on large inputs, connection pool sizing, file handles.
9. **Observability:** metrics/traces/logs to tell if this path breaches its budget after deploy; an alert if an SLO exists.
10. **Capacity and cost:** expected load × per-request cost; infra cost delta.

## Output spec — `Perf.md`

```
## Handoff
## Budget and load profile
## Findings                   (table: area · finding · evidence (plan, count, measurement) · severity)
## Failure modes              (dependency · behavior · user impact)
## Observability              (metrics/alerts added or needed)
## Post-deploy checks         (what to watch, for how long — run requests for production)
## Verdict
## Teaching notes
```

## Verdicts

**WITHIN BUDGET** · **FINDINGS** · **OVER BUDGET** (blocking when gated) · **UNMEASURED** (budget can't be checked
before deploy — post-deploy rows required).

## Rows handed to QA

Load or benchmark test for the path against the budget (Type per standards) · query count assertion for list
endpoints (no N+1) · timeout and retry behavior with a slow/failing fake dependency · large-input case · cache
invalidation correctness · post-deploy latency/error-rate check (run request for production).

## P-rule candidates

- P-MUST: every outbound network call has a timeout; retries are bounded and only on idempotent operations.
- P-MUST: list endpoints paginate; no unbounded queries.
- P-SHOULD: migrations on large tables are online / batched, reviewed by this lane.

## Guard additions

Under `never`: load-test tools pointed at production (e.g. `^(k6|locust|artillery|ab|hey|wrk)\b.*(prod|production)`).

## Teaching moment

Why retries without backoff and timeouts turn one slow dependency into an outage (retry storms, exhausted pools).
Check: *"The payment API takes 30s to answer — what happens to our worker pool?"*

## Research prompts

The data store's query-plan tooling and indexing guidance · the framework's N+1 detection tools · recommended HTTP
client timeout/retry settings for the stack · load-testing tools for the stack · the hosting platform's metrics and
alerting · SLO practice (error budgets) for the owner's scale.
