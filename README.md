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

See [the integration plan](docs/STARLING_INTEGRATION_PLAN.md), [upstream audit](docs/UPSTREAM_AUDIT.md), and [Starling's own license and notices](upstream/starling/LICENSE).

## ZUNO direction

- Native Android gameplay and Vulkan/Rust rendering from the upstream runtime.
- ZUNO-branded launcher and setup flow.
- Phone-first touch controls and editable layouts.
- Worlds, profiles, resource packs, shader packs and supported Sunrise mods.
- Real device-aware performance settings and diagnostics.
- ZUNO-owned identity, account configuration, update channel and any optional services.

The existing React design prototype is only a UI reference; it is not the game engine or a ready APK.

## Licensing and distribution

Starling's current source includes the PolyForm Shield License 1.0.0 with Starling Additional Terms 1.0, alongside older MIT-licensed portions and third-party components with their own licenses. Keep the submodule at its pinned revision and preserve every license and notice.

The additional terms require, among other things, a public complete source for every released build from release day; free access and updates without ads, paid features, payment/sign-up gates or user-data sale; attribution to Starling; and ZUNO's own identity. The fork must not reuse Starling's sign-in, update, telemetry, or signing services unless its published policy permits it.

Minecraft is a trademark of Mojang Synergies AB. ZUNO Minecraft is unofficial and is not affiliated with or approved by Mojang or Microsoft. Players must provide their own legally obtained Minecraft: Java Edition files/account where required.

## Current engineering status

- [x] ZUNO repository bootstrapped.
- [x] Starling source pinned as a Git submodule.
- [x] Upstream license and build requirements audited.
- [x] Source integrity check added to GitHub Actions.
- [ ] ZUNO package name, icons and in-app identity.
- [ ] Replace or disable upstream-owned sign-in, update, news and mod-build services.
- [ ] Port the ZUNO UI into the native app.
- [ ] Build and test ARM64 on a real Android device.
- [ ] Publish a signed APK only after the source, license and device checks pass.

No APK or gameplay validation is claimed yet.
