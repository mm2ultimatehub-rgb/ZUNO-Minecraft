# ZUNO Minecraft — Starling integration plan

## Architecture decision

Use Starling as the native Android game/runtime foundation. Keep the ZUNO launcher and product identity as a separate presentation/integration layer. Do not attempt to recreate gameplay in the existing React prototype or package a Minecraft game jar/assets into the APK.

## Upstream facts to preserve

- Starling runs Minecraft: Java Edition natively on Android and is built on Sunrise/Rust.
- Its Android build uses Rust, the Android NDK/SDK, cargo-ndk, JDK 25 and Python.
- The upstream build entry point documented by Starling is `python packaging/android/build_apk.py`.
- The APK does not bundle Minecraft game files; first-run preparation uses the player's own legally obtained game files/account.
- Starling supports touch controls, profiles, worlds, resource packs, shader packs, Sunrise-format mods and device-aware performance settings. Java `.jar` mods are not directly supported by Starling's documented mod format.

## Integration sequence

### Phase 0 — repository and legal baseline
- Keep this repository's own identity and document Starling as upstream.
- Pin the exact upstream commit before importing code.
- Preserve Starling's LICENSE, Required Notice, additional terms, import notices and all dependency licenses.
- Check every component's license; do not assume all files share one license.

### Phase 1 — native runtime baseline
- Import only source that may be redistributed under the applicable terms.
- Reproduce the upstream ARM64 Android build before changing behavior.
- Add CI that records toolchain versions and build artifacts.
- Keep upstream changes isolated so they can be rebased and audited.

### Phase 2 — ZUNO shell
- Port the approved ZUNO visual prototype into the native app shell.
- Add ZUNO home, profiles, version/runtime status, worlds, packs, settings and diagnostics.
- Keep all gameplay, world simulation, rendering and save handling in Starling/Sunrise.

### Phase 3 — device validation
- Verify install, first launch, game-file preparation, sign-in/offline flow, touch controls, world creation/loading/saving, packs and multiplayer.
- Measure frame pacing, memory, temperature and startup time on target Android devices.
- Do not show mock FPS/RAM/GPU values as real telemetry.

### Phase 4 — release
- Publish complete source and notices alongside each release.
- Keep the fork and its launcher/update/download experience free, without ads, paid features, gated access or user-data monetization, as required by the upstream additional terms.
- Use ZUNO's own branding and services; clearly state that the project is unofficial and based on Starling.

## Important boundary

The existing React UI prototype is not the Minecraft runtime and is not an APK. It can be reused as a design reference, but native integration and device testing are separate engineering tasks.
