# ZUNO Minecraft — Starling integration plan

## Architecture
Starling/Sunrise remains the native Android game runtime. ZUNO branding and integration are applied in CI to a disposable submodule checkout; the upstream submodule stays pinned and its licenses/notices remain intact. The React prototype is not the game runtime. Minecraft game files are not bundled.

## Pinned engine and toolchain
- Repository: https://github.com/starling-client/starling
- Commit: f1a187f08476fd77fd866b426e273d811cc119e7 (release line 0.9.4).
- Rust 1.99.1 with rust-src and aarch64-linux-android; cargo-ndk 3.5.4; JDK 25; Python 3.12; Android platform 36; build-tools 35.0.0; NDK 28.2.13676358.

## Phase status
### Native source baseline — complete
- Exact upstream commit pinned as a Git submodule; integrity CI checks the pointer and notices.

### ZUNO identity and service separation — test-build baseline complete
- Android package, app label, Java bridge/JNI namespace, icon, launcher wording and selected translations are rebranded.
- Starling updater, notices, Discord link and default mod-build server are disabled.
- Android telemetry uploads are disabled.
- Microsoft sign-in needs a ZUNO-owned public-client ID and separate Minecraft-service authorization. No Starling OAuth ID is reused.

### Native launcher refinement — in progress
- Apply the ZUNO dark aqua palette consistently across navigation, cards, dialogs, settings and touch controls.
- Use bundled Pixelify Sans only for a fixed Latin brand tag, keep the core UI's multilingual text face, quantize icons to crisp pixel silhouettes and add a native voxel block preview on the Play screen.
- Review each real screen at phone resolution; fix clipping, contrast, touch targets, keyboard and Android back behaviour.
- Keep reduced-motion support and avoid mock performance values.
- Do not claim a finished redesign based only on a theme default or text replacement.

### ARM64 build and device validation — build proven, device pending
- CI compiles ARM64, checks Android package metadata and verifies the APK signature.
- Artifact is test-signed with an ephemeral debug key, not a persistent production key.
- Follow docs/DEVICE_TEST_PLAN.md for install, login, worlds, touch, graphics, performance and crash recovery.

### Release — not ready
- Configure a persistent ZUNO signing key in private GitHub Actions secrets.
- Publish complete corresponding source and notices with every release.
- Keep the fork free and comply with Starling's additional terms.

The zuno/native-ui-rebrand branch has a successful ARM64 test APK and a verified native pixel-art/voxel UI foundation. Physical-device gameplay, world-save and touch-control validation remain pending.