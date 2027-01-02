# ZUNO service and identity migration

This is the ZUNO-specific patch plan for the pinned Starling source. The engine remains an unmodified Git submodule; the patch set is applied in CI to a disposable checkout before build.

## Android and launcher identity

| Item | Upstream | ZUNO |
|---|---|---|
| Application ID | `io.github.juanluci.starling` | `com.mm2ultimatehub.zunominecraft` |
| App label | `Starling` | `ZUNO Minecraft` |
| Java package / JNI namespace | `io.github.juanluci.starling` | `com.mm2ultimatehub.zunominecraft` |
| Initial version | `0.9.4` (code 19) | `0.1.0` (code 1) |
| APK filename prefix | `starling` | `zuno-minecraft` |
| Launcher icon | Starling foreground mark | Custom ZUNO block-mark, dark teal background |
| Native window/menu labels | Starling | ZUNO Minecraft |
| Bundled translation values | Starling product wording | ZUNO wording; original Starling credit retained |

The patch changes the Android manifest component names, all 13 Java bridge package declarations, Rust JNI export names and the generated Android resource namespace together. The Rust launcher title and user-facing setup, exit, file-help and diagnostics labels are also rebranded. Internal translation keys and implementation identifiers remain unchanged.

The old Starling Discord button and URL are removed. The repository link opens the ZUNO Minecraft GitHub repository. Starling's old cached notices are hidden when the ZUNO notice source list is empty.

The shared storage folder becomes `ZUNO Minecraft`. When the new folder does not exist and the old `Starling` folder is present, the Android app renames the old folder before starting the game. If Android refuses the rename, it continues using the legacy folder rather than hiding the player's worlds.

## Upstream-owned services isolated

| Integration | Upstream source | ZUNO behaviour |
|---|---|---|
| App updates | `crates/sunrise-client/src/starling_releases.rs` | Starling release repositories are removed from the build's update source list. No ZUNO updater is enabled yet. |
| Native mod builds | `crates/sunrise-client-gameplay/src/game/starling/native_builds.rs` and `packaging/android/build-server.txt` | Starling's Worker URL and published-server feed are removed. Compilation fails closed unless a trusted HTTPS server is explicitly configured. |
| Launcher notices | `crates/sunrise-client/src/ha_launcher/notices.rs` | Starling notice sources are removed; ZUNO does not fetch or display cached Starling notices. |
| Microsoft account | `crates/starling-account/src/lib.rs` | Starling's Microsoft OAuth client ID is removed. Builds accept a ZUNO-owned public client ID through the compile-time `ZUNO_MSA_CLIENT_ID` variable. |
| Telemetry | `crates/sunrise-client/src/android.rs` and `crates/sunrise-client/src/telemetry.rs` | Android unconditionally sets `SUNRISE_TELEMETRY_URL=off` and disables Sunrise Discord integration. Performance reports remain local; the ZUNO build does not upload them. |
| Community links | `crates/sunrise-client/src/ha_launcher/platform.rs` and `launcher_pages.rs` | Starling Discord button and invite are removed; repository link points to ZUNO. |
| Mod registry / SDK | `crates/sunrise-addresses/src/lib.rs` | Official Sunrise ecosystem endpoints remain for compatibility; they are not represented as ZUNO-operated services and need a license/protocol review. |
| Minecraft files | `crates/starling-account/src/files.rs` | Official Minecraft metadata and asset sources remain; proprietary game files are not bundled in this repository or APK. |

## Microsoft login is not ready for public release

The old Starling client ID is not copied into ZUNO. The Android application needs a ZUNO-owned Microsoft public-client registration. Supply its public client ID as the build environment variable `ZUNO_MSA_CLIENT_ID`; it is an identifier, not a private client secret. The Minecraft services may separately refuse an app whose registration is not approved for the required game APIs. Until that is registered and verified, Microsoft sign-in is intentionally unavailable in the build rather than silently using Starling's identity.

## How CI prepares the engine

```sh
git clone --recurse-submodules https://github.com/mm2ultimatehub-rgb/ZUNO-Minecraft.git
bash scripts/verify-upstream.sh
python3 scripts/apply-zuno-identity.py --source upstream/starling
python3 scripts/finish-zuno-service-isolation.py --source upstream/starling
python3 scripts/verify-zuno-source.py --source upstream/starling
```

The patcher checks expected upstream text and file counts. If upstream changes in a way that invalidates a patch, it fails instead of applying broad substitutions. The source-preparation workflow verifies these transformations. The ARM64 workflow attempts a real Android package build using the pinned upstream toolchain; its artifact is debug-signed for testing, not a production release.

## Release gates

1. Microsoft public-client registration and successful Minecraft-service authorization.
2. Runtime check that no old Starling icon, app update, notice, OAuth or mod-build server remains in the user-facing ZUNO path.
3. Review of retained Sunrise registry/SDK endpoints and third-party code notices.
4. Full Rust tests and Android ARM64 release build.
5. Install, update, login, world creation, touch input, audio, graphics and save persistence tests on a physical Android device.
6. Publish the complete corresponding source and notices with each free release, as required by the upstream additional terms.

Do not distribute an APK until these checks pass.
