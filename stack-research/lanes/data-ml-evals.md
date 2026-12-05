# Lane — Model quality and evals (`evals`)

For LLM and ML features: what "good" means in numbers, an eval set that measures it, and a gate that stops a prompt,
model or pipeline change from quietly making it worse.

## Signals in intake

Generation (chat, summaries, drafting) · classification, extraction, ranking or recommendation · RAG over documents ·
agents with tools · model or prompt changes expected often · user-facing AI output with safety or brand risk.

## Registry entry

```json
{
  "id": "evals", "name": "Model quality & evals", "skill": "role-evals",
  "after": "architect", "verify_after": "developer",
  "triggers": {
    "paths": ["**/prompts/**", "**/llm/**", "**/ai/**", "**/models/**", "**/evals/**", "**/rag/**", "**/embeddings/**"],
    "labels": ["ai", "llm", "ml", "evals", "prompt"],
    "keywords": ["prompt", "model", "LLM", "embedding", "retrieval", "classifier", "agent", "temperature", "fine-tune"]
  },
  "gate": "blocking",
  "sizes": ["quick", "standard", "complex"],
  "output": "Evals.md"
}
```

Runs on Quick tickets: a one-word prompt change can shift behavior more than a large code change.

## Position and why

*Design pass* after Architect: define metrics, thresholds and the eval set before the prompt is written, so the
change is judged against a target, not vibes. *Verify pass* after Developer: run the evals, compare with the baseline,
and pass or block.

## Inputs

Product.md (what good output looks like, for whom), Architect.md (model, provider, retrieval, tools),
`evals/` in the repo (datasets, graders, baselines), Constitution P-rules, cost and latency budgets.

## Checklist — design pass

1. **Task definition:** inputs, desired outputs, and failure modes users care about (wrong, unsafe, off-brand, slow,
   expensive).
2. **Metrics and thresholds:** per failure mode — exact-match/F1 for extraction, pass rate with a rubric grader for
   generation, groundedness/citation accuracy for RAG, tool-call correctness for agents. Thresholds written down.
3. **Eval set:** size and composition (typical, edge, adversarial, regression cases from past bugs); synthetic or
   anonymized — no real personal data unless the privacy lane allows it; versioned in the repo.
4. **Graders:** deterministic checks first; model-graded rubrics calibrated against human labels on a sample.
5. **Baseline:** current production prompt/model scored before the change.
6. **Safety and abuse:** prompt injection (especially via retrieved content and tool outputs), jailbreaks, harmful
   output, data exfiltration through tools; red-team cases in the set.
7. **Data handling:** what goes into prompts and logs; provider data-retention settings; PII redaction.
8. **Budgets:** tokens/cost per request and p95 latency; caching and model-tier choices.
9. **Non-determinism:** temperature/seed settings; how many runs per case; tolerance for flaky cases.
10. **Fallbacks:** behavior on provider error, timeout, refusal or low confidence.

## Checklist — verify pass

1. Run the full eval set; report each metric vs threshold and vs baseline, with run count.
2. Inspect a sample of failures by hand; classify them; new failure types become eval cases.
3. Cost and latency measured on the eval run.
4. Injection and red-team cases pass.
5. Pin the model version; a model upgrade is its own ticket through this lane.

## Output spec — `Evals.md`

```
## Handoff
## Task and failure modes
## Metrics and thresholds         (table: metric · threshold · grader)
## Eval set                       (version · size · composition · location)
## Baseline vs candidate          (table per metric, run count, date)
## Failure analysis               (sampled failures · category · action)
## Safety / injection results
## Cost and latency
## Verdict
## Teaching notes
```

## Verdicts

**PASS** (all thresholds met, no regression beyond tolerance) · **REGRESSION** (blocking: lists metrics) ·
**INSUFFICIENT EVALS** (set too small or missing a failure mode — blocking until added) · **NEEDS HUMAN LABELS**.

## Rows handed to QA

Eval suite in CI or a documented command (Type `CI` or `manual` with evidence) · regression cases for past bugs ·
injection via retrieved content and via tool output · provider timeout/refusal fallback · cost-per-request check ·
prompts and logs contain no PII for a sampled run.

## P-rule candidates

- P-MUST: any change to a prompt, model, retrieval or tool definition runs the eval suite; regressions block merge.
- P-MUST: model versions are pinned; upgrades go through this lane.
- P-MUST NOT: real personal data in eval sets, prompts in logs, or fixtures without privacy sign-off.
- P-MUST: retrieved and tool-returned content is treated as untrusted input.

## Guard additions

Under `never`: fine-tune/deploy/publish commands for models and prompt registries (e.g. provider CLIs' `deploy`,
`publish`, `fine_tuning.jobs.create`); under `human`: pulling production conversation logs.

## Teaching moment

Why "it looked good on five examples" isn't evidence for a stochastic system, and how a fixed eval set plus a baseline
turns a prompt tweak into a measurable change. Check: *"The new prompt scores 2 points higher on one run — is that a
real improvement? What would you check?"*

## Research prompts

The chosen provider's current model lineup, versioning/deprecation policy, data-retention and zero-retention options ·
eval frameworks and graders for the stack · current prompt-injection guidance (e.g. the OWASP LLM top 10, latest
edition) · the provider's prompt caching and pricing · structured-output support.
