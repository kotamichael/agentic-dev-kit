# Lane — Financial correctness (`finance`)

Money is represented, computed, moved and recorded so the books always balance and no charge happens twice.

## Signals in intake

Payments, subscriptions, invoices, payouts, wallets, credits, balances · pricing, discounts, tax, currency
conversion · refunds, chargebacks · revenue reporting or reconciliation with a provider or bank.

## Registry entry

```json
{
  "id": "finance", "name": "Financial correctness", "skill": "role-finance",
  "after": "architect", "verify_after": "developer",
  "triggers": {
    "paths": ["**/billing/**", "**/payments/**", "**/ledger/**", "**/invoic*/**", "**/pricing/**", "**/tax/**", "**/webhooks/**"],
    "labels": ["billing", "payments", "finance", "money"],
    "keywords": ["price", "charge", "refund", "invoice", "payout", "balance", "currency", "tax", "discount", "subscription"]
  },
  "gate": "blocking",
  "sizes": ["quick", "standard", "complex", "bug"],
  "output": "Finance.md"
}
```

Runs on Quick tickets too: a one-line rounding change can be the costliest bug in the system.

## Position and why

After Architect: invariants and idempotency are designed, not patched in. Verify after Developer: money bugs pass
casual tests (the sum *looks* right), so the lane checks the math and the properties directly.

## Inputs

Product.md, Architect.md, the payment provider's API docs (idempotency, webhooks, refunds), existing ledger/billing
code, Constitution P-rules, accounting or finance owner's rules if any (rounding, recognition).

## Checklist

1. **Representation:** money is integer minor units or a fixed-precision decimal type — never binary floating point —
   always paired with a currency code. Currencies with non-2 minor units handled.
2. **Rounding:** one documented rule (half-even vs half-up), applied at one defined step; allocation of remainders
   (splitting 10.00 three ways) sums back exactly.
3. **Idempotency:** every charge, refund and payout carries an idempotency key, persisted before the provider call;
   retries reuse it; webhook handlers are idempotent by event ID.
4. **Ledger invariants:** double-entry (every movement debits one account and credits another; sum = 0) or an
   equivalent append-only record; balances derived from entries, not mutated in place.
5. **State machines:** payment/invoice states and legal transitions explicit; out-of-order webhooks handled.
6. **Concurrency:** two simultaneous charges or withdrawals can't overdraw — locking, conditional writes or unique
   constraints, named.
7. **Reconciliation:** a job compares internal records with the provider's report; mismatches surface, never auto-fix
   silently.
8. **Refunds, chargebacks, disputes:** partial refunds, refund > original prevented, fees accounted.
9. **Tax and FX:** source of rates, when they're fixed (at quote vs at charge), stored with the transaction.
10. **Audit trail:** who/what/when for every money movement and manual adjustment; adjustments are new entries.
11. **Time:** billing periods, proration and cutoffs in a defined timezone; month-end and leap-year cases.
12. **Test mode:** provider sandbox keys only outside production; live keys never in agent reach.

## Output spec — `Finance.md`

```
## Handoff
## Money model                 (types · currencies · rounding rule and where applied)
## Flows and state machines    (diagram per flow)
## Invariants                  (numbered; each with how it's enforced and tested)
## Idempotency and concurrency
## Reconciliation
## Verify                      (property-test results, invariant checks, provider-sandbox runs)
## Verdict
## Teaching notes
```

## Verdicts

**BALANCED** · **FINDINGS** · **BLOCKING** (float money, missing idempotency, an invariant without enforcement) ·
**NEEDS FINANCE OWNER** (accounting policy question for a human).

## Rows handed to QA

Property-based tests: allocations sum to the total; random sequences of charges/refunds keep the ledger at zero ·
replay the same request/webhook twice → one effect · two concurrent charges → no overdraw · rounding table across
currencies · out-of-order webhooks · partial and full refund · reconciliation finds a planted mismatch ·
month-end/proration boundaries.

## P-rule candidates

- P-MUST: money is integer minor units (or <decimal type>) with a currency code; floats for money fail review.
- P-MUST: every money-moving call is idempotent by key; every webhook handler by event ID.
- P-MUST NOT: update a balance in place — append entries.
- P-MUST NOT: run against live payment keys from an agent session.

## Guard additions

Under `human`: provider CLI calls with live keys or `--live` (e.g. `^stripe .*--live`); under `never`: provider CLI
writes in live mode (refunds, payouts, transfers).

## Teaching moment

Why idempotency keys turn "retry on timeout" from a double charge into a safe operation, and why the key must be saved
*before* the call. Check: *"The provider times out after charging — what does our retry do?"*

## Research prompts

The payment provider's idempotency, webhook signing and retry semantics · its test-mode tooling · the language's
decimal/money libraries · rounding rules required by the owner's accounting or jurisdiction · tax calculation services
· property-based testing library for the stack.
