# Playbook — AI / LLM app

**Applies when** the product calls a language model: chat assistants, summarization/extraction, retrieval-augmented
generation (RAG), agents with tools, classification. Usually paired with [web-app](web-app.md) or
[api-service](api-service.md).

## Decision areas

### 1. Model provider and model choice
- **Weigh:** quality on *your* task (measured by evals, not leaderboards), latency, cost per request, context window, tool-use support, data-retention terms, regional availability, rate limits.
- **Ask:** What does one good output look like? Can you give five real examples? What may we send to a third-party API (personal data, confidential documents)?
- **Categories:** hosted frontier model APIs · cloud-platform model hosting · open-weight models self-hosted.
- **Research note:** model IDs, prices and limits change often. Verify against the provider's current docs on the day, and record the exact model ID and date in Stack-Decision.
- **Red flags:** choosing a model before an eval set exists; hard-coding a model ID in many places.

### 2. Integration layer
- **Weigh:** direct provider SDK vs abstraction frameworks; streaming; structured output; tool calling; retries and timeouts.
- **Categories:** official provider SDKs · thin multi-provider clients · agent/orchestration frameworks.
- **Red flags:** a heavy framework that hides prompts and makes debugging hard; no timeout or retry policy.

### 3. Prompt management
- **Weigh:** prompts as versioned code, templating, review process, per-environment variants.
- **Red flags:** prompts edited in production without evals; prompts scattered as string literals.

### 4. Retrieval (if RAG)
- **Weigh:** corpus size and update rate, chunking, embedding model, hybrid (keyword + vector) search, access control on retrieved documents.
- **Categories:** vector extensions to existing databases · dedicated vector databases · search engines with vector support.
- **Red flags:** retrieval that ignores document permissions; no evaluation of retrieval quality separately from generation.

### 5. Evaluation
- **Weigh:** golden datasets from real examples, automated graders (exact match, rubric, model-graded with human spot checks), regression gating in CI, cost of running evals.
- **Ask:** Who decides what "good" means? Who reviews failures?
- **Red flags:** shipping prompt changes judged by a few manual tries.

### 6. Safety, privacy and abuse
- **Weigh:** prompt injection (especially with tools and retrieved content), output filtering, personal data in prompts and logs, user consent, rate limiting, cost caps.
- **Red flags:** tools with write access callable from untrusted input without confirmation; full prompts with personal data in logs.

### 7. Observability and cost control
- **Categories:** LLM tracing/observability tools · provider usage dashboards · per-user/tenant budgets.
- **Ask:** Monthly budget? Per-user limits?

### 8. Agents and tools (if any)
- **Weigh:** tool permissions (read vs write), human-in-the-loop for consequential actions, loop limits, sandboxing.

## Test layers

unit (prompt templating, parsers, tool handlers — model faked) · integration (real model call on a tiny set, marked
and budgeted) · eval suite (golden set with graders; thresholds gate merges that touch prompts, models or retrieval) ·
red-team/safety cases (prompt injection, jailbreak attempts, personal-data leakage) · e2e (the user flow with a real or
recorded model) · post-deploy (quality and cost monitors; production transcripts are personal data → run requests,
aggregates only).

## Walking skeleton

Using the provider's official SDK: one endpoint/feature that sends a versioned prompt and streams a response · model ID
and parameters in config, not code · timeout, retry and error handling · structured output parsed and validated (if
used) · a 10–20 case eval set from the owner's real examples with an automated grader, runnable with one command and in
CI (budgeted) · tracing of prompt version, model, tokens, latency and cost with personal data redacted · API key in a
secret store, never in code or logs.

## CI essentials

Lint · unit (model faked) · eval suite on PRs that touch prompts/models/retrieval, with pass thresholds · safety test
set · cost guard on CI eval runs.

## Guard additions (`guard.json`)

- **Never:** changing production prompts/config directly · deleting or overwriting vector indexes in production ·
  fine-tune job submission or model deployment to production · raising provider spend limits.
- **Hand to owner:** reading production transcripts, traces or user uploads · provider console/API reads that return usage by user.
- **Secret paths:** `.env*` files holding provider API keys, provider CLI credential files.

## Constitution P-rule candidates

- P-MUST: Any change to a prompt, model, parameters or retrieval passes the eval suite at or above the recorded threshold.
- P-MUST: Tools that write or spend require explicit user confirmation, and untrusted content (user input, retrieved documents, web pages) never grants new permissions.
- P-MUST: Every model call has a timeout, a retry policy and a per-request cost bound.
- P-MUST NOT: Send personal or confidential data to a model provider beyond what the owner approved and the provider's terms allow.
- P-MUST NOT: Log full prompts or completions containing personal data.

## Release model

Prompt/model changes ship like code: PR → evals → merge → dev → shadow or A/B where traffic allows → production behind a
flag → quality and cost monitors watched. Keep the previous prompt/model config one switch away for rollback.
