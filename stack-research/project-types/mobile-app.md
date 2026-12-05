# Playbook — Mobile app

**Applies when** it's installed on phones or tablets and distributed through app stores (or enterprise distribution).
Usually paired with [api-service](api-service.md).

## Decision areas

### 1. Native vs cross-platform
- **Weigh:** platforms needed (iOS, Android, tablets), team skills, need for platform-specific APIs (camera, Bluetooth, background work, widgets), performance and look-and-feel expectations, code sharing with web.
- **Ask:** Both iOS and Android at launch? Any hardware features? Does the team know a mobile stack already?
- **Categories:** fully native per platform · cross-platform UI frameworks · shared business logic with native UI · web wrapped as an app (PWA/web view). _Examples to research, not defaults: Swift/SwiftUI + Kotlin/Jetpack Compose, React Native (with Expo), Flutter, Kotlin Multiplatform._
- **Red flags:** a web-view wrapper for an app that needs native performance; a framework without support for a required native API.

### 2. Navigation, state and offline data
- **Ask:** Must it work offline? Does data sync between devices?
- **Categories:** local databases · sync engines · cache-first data layers.
- **Red flags:** offline added late; conflict resolution undefined for multi-device edits.

### 3. Backend, auth and push notifications
- **Categories:** custom API · backend-as-a-service · identity providers with mobile SDKs · platform push services via a provider.
- **Red flags:** API keys with write access embedded in the app binary (binaries can be decompiled).

### 4. Build, signing and distribution
- **Weigh:** signing certificates and profiles management, cloud builds vs local, internal test tracks, over-the-air update policy.
- **Categories:** platform-native build tools · cloud build services · fastlane-style automation · OTA update services (within store rules).
- **Red flags:** signing keys on one laptop with no backup; OTA updates that change native behavior against store policy.

### 5. Minimum OS versions and devices
- **Ask:** Which users and devices? Record minimum iOS/Android versions and the test device list.

### 6. Store requirements and privacy
- **Weigh:** store review guidelines, privacy labels/data safety forms, permissions rationale, account deletion requirements, in-app purchase rules.
- **Red flags:** collecting data not declared in store privacy forms; requesting permissions at launch without context.

### 7. Crash reporting, analytics, feature flags
- **Categories:** crash reporters with symbolication · privacy-respecting analytics · remote config/flags.

### 8. Accessibility and localization
- Record targets (dynamic type, screen readers, contrast) and supported locales.

## Test layers

unit (view models, logic) · component/widget/snapshot tests · integration (local DB, API against a fake server) ·
UI/e2e on simulators/emulators · device testing (a small real-device set or a device cloud) · manual (internal test
track build before each store submission).

## Walking skeleton

Created with the framework's official project generator: launches on both target simulators · one screen loads data
from the real dev API and shows it · one action writes · auth flow if in scope · crash reporting wired to a dev
project · unit + one UI test passing · CI produces signed internal-test builds for each platform (signing secrets in
CI's secret store, set up by the owner) · app icon/name placeholders · README documents simulator setup.

## CI essentials

Lint · unit · UI tests on simulator/emulator · build for each platform · upload to internal test track (owner-approved
credentials in CI only) · dependency and license scan.

## Guard additions (`guard.json`)

- **Never:** store submission/release commands (e.g. `fastlane deliver`/`supply`/`pilot` to production tracks,
  `xcrun altool --upload-app`, store API promote calls) · OTA update publish to production channels · modifying signing certificates.
- **Hand to owner:** reading signing keystores, provisioning profiles or store API keys · production crash reports containing user data.
- **Secret paths:** `*.keystore`, `*.jks`, `*.p12`, `*.mobileprovision`, store API key JSON files, `google-services.json`/`GoogleService-Info.plist` for prod.

## Constitution P-rule candidates

- P-MUST: Every permission request has a user-facing reason and is requested in context.
- P-MUST: Data collection matches the store privacy declarations; a change updates them in the same release.
- P-MUST NOT: Embed secrets or write-capable keys in the app binary.
- P-MUST NOT: Submit to stores or publish OTA updates from an agent lane.

## Release model

Integration branch → internal test track build → QA on devices → human submits to store review → staged rollout with
crash monitoring → full rollout. Server/API changes stay backward compatible with the oldest supported app version
(apps update slowly).
