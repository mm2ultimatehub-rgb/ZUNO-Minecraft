# ZUNO Minecraft — Starling integration plan

## Architecture

Use Starling/Sunrise as the native Android game runtime. Keep the ZUNO launcher and brand as a separate integration layer. Do not recreate gameplay in the React prototype or package Minecraft game JARs/assets into the APK.

The upstream source is pinned as a Git submodule at `upstream/starling`. This keeps its original history, license files and third-party notices intact while making the exact engine revision reproducible.

## Pinned upstream snapshot

- Repository: https://github.com/starling-client/starling
- Branch: `starling`
- Commit: `f1a187f08476fd77fd866b426e273d811cc119e7`
- Commit date: 2026-12-30
- Upstream release line shown in the Android build script: `0.9.4`
- Submodule pointer: `upstream/starling`

Do not silently follow the moving branch. An upstream update must be reviewed, its license re-read, and the pinned commit changed in a dedicated commit.

## Verified build requirements

At the pinned revision, the upstream README/build workflow specifies:

- Rust toolchain: `1.99.1`, plus `rust-src` and the Android target.
- ARM64 target: `aarch64-linux-android`.
- `cargo-ndk` 3.5.4.
- JDK 25.
- Python 3.12 (3.10+ is stated by the README).
- Android platform 36, build-tools 35.0.0, NDK 28.2.13676358.
- Upstream build entry point: `python packaging/android/build_apk.py`.

The upstream APK contains the native runtime and Android launcher components, not Minecraft game files. First-run preparation uses the player's own legally obtained game files/account. Never commit prepared game resources, game JARs, assets, or private credentials.

## Implementation phases

### 1. Native source baseline — completed

- Pin Starling at an exact commit using a Git submodule.
- Keep the upstream `LICENSE`, Required Notice, `THIRD_PARTY_NOTICES.md`, import notices and per-component licenses available.
- Add a CI check that rejects a missing or drifted submodule revision.

### 2. ZUNO identity and service separation — required before APK builds

The pinned upstream build script currently identifies its package as `io.github.juanluci.starling`, labels it `Starling`, and carries its own version values. A ZUNO build must use a ZUNO-owned application ID, app label, icon set, versioning and signing key.

The Starling Additional Terms also say a fork must not use Starling's sign-in, update, telemetry or signing services unless the published policy permits it. Before enabling these functions:

- Audit every external endpoint and credential in the Android app, launcher, update flow, news and native-mod build flow.
- Disable upstream-owned services or replace them with ZUNO-owned services.
- Use a properly configured, ZUNO-owned account integration; never embed a private client secret in the APK.
- Keep network features off until their replacement is implemented and tested.
- Keep ZUNO's signing key in private GitHub Actions secrets, never in source or artifacts.

Do not build or distribute the unmodified upstream app and call it ZUNO.

### 3. ZUNO native shell

- Port the approved ZUNO design into the Android launcher/native app shell.
- Implement home, profiles, version/runtime status, worlds, packs, settings, diagnostics and setup.
- Keep gameplay, world simulation, rendering, input and save handling in Starling/Sunrise.
- Treat the React prototype strictly as a design reference, not as an Android runtime.

### 4. ARM64 build and device validation

- Reproduce the pinned upstream build first in a controlled development environment.
- Apply and review the ZUNO identity/service changes.
- Build ARM64 APK with a ZUNO-owned signing key.
- Verify installation, first-run game-file preparation, account/offline flow, touch controls, world creation/loading/saving, packs and multiplayer.
- Measure real frame pacing, memory, temperature and startup time on target devices. Do not display mock FPS/RAM/GPU values as real telemetry.

### 5. Release

- Publish the exact complete source and notices alongside every build, from release day.
- Keep the fork and products shipped with it free, with no ads, paid features, access gates or data monetization, as required by the upstream terms.
- Identify the project as unofficial and based on Starling; use ZUNO's own identity and services.

## Build status

The source submodule is connected and integrity-checked. APK compilation is intentionally not enabled yet because the upstream source still contains Starling identity/service integrations that must be separated before a compliant ZUNO build is produced.
