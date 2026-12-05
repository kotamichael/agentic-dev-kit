# Playbook — Infrastructure

**Applies when** the repo defines cloud resources, clusters, networks, IAM, DNS, CI runners or platform tooling as
code. Often accompanies other types as an `infra/` directory.

## Decision areas

### 1. Cloud and account structure
- **Weigh:** existing org accounts/projects, separation of environments (one account/project per environment is the safe default), billing, region and residency.
- **Ask:** Is there an existing cloud org and landing zone? Who owns billing? Any residency requirements?
- **Red flags:** dev and prod in the same account with shared IAM.

### 2. Infrastructure-as-code tool
- **Weigh:** team skills, multi-cloud needs, state management, module ecosystem, license terms, drift detection.
- **Categories:** declarative HCL-style tools · general-purpose-language IaC · cloud-native templates · Kubernetes manifests with templating/overlays · GitOps controllers. _Examples to research, not defaults: Terraform/OpenTofu, Pulumi, CloudFormation/CDK, Bicep, Helm, Kustomize, Argo CD/Flux._
- **Red flags:** clicking resources in the console that IaC also manages; license changes not reviewed.

### 3. State and secrets
- **Weigh:** remote state with locking and encryption, who can read state (it often contains secrets), secret managers.
- **Red flags:** state files committed to git; secrets in variables files.

### 4. Module and environment layout
- **Categories:** shared modules + per-environment stacks · workspaces · directory-per-environment.
- **Red flags:** copy-pasted environments that drift; one giant stack where a small change plans hundreds of resources.

### 5. Change workflow
- **Weigh:** plan on PR, policy checks, human apply, drift detection schedule.
- **Categories:** CI-driven plan/apply with approvals · PR-automation tools for IaC · GitOps reconciliation.
- **Red flags:** apply from laptops; auto-apply to production without a human gate.

### 6. Policy, security and cost
- **Categories:** policy-as-code engines · IaC security scanners · cost estimation on PR.
- **Ask:** Any compliance framework? Budget alerts?

### 7. Observability of the platform
- Logging, metrics and alerting for the infrastructure itself; who gets paged.

## Test layers

static (format, validate, lint, security and policy scans) · plan review (plan output attached to the PR) · module
tests (ephemeral environments created and destroyed by test frameworks, in a sandbox account) · post-apply checks
(resources exist and behave; production checks via run requests) · drift detection (scheduled plan).

## Walking skeleton

One environment (dev/sandbox) managed by IaC: remote state with locking · one small resource (e.g. a storage bucket
or namespace) created through the full PR workflow (format → validate → scan → plan posted to PR → human apply) ·
module structure ready for a second environment · README with bootstrap steps for the state backend · no credentials
in the repo; CI uses short-lived identity federation set up by the owner.

## CI essentials

Format check · validate · lint · security/policy scan · plan on every PR (posted as an artifact or comment) · cost
estimate (optional) · apply only via a protected, human-approved job.

## Guard additions (`guard.json`)

- **Never:** `terraform apply|destroy|import|state rm|state mv|taint`, `tofu` equivalents, `pulumi up|destroy|refresh --yes`,
  `cdk deploy|destroy`, `aws cloudformation deploy|delete-stack`, `kubectl apply|delete|patch|scale|rollout` on any
  non-local context, `helm install|upgrade|uninstall|rollback`, cloud CLI create/update/delete verbs, IAM changes.
- **Hand to owner:** `terraform plan` against production (state reads can expose secrets) · `terraform state show/pull`
  · `kubectl get secret` · cloud secret-manager reads · any production read beyond resource status.
- **Secret paths:** `*.tfstate`, `*.tfvars` holding secrets, cloud CLI credential directories in the home directory
  (AWS, Google Cloud, Azure), kubeconfig files.

## Constitution P-rule candidates

- P-MUST: Every change is planned on a PR and the plan is reviewed before apply; apply is a human action.
- P-MUST: Environments are isolated (separate accounts/projects and credentials).
- P-MUST: Remote state is encrypted, locked and access-controlled; never committed.
- P-MUST NOT: Create or change resources outside IaC except in a recorded emergency, then import or reconcile.
- P-MUST NOT: Run apply, destroy or state-mutating commands from an agent lane, in any environment.

## Release model

PR with plan → review → merge → human-approved apply to dev → verify → same change promoted to production with a
fresh plan → human apply → post-apply checks. Destructive changes called out in the PR Notes with a rollback path.
