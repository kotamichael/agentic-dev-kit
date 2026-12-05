# Playbook — Data pipeline

**Applies when** it moves or transforms data on a schedule or stream: ETL/ELT, analytics models, event processing,
ML feature pipelines, syncs between systems, backfills.

## Decision areas

### 1. Batch, streaming or both
- **Weigh:** freshness requirement (daily, hourly, seconds), volume, cost, operational complexity.
- **Ask:** How fresh must the output be? What happens if it's a day late?
- **Red flags:** streaming chosen when daily batch meets the need; batch chosen when consumers need near-real-time.

### 2. Orchestration
- **Weigh:** scheduling, dependencies between tasks, retries, backfill support, observability, managed vs self-hosted.
- **Categories:** workflow orchestrators · warehouse-native scheduling · cloud scheduler + functions · stream processors.
- **Red flags:** cron on a single VM for critical pipelines with no alerting.

### 3. Transformation layer
- **Categories:** SQL-based transformation frameworks with testing · dataframe libraries · distributed compute engines.
- **Ask:** Who writes transformations — engineers, analysts, both?

### 4. Storage: sources, warehouse/lake, outputs
- **Weigh:** query patterns, cost model (storage vs compute), formats (columnar, table formats), retention, access control.
- **Categories:** cloud warehouses · lakehouse table formats on object storage · operational databases as sinks · feature stores.
- **Red flags:** no partitioning strategy for large tables; output tables consumers write to as well.

### 5. Ingestion and change data capture
- **Categories:** managed connectors · CDC tools · event streams · API pollers.
- **Red flags:** full reloads of large tables when CDC is available; polling APIs past rate limits.

### 6. Data contracts and schema evolution
- **Weigh:** who owns source schemas, how changes are announced, validation at boundaries.
- **Red flags:** silent schema drift breaking downstream; no record of who consumes an output.

### 7. Data quality and observability
- **Categories:** assertion/expectation frameworks · freshness and volume monitors · lineage tools.
- **Ask:** What does "the data is wrong" look like to a consumer? Which checks would catch it?

### 8. Privacy and governance
- **Weigh:** personal data classification, masking/pseudonymization, retention and deletion requests, access audits, data residency.
- **Red flags:** personal data copied into dev environments; no deletion path for user data requests.

## Test layers

unit (transformation functions, SQL models against small fixtures) · data tests (uniqueness, not-null, accepted values,
referential integrity, row-count expectations) · integration (run the pipeline end to end on a dev dataset) ·
backfill dry-run (counts before/after on a sample) · post-deploy (freshness and volume checks; production queries
are run requests returning aggregates only).

## Walking skeleton

Scaffolded with the chosen orchestrator/transformation tool's project template: one source ingested into dev storage ·
one transformation producing one output table · one data-quality test on it · orchestration runs it on a schedule in
dev · idempotent re-run proven (run twice, same result) · lineage/README showing source → output · unit + data tests in
CI · synthetic or masked data only in dev.

## CI essentials

Lint/format (SQL and code) · unit · compile/parse all models · data tests against a CI dataset · diff of changed models
(what tables change) · deploy definitions to dev on merge.

## Guard additions (`guard.json`)

- **Never:** writes to production warehouse/lake (`INSERT/UPDATE/DELETE/MERGE/CREATE/DROP/TRUNCATE` against prod
  connections) · triggering production runs or backfills · changing production schedules · deleting buckets/objects in prod.
- **Hand to owner:** any query on production data (aggregates and IDs only, via run request) · reading connector
  credentials · sampling rows that contain personal data in any environment.
- **Secret paths:** warehouse credential files and profiles (e.g. `~/.dbt/profiles.yml`), cloud service-account keys.

## Constitution P-rule candidates

- P-MUST: Every pipeline is idempotent — re-running a period produces the same output, never duplicates.
- P-MUST: Backfills and production data changes are human-run jobs with a dry-run count, before/after evidence and an undo plan.
- P-MUST: Every output table has an owner, a freshness expectation and at least one data-quality test.
- P-MUST NOT: Copy unmasked personal data into non-production environments.
- P-MUST NOT: Change an output's schema without notifying its consumers (Handoffs) first.

## Release model

PR → CI on CI dataset → merge deploys definitions to dev → dev run verified → promote to production → first production
run watched (freshness/volume checks via run requests). Schema changes additive first; destructive changes after
consumers migrate.
