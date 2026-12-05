# Lane — Privacy and personal data (`privacy`)

What personal data a change collects, why, where it goes, how long it stays, and how it's exported or deleted.

## Signals in intake

Accounts with names, emails, addresses, phone numbers · location, device or behavioral tracking · analytics or ad
pixels · user-generated content · deletion or export requests · users in jurisdictions with privacy law (research
which) · data sent to third parties (email, CRM, LLM providers).

## Registry entry

```json
{
  "id": "privacy", "name": "Privacy & data", "skill": "role-privacy",
  "after": "architect",
  "triggers": {
    "paths": ["**/migrations/**", "**/models/**", "**/schema*", "**/analytics/**", "**/tracking/**", "**/export*/**"],
    "labels": ["privacy", "pii", "gdpr", "data"],
    "keywords": ["email", "address", "phone", "location", "tracking", "analytics", "consent", "delete account", "export"]
  },
  "gate": "blocking",
  "sizes": ["standard", "complex", "bug"],
  "output": "Privacy.md"
}
```

## Position and why

After Architect: what to collect and where it flows is a design decision. Once it's in a production table and three
vendors, minimizing it is a migration and a backfill.

## Inputs

Product.md (why the data is needed), Architect.md (stores, flows, vendors), `docs/project/Data-Inventory.md` if the
project keeps one (recommend it), Constitution P-rules, the privacy policy text if one exists.

## Checklist

1. **Inventory delta:** each new or changed personal-data field — category, sensitivity (special categories flagged),
   source, store, who can read it.
2. **Purpose and minimization:** a stated purpose per field; drop or coarsen anything not needed (age band vs birth
   date, city vs address).
3. **Lawful basis / consent:** where consent is the basis, how it's captured, versioned and withdrawn; consent checked
   before processing, not just stored.
4. **Retention:** a period per field and the mechanism that enforces it (job, TTL); backups included.
5. **Deletion and export (subject requests):** the new data is found by user ID, exported in a readable form, and
   deleted or anonymized everywhere, including caches, search indexes, analytics, vendors and logs.
6. **Third parties:** each vendor receiving the data, what fields, contract/processing terms (human check), region.
7. **Logs, errors, analytics:** no personal data in logs, error trackers, URLs or analytics events; IDs instead.
8. **Residency and transfers:** where stores and vendors are located vs where users are.
9. **Access:** internal/admin access is role-limited and audited.
10. **Test and dev data:** synthetic or anonymized; production personal data never copied to dev or into specs.

## Output spec — `Privacy.md`

```
## Handoff
## Data inventory delta        (field · category · purpose · basis · store · retention · vendors)
## Flows                       (diagram: collection → stores → vendors → deletion)
## Subject requests            (export path · deletion path · what's anonymized vs deleted)
## Logging and analytics
## Open questions for a human  (legal/DPO questions — agents don't answer legal questions)
## Verdict
## Teaching notes
```

## Verdicts

**OK** · **MINIMIZE** (collect less — listed) · **BLOCKING** (no purpose, no deletion path, personal data in logs or
to an unvetted vendor) · **NEEDS LEGAL** (a human privacy owner must answer).

## Rows handed to QA

Export contains the new fields for a test user · deletion removes them from every listed store (query per store) ·
consent withdrawn → processing stops · logs and analytics events for the flow contain no personal data (inspect a
sample) · retention job deletes expired rows.

## P-rule candidates

- P-MUST: every personal-data field is in the data inventory with purpose and retention.
- P-MUST NOT: personal data in logs, URLs, analytics events or LLM prompts unless the inventory allows it.
- P-MUST: new personal data is covered by export and deletion before release.

## Guard additions

Add analytics/CRM export CLIs and production data dumps under `human` (e.g. `pg_dump .*prod`, `mongoexport .*prod`).

## Teaching moment

Why deletion is the hardest privacy requirement (data copies spread to caches, vendors and backups), and why
minimization at design time is cheaper than any deletion pipeline. Check: *"A user asks to be deleted — list every
place this ticket's data ends up."*

## Research prompts

Which privacy laws apply given the owner's users (e.g. GDPR, CCPA/CPRA and others — research current scope and
thresholds) · subject-request deadlines · special categories · the analytics tool's data-collection settings · each
vendor's data-processing terms and regions · the framework's log-redaction options.
