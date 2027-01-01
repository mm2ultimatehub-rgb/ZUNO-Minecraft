# ZUNO service and identity migration

This file records the concrete upstream integrations found at the pinned Starling revision. It is a release gate, not a claim that the integrations have already been replaced.

## Android identity

| Item | Upstream value | ZUNO action |
|---|---|---|
| Application ID | `io.github.juanluci.starling` | Replace with a ZUNO-owned reverse-domain ID before packaging |
| App label | `Starling` | Replace with `ZUNO Minecraft` |
| Java package | `io.github.juanluci.starling` | Rename Java package and generated R namespace consistently |
| Version | `0.9.4`, code `19` | Start a ZUNO-owned version sequence |
| Launcher / game folders | Starling-specific folder names | Use a ZUNO-owned data directory; preserve import/migration for existing user data |
| Icons / visuals | Starling assets and StarlingVisuals | Replace app identity assets; do not redistribute assets without confirming their license |

The package ID and Java package are separate values: changing only the manifest package is insufficient because the manifest names Java components explicitly.

## Upstream services discovered

| Integration | Pinned source location | Current destination / behaviour | ZUNO release requirement |
|---|---|---|---|
| App updates | `crates/sunrise-client/src/starling_releases.rs` | Queries `starling-client/starling` and `JuanLuci/starling` GitHub releases; filters Starling APK names | Disable until a ZUNO-owned update feed and verified release assets exist |
| Native mod build server | `crates/sunrise-client/src/starling_releases.rs`, `packaging/android/build-server.txt` | `starling-compile.starling-client.workers.dev` | Disable or replace with a separately reviewed ZUNO-owned service; never send source to it by default |
| Launcher notices | `crates/sunrise-client/src/ha_launcher/notices.rs` | `starling.vasys.ru/notices.json` and Starling GitHub Pages | Disable until ZUNO has its own notice feed |
| Microsoft account flow | `crates/sunrise-client/src/ha_launcher/account.rs`, `crates/sunrise-client/src/accounts.rs`, `crates/starling-account` | Uses Starling's approved Microsoft OAuth application configuration | Do not reuse Starling's app identity. Configure a ZUNO-owned, properly registered OAuth client; never ship a private secret in the APK |
| Telemetry / play ping | `crates/sunrise-addresses/src/lib.rs`, `crates/sunrise-telemetry` | Sunrise telemetry endpoint; source describes opt-in telemetry and a play ping | Disable by default until ZUNO publishes its own privacy policy and endpoint; no user data sale or trading |
| Mod registry / SDK | `crates/sunrise-addresses/src/lib.rs` | Sunrise mod registry and SDK release endpoints | Review protocol, licensing and compatibility; do not imply these are ZUNO services |
| Minecraft game files | `crates/starling-account/src/files.rs` and account flow | Official Minecraft/Mojang metadata and asset sources | Keep official game-file acquisition; do not bundle proprietary game files in the APK or repository |

## Safe order of work

1. Keep the upstream engine pinned and preserve all upstream notices.
2. Create a ZUNO patch series with narrowly scoped changes to identity, package namespace and data-folder naming.
3. Remove Starling release polling and update prompts from the ZUNO build until a ZUNO feed exists.
4. Disable Starling notices and mod-build server integration until ZUNO-owned replacements are deployed and audited.
5. Replace OAuth application configuration only with a legitimate ZUNO registration. Keep client secrets server-side where applicable.
6. Make telemetry opt-in, transparent and ZUNO-controlled, or compile it out.
7. Re-run upstream tests, Android build, install/upgrade tests and real-device gameplay checks.
8. Publish full corresponding source and notices with every release as required by Starling's additional terms.

## Do not do

- Do not point the ZUNO updater at Starling releases or rename Starling APKs as ZUNO APKs.
- Do not silently reuse Starling's Microsoft OAuth application registration.
- Do not upload user-created mod source or account data to the Starling mod-build service.
- Do not claim an APK, gameplay, login, update or performance feature works until it has been built and tested.
