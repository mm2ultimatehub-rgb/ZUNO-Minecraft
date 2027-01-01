# ZUNO Minecraft

ZUNO Minecraft is an Android-first Minecraft: Java Edition client project based on the native Starling/Sunrise runtime.

## Native engine source

The upstream engine is connected as a Git submodule:

- Path: `upstream/starling`
- Repository: https://github.com/starling-client/starling
- Branch: `starling`
- Pinned commit: `f1a187f08476fd77fd866b426e273d811cc119e7`
- Upstream release line at this snapshot: `0.9.4`

Clone with the complete engine source:

```sh
git clone --recurse-submodules https://github.com/mm2ultimatehub-rgb/ZUNO-Minecraft.git
```

For an existing clone:

```sh
git submodule update --init --recursive
```

See [the integration plan](docs/STARLING_INTEGRATION_PLAN.md), [upstream audit](docs/UPSTREAM_AUDIT.md), and [service/identity migration](docs/SERVICE_MIGRATION.md).

## ZUNO direction

- Native Android gameplay and Vulkan/Rust rendering from the upstream runtime.
- ZUNO-owned Android package, launcher identity, custom adaptive icon and setup flow.
- Phone-first touch controls and editable layouts.
- Worlds, profiles, resource packs, shader packs and supported Sunrise mods.
- Real device-aware performance settings and diagnostics.
- ZUNO-owned sign-in and release channels; Starling-owned updater, notices, Discord and mod-build services are isolated.
- Existing shared worlds in the old `Starling` folder are migrated to `ZUNO Minecraft` when Android grants access; if Android refuses the rename, the old folder remains in use.

The existing React design prototype is only a UI reference; it is not the game engine or a ready APK.

## Prepare the engine source

```sh
bash scripts/verify-upstream.sh
python3 scripts/apply-zuno-identity.py --source upstream/starling
python3 scripts/finish-zuno-service-isolation.py --source upstream/starling
python3 scripts/verify-zuno-source.py --source upstream/starling
```

The patcher modifies only the disposable checked-out submodule workspace. It does not rewrite the pinned upstream commit. GitHub Actions checks these transformations automatically.

Android launcher labels and bundled translations are rebranded for ZUNO. The original Starling attribution remains in the credits. The upstream Sunrise telemetry upload is forcibly disabled on Android; performance reports remain local.

The ARM64 test build workflow uses the upstream pinned Android toolchain and signs its test APK with an automatically generated debug key. It is a test build, not a production signing key release.

Microsoft sign-in requires a ZUNO-owned public-client registration. The public client ID is passed at compile time through `ZUNO_MSA_CLIENT_ID`; do not reuse Starling's OAuth application. See [the migration document](docs/SERVICE_MIGRATION.md).

## Licensing and distribution

Starling's current source includes the PolyForm Shield License 1.0.0 with Starling Additional Terms 1.0, alongside older MIT-licensed portions and third-party components with their own licenses. Keep the submodule at its pinned revision and preserve every license and notice.

The additional terms require, among other things, a public complete source for every released build from release day; free access and updates without ads, paid features, payment/sign-up gates or user-data sale; attribution to Starling; and ZUNO's own identity. The fork must not reuse Starling's sign-in, update, telemetry, or signing services unless its published policy permits it.

Minecraft is a trademark of Mojang Synergies AB. ZUNO Minecraft is unofficial and is not affiliated with or approved by Mojang or Microsoft. Players must provide their own legally obtained Minecraft: Java Edition files/account where required.

## Current engineering status

- [x] ZUNO repository bootstrapped.
- [x] Starling source pinned as a Git submodule.
- [x] Upstream license and build requirements audited.
- [x] CI source-integrity check added.
- [x] ZUNO Android identity and Java/JNI namespace patch defined.
- [x] ZUNO adaptive launcher icon and legacy shared-world folder migration added.
- [x] Starling updater, notices, Discord link and default mod-build endpoint isolated.
- [x] Native launcher labels and bundled language values rebranded with original attribution retained.
- [x] Android telemetry uploads forcibly disabled.
- [x] ARM64 test APK build workflow added.
- [ ] Microsoft OAuth registration and Minecraft service approval.
- [ ] Complete ZUNO launcher visual redesign.
- [ ] Full Rust/Android APK build and signature verification.
- [ ] Physical-device gameplay and save tests.
- [ ] Production signing key and public corresponding source publication.

No physical-device gameplay validation is claimed yet.
