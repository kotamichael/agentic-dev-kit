# Playbook — Web app

**Applies when** people use the product in a browser: pages, forms, dashboards, admin tools, marketing sites with
dynamic parts. Usually paired with [api-service](api-service.md) unless the framework owns the backend too.

## Decision areas

### 1. Rendering model
- **Weigh:** SEO and first-load speed needs, how dynamic and personalized pages are, offline needs, hosting cost.
- **Ask:** Do pages need to be found by search engines? Is most content the same for everyone or per user? Must it work offline?
- **Categories:** client-rendered SPA · server-rendered (SSR) · static generation (SSG) · hybrid/islands · server-driven HTML (partial page updates).
- **Red flags:** picking an SPA for a content site that needs SEO; SSR for an internal tool behind a login with no SEO need, adding server cost for nothing.

### 2. Framework and language
- **Weigh:** fit to the rendering model, owner and team familiarity, ecosystem maturity, release cadence and breaking-change history, long-term backing.
- **Ask:** What languages does the team already know? Who maintains this in two years?
- **Categories:** component frameworks with meta-frameworks; server-side MVC frameworks with templating; static site generators. _Examples to research, not defaults: React/Next.js, Vue/Nuxt, Svelte/SvelteKit, Astro, Rails, Django, Laravel, Phoenix._
- **Red flags:** a framework in a major-version transition with unclear migration; a choice only the agent knows well.

### 3. Styling and design system
- **Weigh:** speed of building, consistency, accessibility of components out of the box, theming/dark mode, bundle size.
- **Ask:** Is there an existing brand or design system? Is a designer involved?
- **Categories:** utility CSS · CSS modules / scoped styles · CSS-in-JS · accessible headless component libraries · full component kits.
- **Red flags:** a component kit whose accessibility is unverified; two styling systems in one app.

### 4. Data fetching and client state
- **Weigh:** caching, optimistic updates, real-time needs, how much state is server state vs UI state.
- **Ask:** Does anything update live (chat, notifications, collaborative editing)?
- **Categories:** framework-native loaders/server actions · query/cache libraries · global stores · realtime (WebSockets, SSE, sync engines).
- **Red flags:** a global store holding server data that a cache library would manage; realtime added "just in case".

### 5. Authentication and authorization
- **Weigh:** login methods (email, SSO, social, passkeys), multi-tenant needs, roles, compliance, build vs buy cost.
- **Ask:** Who logs in, and how? Are there organizations/teams with roles? Any SSO requirement from customers?
- **Categories:** hosted identity providers · framework auth libraries · self-hosted identity servers.
- **Red flags:** hand-rolled password storage or session handling; authorization checked only in the UI.

### 6. Data store
Decide with [api-service](api-service.md) § Data store if there's a separate backend.

### 7. Hosting, environments and deploy previews
- **Weigh:** cost at expected traffic, preview deploys per PR, regions, vendor lock-in, how secrets are managed.
- **Ask:** Expected traffic? Budget? Any required cloud or region?
- **Categories:** frontend platforms with previews · containers on a PaaS · a major cloud's app service · static hosting + CDN.
- **Red flags:** no non-production environment; production deploys from a laptop.

### 8. End-to-end browser testing
- **Categories:** headless browser test runners with trace/screenshot capture. _Examples to research: Playwright, Cypress._
- **Red flags:** e2e tests as the only tests; e2e that depends on production data.

### 9. Accessibility target
- **Ask:** Is there a legal or contractual target (e.g. WCAG 2.2 AA)? Default to AA if unsure and record it.
- **Categories:** automated a11y checks in unit/e2e tests · lint rules · manual screen-reader passes.

### 10. Performance budget
- **Ask:** Who are the users and on what devices and networks?
- Record budgets (e.g. Core Web Vitals targets, JS bundle size) and how CI checks them.

### 11. Internationalization, analytics and privacy, SEO
- **Ask:** Which languages and locales? What must be measured? Which privacy rules apply (consent banners, data residency)?
- **Red flags:** analytics scripts collecting personal data without consent; i18n retrofitted after launch.

## Test layers

unit (components, utilities, server logic) · integration (server routes or actions against a real test database) ·
e2e (browser drives the real app) · accessibility checks (inside unit/e2e) · visual regression (optional) ·
post-deploy (smoke against preview or production URL; production is a run request if it needs auth or returns personal data).

## Walking skeleton

Generated with the framework's **official scaffolding tool** (not hand-rolled), then: one page that reads one record
from the real data store and renders it · one form that writes · auth wired if in scope (one protected page) · one
unit, one integration and one e2e test, all passing · lint, format and type-check passing · runs locally with one
documented command · deploys to a preview/dev environment from CI · `.env.example` with placeholders only.

## CI essentials

Install with lockfile · lint · type-check · unit · integration (service container) · build · e2e against the built
app · accessibility check · dependency audit · preview deploy per PR (if the host supports it). Production deploy is a
human-triggered or merge-triggered job, never an agent action.

## Guard additions (`guard.json`)

- **Never:** production deploy CLIs (e.g. `vercel --prod`, `netlify deploy --prod`, `fly deploy` against prod,
  `firebase deploy` on the prod project) · database migrations against production URLs · CDN purge on production.
- **Hand to owner:** reading production env vars from the hosting platform (`* env pull`, `* env ls --prod`) ·
  production logs with request bodies · analytics exports with personal data.
- **Secret paths:** `.env`, `.env.*` (except `.env.example`), platform CLI auth files in the home directory.

## Constitution P-rule candidates

- P-MUST: Authorization is enforced on the server for every data access; the UI only hides.
- P-MUST: Every user-facing change meets the recorded accessibility target; new components have an automated a11y check.
- P-MUST NOT: Ship a secret or private key in the client bundle; only variables explicitly marked public reach the browser.
- P-MUST NOT: Log request bodies, tokens or personal data.
- P-SHOULD: Stay within the performance budget; a regression is a finding.

## Release model

Merge to the integration branch → automatic deploy to dev/preview → post-deploy smoke → production deploy (on merge
to the production branch, or a human-approved promotion). Feature flags for risky changes; rollback = redeploy the
previous build. Database migrations backward compatible with the previous release (expand, migrate, contract).
