# Playbook — API / service

**Applies when** other programs call it over the network: REST/GraphQL/RPC APIs, background workers, queue consumers,
webhooks, scheduled jobs that are part of a service.

## Decision areas

### 1. Language and runtime
- **Weigh:** team familiarity, performance and concurrency needs, ecosystem for the domain (payments, ML, etc.), hosting support, cold-start cost if serverless.
- **Ask:** What does the team already run in production? Any latency or throughput target?
- **Categories:** _Examples to research, not defaults: TypeScript/Node, Python, Go, Java/Kotlin, C#, Rust, Elixir, Ruby._
- **Red flags:** a runtime nobody on the team can debug in production.

### 2. Framework
- **Weigh:** batteries-included vs minimal, validation, OpenAPI/schema generation, middleware, testing support, maturity.
- **Categories:** full-stack frameworks · minimal HTTP routers · RPC frameworks with schema-first codegen.

### 3. API style and contract
- **Weigh:** who the clients are, versioning, codegen, browser compatibility, streaming.
- **Ask:** Who calls this — our own frontend, partners, the public? Will we need to support old clients?
- **Categories:** REST + OpenAPI · GraphQL · gRPC / protobuf · tRPC-style typed RPC · event/message contracts.
- **Red flags:** no written contract; breaking changes with no versioning plan.

### 4. Data store
- **Weigh:** data shape and relations, consistency needs, query patterns, scale, managed vs self-run, backups and point-in-time restore, cost.
- **Ask:** What are the core entities? How much data in a year? Any reporting/analytics needs?
- **Categories:** relational · document · key-value/cache · search engine · time-series · object storage.
- **Red flags:** a document store for highly relational data; no backup/restore story.

### 5. Data access and migrations
- **Weigh:** type safety, raw SQL access, migration tooling (versioned, reversible, reviewed), how migrations run in deploys.
- **Categories:** ORMs · query builders · SQL-first codegen · migration tools.
- **Red flags:** migrations applied by hand; schema changes that break the currently deployed version.

### 6. Async work: queues, events, schedules
- **Weigh:** delivery guarantees (at-least-once means idempotent handlers), retries, dead-letter handling, ordering, observability.
- **Ask:** Is there work that shouldn't block a request (emails, exports, webhooks)?
- **Categories:** managed queues · streaming platforms · database-backed job queues · cron/scheduler services.
- **Red flags:** non-idempotent consumers on at-least-once delivery; poison messages retried forever.

### 7. Authentication between clients and services
- **Categories:** session cookies · bearer tokens (JWT/opaque) via an identity provider · API keys · mTLS · cloud workload identity.
- **Red flags:** long-lived shared secrets in code; no rotation plan.

### 8. Observability
- **Weigh:** structured logs, metrics, traces, error tracking, alerting, cost; what's already in the org.
- **Categories:** OpenTelemetry-compatible SDKs + a backend · hosted APM · error trackers.
- **Red flags:** logging personal data; no way to correlate a request across services.

### 9. Hosting and deployment
- **Categories:** containers on a PaaS · managed Kubernetes · serverless functions · VMs.
- **Ask:** Existing platform or cloud account? On-call expectations?

### 10. Configuration and secrets
- **Categories:** platform secret stores · cloud secret managers · vault services. Twelve-factor env config.
- **Red flags:** secrets in the repo, in CI logs, or in container images.

## Test layers

unit (handlers and domain logic, collaborators faked) · integration (real database/queue via containers or emulators) ·
contract (schema/OpenAPI conformance, consumer-driven contracts where clients are separate) · e2e (HTTP against the
running service) · load (optional, for stated targets) · post-deploy (health and smoke; production is a run request
when it touches data).

## Walking skeleton

Generated with the framework's official starter where one exists: one health endpoint · one endpoint that reads and
one that writes to the real data store through a versioned migration · request validation and a consistent error
shape · structured logging with a request ID · the API contract file (OpenAPI/proto/schema) checked in · unit +
integration (real DB in a container) + one e2e test passing · runs locally with one command (e.g. compose) · CI builds
an image/artifact and deploys to dev · `.env.example` only.

## CI essentials

Lint · type-check/compile · unit · integration with service containers · contract check (spec valid; breaking-change
diff against main) · build artifact/image · vulnerability scan of dependencies and image · deploy to dev on merge.

## Guard additions (`guard.json`)

- **Never:** migration commands pointed at production (`* migrate` with a prod URL/profile) · `kubectl`/`helm`
  mutating verbs on prod contexts · cloud CLI writes on prod profiles/projects · queue purge/delete on prod ·
  `psql`/`mysql` non-read statements against prod hosts.
- **Hand to owner:** any read on production databases, logs with payloads, traces, queue message peeks · cloud
  secret-manager reads in any environment · `kubectl get secret`, `exec`, `port-forward` on prod.
- **Secret paths:** cloud CLI credential directories, kubeconfigs for prod, `.env*`.

## Constitution P-rule candidates

- P-MUST: Every migration is backward compatible with the currently deployed version (expand → migrate → contract).
- P-MUST: Message and webhook handlers are idempotent; poison messages go to a dead-letter path, transient errors retry with backoff.
- P-MUST: No breaking API change without a version bump or a recorded deprecation window.
- P-MUST NOT: Log secrets, tokens or personal data; never put them in URLs.
- P-SHOULD: Every external call has a timeout.

## Release model

PR → integration branch → deploy dev → post-deploy smoke → promote to production (merge to production branch or
tagged release). Rolling or blue/green deploys with health checks; migrations run as a separate, ordered step before
the code that needs them. Rollback plan stated in the PR's Notes when schema or contracts change.
