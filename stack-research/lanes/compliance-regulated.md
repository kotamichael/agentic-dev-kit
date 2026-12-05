# Lane — Compliance and regulated domains (`compliance`)

Maps a change to the project's regulatory regime and its controls, and prepares the evidence an audit will ask for.
**Agents never claim compliance.** A named human compliance owner signs off; the lane prepares, checks and records.

## Signals in intake

Health or medical data · financial services (lending, banking, investments, card data) · legal records · children's
data or users under a regulated age · education records · government or public-sector buyers · any named regulation,
certification or audit (research which applies — e.g. HIPAA, PCI DSS, SOC 2, ISO 27001, COPPA, FERPA, GDPR).

## Registry entry

```json
{
  "id": "compliance", "name": "Compliance", "skill": "role-compliance",
  "after": "product", "verify_after": "qa",
  "triggers": {
    "paths": ["**/audit/**", "**/consent/**", "**/records/**", "**/*.tf", "**/iam/**"],
    "labels": ["compliance", "regulated", "audit", "phi", "pci"],
    "keywords": ["audit", "regulation", "consent", "retention", "patient", "minor", "cardholder", "records", "access log"]
  },
  "gate": "blocking",
  "sizes": ["standard", "complex"],
  "output": "Compliance.md"
}
```

## Position and why

*Scoping pass* after Product: which controls a ticket touches shapes the AC and the design. *Evidence pass* after QA
(`verify_after: qa`): before merge, the evidence each control needs exists and is filed. Same `Compliance.md`,
rewritten at HEAD.

## Prerequisites (set at bootstrap)

- `docs/project/Compliance/` with: the regime(s) in scope, a **controls register** (control ID · requirement in plain
  words · how the project meets it · evidence location · owner), and the **named human compliance owner**.
- Without a named human owner, the lane's verdict is always **NEEDS COMPLIANCE OWNER**.

## Inputs

Product.md, Architect.md (once written), the controls register, Constitution P-rules, prior change records.

## Checklist — scoping pass

1. Which controls in the register this ticket touches (access control, audit logging, encryption, retention, consent,
   change management, vendor management, incident response).
2. New data categories that change the regime's scope (e.g. cardholder data entering a system that was out of scope).
3. New vendors or subprocessors: agreements needed (a human obtains them).
4. Requirements to add as AC (audit log entries, consent capture, retention enforcement, access review).
5. Questions only a human can answer, tagged BLOCKING, routed to the compliance owner.

## Checklist — evidence pass

1. Each touched control has evidence: test results, config screenshots or exports (by a human where production),
   review records, the PR and its approvals.
2. Change record: what changed, who approved, when deployed, rollback plan — linked from the controls register.
3. Audit logs for the new actions exist and are tamper-evident per the register.
4. No regulated data in dev, test fixtures, specs, logs or prompts.
5. Segregation of duties held: author ≠ approver ≠ deployer where the regime requires it.

## Output spec — `Compliance.md`

```
## Handoff
## Regime and controls touched   (table: control · requirement · how met · evidence · status)
## Scope changes                 (data categories, systems, vendors)
## AC added                      (copied into Product.md)
## Questions for the compliance owner
## Evidence                      (evidence pass: per control, link + date)
## Change record
## Verdict                       (+ compliance owner sign-off: name · date)
## Teaching notes
```

## Verdicts

**CONTROLS MET (pending owner sign-off)** · **GAPS** (listed) · **SCOPE CHANGE** (the change expands regulated scope —
stop for a human decision) · **NEEDS COMPLIANCE OWNER**. Only the human writes "approved".

## Rows handed to QA

Audit log entry written for each new sensitive action (who, what, when) · access denied to roles without the
permission · retention/deletion job enforces the period · encryption at rest/in transit verified by config check ·
regulated data absent from logs.

## P-rule candidates

- P-MUST: every change touching a control lists it in Compliance.md with evidence before merge.
- P-MUST NOT: agents state or imply that the project "is compliant" or "certified" in any doc, PR or message.
- P-MUST: regulated data never appears in non-production environments, specs or prompts.
- P-MUST: approvals follow segregation of duties.

## Guard additions

Production data access tools under `human`; export/dump commands for regulated stores under `never` from agents;
audit-log deletion or retention changes under `never`.

## Teaching moment

The difference between *having* a control and *being able to prove it*: audits are about evidence, which is why the
evidence pass runs before merge, not before the audit. Check: *"An auditor asks who approved this change and when —
where do we point them?"*

## Research prompts

Which regimes apply given domain, data and market (and their current versions) · the regime's control catalog or
requirements in plain words · the cloud provider's compliance programs and shared-responsibility model · required
agreements with vendors (e.g. business associate or data processing agreements) · audit-log and retention
requirements · whether AI tools and model providers are allowed to process this data.
