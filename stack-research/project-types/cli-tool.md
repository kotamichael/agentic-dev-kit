# Playbook — CLI tool

**Applies when** it runs from a terminal or a script: developer tools, admin utilities, automation, build helpers.
Often paired with [library-sdk](library-sdk.md) when the core logic should be reusable.

## Decision areas

### 1. Language and distribution form
- **Weigh:** startup time, single-binary distribution vs requiring a runtime, cross-platform support (macOS, Linux, Windows, ARM), the users' existing toolchain.
- **Ask:** Who runs it — developers who already have a runtime installed, or anyone? Which operating systems?
- **Categories:** compiled single-binary languages · scripting languages packaged with a runtime · shell scripts (only for small, POSIX-only tools). _Examples to research, not defaults: Go, Rust, TypeScript/Node (bundled), Python._
- **Red flags:** requiring a specific runtime version on users' machines without saying so; Windows ignored when users need it.

### 2. Argument parsing and UX framework
- **Weigh:** subcommands, help generation, shell completion, config file support, env var overrides.
- **Categories:** declarative argument-parser libraries · full CLI frameworks with completion and config layering.
- **Red flags:** hand-parsed `argv`; flags that silently change meaning between versions.

### 3. Output contract
- **Weigh:** human-readable output vs machine-readable (JSON), stable exit codes, stdout for data / stderr for messages, color only on a TTY, `NO_COLOR`.
- **Ask:** Will other scripts parse its output?
- **Red flags:** progress messages on stdout mixed with data; exit code 0 on failure.

### 4. Configuration and credentials
- **Categories:** XDG config directories · OS keychain integration · env vars · config files with precedence rules.
- **Red flags:** tokens stored in plain-text config without file permissions; secrets accepted as flags (they land in shell history).

### 5. Packaging and distribution
- **Weigh:** reach and update experience.
- **Categories:** OS package managers (Homebrew, apt, winget, Scoop) · language registries · GitHub Releases with checksums · container images · install scripts (with signature/checksum).
- **Red flags:** `curl | sh` without checksums; no way to tell users what version they run (`--version`).

### 6. Self-update and telemetry
- **Ask:** Should it check for updates? Is any usage telemetry acceptable to users? Default: no telemetry without opt-in.

### 7. Destructive operations
- If the tool deletes, overwrites or calls paid APIs: dry-run mode, confirmation prompts, `--yes` for scripts.

## Test layers

unit (parsing, core logic) · integration (filesystem, network to local fakes, subprocess) · e2e / golden-file tests
(run the built binary with args, compare stdout/stderr/exit code to fixtures) · cross-platform matrix in CI ·
manual (install from the real distribution channel once per release).

## Walking skeleton

Scaffolded with the chosen CLI framework: `tool --version`, `tool --help`, and one real subcommand that reads input
and writes output · config file + env var precedence working for one setting · JSON output flag on the subcommand ·
correct exit codes (0 ok, non-zero with stderr message on error) · unit + one golden-file e2e test passing · built
artifact for each target OS from CI · install instructions in the README tested once.

## CI essentials

Lint · unit · golden-file e2e on the OS matrix · build release artifacts per OS/arch · checksum generation ·
(on tag) a draft release prepared for a human to publish.

## Guard additions (`guard.json`)

- **Never:** publishing (`npm publish`, `cargo publish`, `twine upload`, `goreleaser release` without `--snapshot`,
  `gh release create`/`upload` for non-drafts) · pushing tap/bucket formula updates · pushing container images to public registries.
- **Hand to owner:** reading the tool's own credential/token store on the developer machine.
- **Secret paths:** registry tokens (`~/.npmrc`, `~/.pypirc`, `~/.cargo/credentials*`), the tool's config dir if it holds tokens.

## Constitution P-rule candidates

- P-MUST: Data goes to stdout, messages to stderr; exit codes are documented and stable.
- P-MUST: Destructive commands support `--dry-run` and require confirmation unless `--yes`.
- P-MUST NOT: Accept secrets as command-line flag values; read them from env, a file or a prompt.
- P-MUST NOT: Change existing flag behavior or output fields without a major version and a changelog entry.

## Release model

Semantic versioning; tag → CI builds and checksums artifacts → draft release → human publishes and updates package
manager formulas. Changelog entry per release.
