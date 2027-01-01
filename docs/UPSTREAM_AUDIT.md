# Upstream audit — Starling

Audit snapshot: 2027-01-01

## Source reference

- Upstream: https://github.com/starling-client/starling
- Branch: `starling`
- Commit: `f1a187f08476fd77fd866b426e273d811cc119e7`
- Commit date: 2026-12-30
- Submodule path: `upstream/starling`

The root-level `UPSTREAM_COMMIT` file is the machine-readable pin. `scripts/verify-upstream.sh` checks that the checked-out submodule matches it.

## License findings

At this revision, Starling's `LICENSE` combines PolyForm Shield 1.0.0 and Starling Additional Terms 1.0. The terms allow forks only while the stated conditions remain met. In practical terms for ZUNO:

1. Complete source for every released build must be publicly available, free and without sign-up from release day.
2. The fork, builds, updates and features must remain free; no ads, paid features, sponsor/paid placement, shops, gated early access or user-data sale/trading.
3. ZUNO must say it is based on Starling and link to the upstream repository.
4. ZUNO must use its own name and icon, and must not use Starling's sign-in, update, telemetry or signing services unless the published policy permits it.
5. Keep the Required Notice, full license terms, import notices and the separate licenses of older code and dependencies.

Older code and imported third-party code may have different licenses. Do not assume every file in the submodule has the same license. Review the exact file/license before copying code out of the submodule.

## Build facts

The pinned upstream build uses Rust 1.99.1, JDK 25, Python 3.12, Android platform 36, build-tools 35.0.0, NDK 28.2.13676358, and cargo-ndk 3.5.4. The ARM64 Rust target is `aarch64-linux-android`.

The upstream build script currently declares application ID `io.github.juanluci.starling`, app label `Starling`, version name `0.9.4`, and version code `19`. These are upstream values, not ZUNO settings.

The APK does not bundle Minecraft game files. Players prepare files from their own legally obtained Minecraft: Java Edition copy. Do not add game JARs, textures, sounds, prepared resources or account tokens to this repository.

## Release gate

A ZUNO APK must not be produced from the unmodified upstream configuration. First audit and replace/disable upstream-owned identity, sign-in, update, news, telemetry and mod-build services; then add ZUNO branding and a ZUNO-controlled signing flow. Build and device validation must be recorded separately.
