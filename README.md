# ZUNO Minecraft

ZUNO Minecraft is an Android-first, community-built Minecraft: Java Edition client project based on the open-source Starling project.

## Project direction

The goal is to combine Starling's native Android game runtime with an original ZUNO identity and launcher experience:

- Native Android gameplay and rendering, not a web game.
- ZUNO launcher UI, profiles, settings and onboarding.
- Touch controls that can be edited and tuned for phones.
- World, resource-pack, shader and supported mod management.
- Device-aware graphics and performance settings.
- Clear diagnostics and reliable update/build workflows.

## Upstream

- Starling: https://github.com/starling-client/starling
- Upstream branch: `starling`

ZUNO Minecraft is unofficial and is not affiliated with Mojang or Microsoft. Minecraft is a trademark of Mojang Synergies AB. Players must provide their own legally obtained Minecraft: Java Edition account/files where required.

## Licensing and distribution

This project must follow the exact Starling license and additional terms for every upstream-derived component. In particular, any distributed fork must remain publicly available, free of charge, without ads, paid features, sign-up gates or sale/trading of user data; each release must have its complete source available from release day. The app must identify itself as based on Starling and link to the upstream repository. ZUNO must use its own name, logo, signing, sign-in, update and telemetry services.

See the upstream [LICENSE](https://github.com/starling-client/starling/blob/starling/LICENSE), [LICENSING FAQ](https://github.com/starling-client/starling/blob/starling/LICENSING.md), and [README](https://github.com/starling-client/starling/blob/starling/README.md). Preserve all upstream notices and third-party licenses when integrating source.

## Current status

This repository is being bootstrapped. The initial UI prototype is separate from the native Starling runtime; gameplay, downloads and performance must not be described as implemented until integrated and tested on a device.

## Planned milestones

1. Verify upstream revision, license and build requirements.
2. Bring in the permitted Starling source with complete notices and provenance.
3. Establish reproducible Android ARM64 builds and CI.
4. Integrate the ZUNO launcher and visual system without replacing the game runtime.
5. Validate first-run setup, account flow, worlds, touch input and performance on real devices.
