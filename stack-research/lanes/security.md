# Lane — Security (`security`)

A per-ticket threat model at design time and a security review of the diff, for anything that touches trust boundaries.

## Signals in intake

Users log in · roles, teams or tenants · exposed to the public internet · payments · file uploads or user-generated
content · admin or internal tools with powerful actions · third-party integrations with credentials · personal data.

## Registry entry

```json
{
  "id": "security", "name": "Security", "skill": "role-security",
  "after": "architect", "verify_after": "developer",
  "triggers": {
    "paths": ["**/auth/**", "**/middleware/**", "**/permissions/**", "**/api/**", "**/upload*/**", "**/*.tf", "Dockerfile", "**/package.json", "**/requirements*.txt", "**/go.mod"],
    "labels": ["security", "auth", "pii", "payments"],
    "keywords": ["login", "token", "session", "role", "permission", "upload", "webhook", "secret", "admin"]
  },
  "gate": "blocking",
  "sizes": ["standard", "complex", "bug"],
  "output": "Security.md"
}
```

Blocking on auth, payments and personal-data paths; the bootstrap may set `advisory` for other paths by splitting
triggers in Architect.md § Lanes.

## Position and why

*Threat model* after Architect, before code: fixing a trust boundary in design costs minutes. *Diff review*
(`verify_after: developer`) before Peer Review: checks the code does what the model said. Same `Security.md`, rewritten
at HEAD with a `## Verify` section.

## Inputs

Architect.md (components, data flow), Product.md, Constitution (P-rules, live-read table), Engineering-Standards,
the project's chosen verification standard (e.g. an OWASP ASVS level), dependency manifests and lockfiles.

## Checklist — threat model

1. **Data-flow sketch:** actors, entry points, trust boundaries, data stores; mark what crosses a boundary.
2. **STRIDE pass** (spoofing, tampering, repudiation, info disclosure, DoS, elevation) per boundary crossing; keep the
   ones that apply.
3. **AuthN:** how identity is established, session/token lifetime, rotation, revocation, MFA where required.
4. **AuthZ:** every new endpoint/action names its rule; checks on the server, by object (no IDOR); tenant isolation in
   every query.
5. **Input:** validation at the boundary, output encoding, parameterized queries, file type/size limits, SSRF on any
   user-supplied URL, deserialization.
6. **Secrets:** where they live, who reads them, no secrets in client code, logs or error messages.
7. **Abuse cases:** enumeration, brute force, rate limits, replay, mass assignment, expensive-query DoS.
8. **Dependencies:** new packages: maintenance, known advisories, install scripts, license; lockfile updated.
9. **Logging:** security events recorded (login, permission change, failure) without secrets or personal data.
10. **Infra:** least-privilege roles, network exposure, default-deny.

## Checklist — diff review

1. Each threat in the model has a control in code or an accepted-risk entry signed by {{OWNER}}.
2. Every new route/action has an authZ check and a test proving a different user/tenant is refused.
3. Run the dependency audit and static analysis the standards name; triage every high/critical.
4. Grep the diff for secrets, debug backdoors, disabled verification (TLS, CSRF, signature checks).
5. Error paths don't leak stack traces or internals.

## Output spec — `Security.md`

```
## Handoff
## Scope and data flow        (diagram + trust boundaries)
## Threats                    (table: ID · boundary · STRIDE · scenario · control · status)
## AuthN / AuthZ              (per endpoint/action: rule · test)
## Dependencies               (new/changed · advisories · decision)
## Accepted risks             (signed by {{OWNER}} with date)
## Verify                     (diff review results + tool output summary)
## Verdict
## Teaching notes
```

## Verdicts

**NO FINDINGS** · **FINDINGS (non-blocking)** · **BLOCKING** (unmitigated threat on a blocking path) ·
**ACCEPTED RISK** (owner-signed). Security never self-approves an accepted risk.

## Rows handed to QA

Cross-user and cross-tenant access refused (one per new object type) · unauthenticated access refused · rate limit
triggers · malicious input cases (injection, oversized file, bad MIME) · token expiry/revocation · dependency audit in
CI (Type `CI`).

## P-rule candidates

- P-MUST: every server action checks authorization on the object, with a negative test.
- P-MUST: dependency audit runs in CI; high/critical findings block merge unless waived with reason.
- P-MUST NOT: disable TLS verification, CSRF protection or signature checks, in any environment.

## Guard additions

Cloud IAM writes and secret writes under `never` (e.g. `^(aws|gcloud|az) .*\b(iam|secrets?)\b.*\b(create|put|set|add|update|delete)`);
security scanners that upload code to third parties under `human` if the owner hasn't approved them.

## Teaching moment

The difference between authentication and authorization, and why most real breaches are missing object-level checks
(IDOR), not broken crypto. Check: *"User A changes the ID in this URL to user B's — which line stops them?"*

## Research prompts

Current OWASP ASVS version and the level fitting this project · OWASP Top 10 current edition · the framework's built-in
CSRF/XSS/auth protections and how they're disabled by mistake · the auth provider's token and session guidance ·
dependency audit and SAST tools for the stack · secret scanning on the git host.
