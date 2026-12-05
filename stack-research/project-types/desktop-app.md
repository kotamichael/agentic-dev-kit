# Playbook — Desktop app

**Applies when** it's installed on a computer (macOS, Windows, Linux): windows and menus, file system access,
background processes, auto-update.

## Decision areas

### 1. Native vs cross-platform shell
- **Weigh:** platforms needed, app size and memory budget, need for native APIs (file system, tray, notifications, hardware), team skills, code sharing with a web app.
- **Ask:** Which operating systems? Does it share UI with an existing web app? Any size or memory limits?
- **Categories:** fully native per platform · web-tech shells with a bundled browser engine · web-tech shells using the system webview · cross-platform native UI toolkits. _Examples to research, not defaults: Electron, Tauri, Qt, .NET MAUI/WPF, SwiftUI/AppKit, Flutter desktop._
- **Red flags:** a bundled-browser shell for a tiny utility where size matters; system-webview differences untested across OSes.

### 2. Security model of the shell
- **Weigh:** isolation between UI and privileged code, IPC surface, content security policy, loading remote content.
- **Red flags:** enabling full system access in the renderer; loading remote URLs into a privileged context.

### 3. Local data and file access
- **Categories:** embedded databases · app-data directories per OS conventions · OS keychain for secrets.
- **Red flags:** writing into the install directory; storing tokens in plain files.

### 4. Packaging, code signing and notarization
- **Weigh:** signing certificates per OS, notarization requirements, installer formats (dmg/pkg, msi/msix, AppImage/deb/rpm/flatpak).
- **Red flags:** unsigned builds (blocked or warned by OSes); signing keys on one machine without backup.

### 5. Auto-update and distribution channels
- **Categories:** built-in updater frameworks with signed update feeds · app stores · package managers.
- **Red flags:** unsigned update feeds; no staged rollout or rollback.

### 6. Crash reporting, telemetry, accessibility
- **Ask:** Is telemetry acceptable? Default to opt-in. Record accessibility and keyboard-navigation targets.

## Test layers

unit (logic, IPC handlers) · component tests (UI) · integration (file system, local DB, IPC between processes) · e2e
(drive the packaged app) · OS matrix (each supported OS in CI) · manual (install, update and uninstall on each OS per release).

## Walking skeleton

Generated with the chosen framework's official template: app launches on each target OS · one window with one action
that reads/writes a local file in the correct app-data directory · one IPC call between UI and privileged side with
input validation · unit + one e2e test passing · CI produces unsigned dev builds for each OS (signed builds wait for
the owner to provide certificates via CI secrets) · update feed configured for a dev channel.

## CI essentials

Lint · unit · e2e on the OS matrix · package per OS · signing and notarization jobs (credentials owner-managed in CI
secrets) · draft release with artifacts for a human to publish.

## Guard additions (`guard.json`)

- **Never:** publishing releases or update feeds to production channels · store submissions · modifying signing identities.
- **Hand to owner:** reading signing certificates, notarization credentials or update-feed private keys.
- **Secret paths:** `*.p12`, `*.pfx`, `*.pem`, notarization API keys, update signing keys.

## Constitution P-rule candidates

- P-MUST: Privileged operations go through a narrow, validated IPC surface; the UI process has no direct system access.
- P-MUST: Every release is signed (and notarized where required); update feeds are signed.
- P-MUST NOT: Load remote content into a privileged context.
- P-MUST NOT: Publish releases or update feeds from an agent lane.

## Release model

Integration branch → dev-channel builds → QA on each OS → human publishes signed release to a beta channel → staged
rollout to stable → monitor crashes. Keep the previous version downloadable for rollback.
