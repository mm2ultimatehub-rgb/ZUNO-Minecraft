# ZUNO Minecraft

ZUNO Minecraft is an Android-first Minecraft: Java Edition client project based on the native Starling/Sunrise runtime.

## Source and setup
- Native engine: upstream Starling submodule at upstream/starling, pinned to f1a187f08476fd77fd866b426e273d811cc119e7.
- Clone with: git clone --recurse-submodules https://github.com/mm2ultimatehub-rgb/ZUNO-Minecraft.git
- Read docs/STARLING_INTEGRATION_PLAN.md, docs/SERVICE_MIGRATION.md and docs/DEVICE_TEST_PLAN.md.

## ZUNO direction
- Native Android gameplay and Vulkan/Rust rendering.
- ZUNO Android package, launcher identity, adaptive icon and dark aqua theme.
- Pixel-art icon rasterization, Pixelify Sans on the fixed Latin brand tag, with multilingual Geist text retained elsewhere, a block-stepped Z mark and a voxel-style home preview.
- Phone-first touch controls, worlds, profiles, resource packs, shaders and supported Sunrise mods.
- Starling updater, notices, Discord link, default mod-build endpoint and Android telemetry uploads are isolated/disabled.
- Existing Starling worlds are preserved when the shared folder migration cannot be completed.

The React prototype is a design reference only; it is not the game engine or a ready APK. Minecraft game files are not bundled; players must provide their own legally obtained game files/account where required.

## ARM64 test APK
GitHub Actions builds the ARM64 test APK and verifies package metadata and APK signature. The test artifact uses an automatically generated debug key, not a production key. Each run may have a different key; uninstall an older CI build if Android reports a signature mismatch.

To configure Microsoft sign-in, add the public ZUNO OAuth application ID as the GitHub Actions repository variable ZUNO_MSA_CLIENT_ID. It is a public identifier, not a secret. Do not embed a private client secret in the APK. Minecraft service approval remains a separate requirement. Without this variable, sign-in is unavailable.

The zuno/native-ui-rebrand branch contains a successful ARM64 test build and the first native pixel-art/voxel UI pass. Physical-phone gameplay and save validation are still pending.

## Licensing
Starling includes PolyForm Shield 1.0.0 with Starling Additional Terms 1.0, alongside other component licenses. Preserve all notices and attribution. The additional terms require complete corresponding source to be public from release day and prohibit ads, paid features/access gates and user-data sale. ZUNO is unofficial and is not affiliated with Mojang or Microsoft.

## Status
- [x] Pinned native engine and source-integrity CI.
- [x] ZUNO Android identity, Java/JNI namespace, icon and launcher branding patch.
- [x] Upstream updater, notices, community link and default mod-build endpoint isolated.
- [x] Android telemetry uploads disabled.
- [x] ARM64 test APK compiled and package/signature verified in CI.
- [x] First native pixel-art icons, block-stepped Z mark and voxel home preview added to the source patch.
- [ ] Configure ZUNO Microsoft OAuth and verify Minecraft service authorization.
- [ ] Finish and review all launcher screens on a physical phone.
- [ ] Validate install, gameplay, world saves, touch controls and performance.
- [ ] Configure persistent production signing and publish complete corresponding source.

No physical-device gameplay validation is claimed yet.