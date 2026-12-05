# Playbook — Library / SDK

**Applies when** other code imports it: shared packages, client SDKs for an API, plugins, framework extensions.
No runtime surface of its own — post-deploy checks don't apply; consumers are the integration test.

## Decision areas

### 1. Language targets and supported versions
- **Weigh:** who consumes it, the oldest runtime/language version you'll support, module formats (e.g. ESM/CJS), platform targets (browser, server, edge, mobile).
- **Ask:** Who are the consumers? What versions do they run? Public or internal?
- **Red flags:** supporting versions that are past end-of-life; dual module formats configured incorrectly.

### 2. Public API design
- **Weigh:** small surface, clear naming, error model (exceptions vs result types), async model, extensibility without breaking changes.
- **Ask:** What are the three things a consumer must be able to do on day one?
- **Red flags:** exporting internals; leaking dependency types through the public API.

### 3. Dependencies
- **Weigh:** every runtime dependency becomes the consumer's dependency — size, license, security, version conflicts.
- **Red flags:** heavy dependencies for small helpers; licenses incompatible with consumers'; peer dependencies with too-tight ranges.

### 4. Build and packaging
- **Categories:** language-native build tools · bundlers for libraries · type declaration generation.
- **Red flags:** published package containing tests, secrets or source maps with private paths; missing type definitions.

### 5. Versioning and changelog
- **Categories:** semantic versioning with conventional commits or changesets · calendar versioning (rare for libraries).
- **Ask:** Who decides a release, and how often?
- **Red flags:** breaking changes in a minor release; no changelog.

### 6. Documentation
- **Categories:** generated API reference from doc comments · guide site · runnable examples in the repo.
- **Red flags:** examples that aren't tested and drift from the API.

### 7. Generated SDKs (if wrapping an API)
- **Weigh:** codegen from OpenAPI/proto vs hand-written; regeneration workflow; how breaking API changes propagate.

### 8. License and governance (public libraries)
- **Ask:** Open source? Which license? Contribution policy, security disclosure policy?

## Test layers

unit (the public API, table-driven over edge cases) · integration (against real dependencies or a recorded API) ·
compatibility matrix (supported runtime versions and platforms) · package tests (install the built artifact into a
scratch project and import it) · type tests (for typed languages) · doc/example tests.

## Walking skeleton

Scaffolded with the ecosystem's standard library template: one public function with doc comment and example · unit
test and one example test passing · build produces the package artifact · a scratch consumer project installs the
built artifact locally and calls the function in CI · lint, format, type-check · changelog file and version source
in place · README with install and quick start.

## CI essentials

Lint · type-check · unit on the version/platform matrix · package build · install-the-artifact smoke test · API
surface/breaking-change check against the last release where tooling exists · license scan of dependencies · on tag:
build release candidate for a human to publish.

## Guard additions (`guard.json`)

- **Never:** registry publish commands (`npm publish`, `pnpm publish`, `yarn npm publish`, `twine upload`,
  `poetry publish`, `cargo publish`, `gem push`, `mvn deploy`, `dotnet nuget push`) · `npm dist-tag` changes ·
  deprecating/unpublishing versions · pushing tags that trigger publish.
- **Secret paths:** `~/.npmrc`, `~/.pypirc`, `~/.cargo/credentials*`, `~/.gem/credentials`, `~/.m2/settings.xml`, `~/.nuget/`.

## Constitution P-rule candidates

- P-MUST: Semantic versioning; any breaking change to the public API is a major version with a changelog migration note.
- P-MUST: Every public symbol has a doc comment; every documented example is tested.
- P-MUST NOT: Add a runtime dependency without a Decisions entry (size, license, maintenance checked).
- P-MUST NOT: Publish from an agent lane; publishing is a human action from a tagged commit.

## Release model

Trunk-based. Changesets or conventional commits drive the next version → release PR updates version and changelog →
human merges and tags → CI builds, and a human (or a protected CI job a human triggers) publishes. Deprecate before
removing.
