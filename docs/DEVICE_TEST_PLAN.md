# ZUNO Minecraft — physical-device validation

A successful CI build proves compilation, Android package metadata and APK signature verification. It does not prove Android can launch the app or that Minecraft gameplay works.

## Install
- Initial target: Android ARM64 phone (POCO X7 Pro). Record Android version, free storage and artifact SHA-256.
- Download the APK and SHA256SUMS.txt from the same Actions artifact and verify the hash.
- The current CI APK uses an automatically generated debug key. Uninstall an older CI test build before installing a new run if Android reports a signature mismatch. This is not a production signing key.

## First launch
- [ ] APK installs without parse/signature error.
- [ ] Android shows the ZUNO Minecraft label and icon.
- [ ] Launcher opens without immediate crash or black screen.
- [ ] Text, buttons and settings fit the phone display without clipping.
- [ ] Back navigation, keyboard and system navigation work.
- [ ] Storage/document access is requested only when needed.
- [ ] Existing Starling worlds remain accessible; failed folder migration must not hide legacy worlds.
- [ ] No Starling updater, notice feed or community link appears.

## Setup and gameplay
- [ ] Setup explains that players provide their own legally obtained Minecraft: Java Edition entitlement/files.
- [ ] Without ZUNO_MSA_CLIENT_ID, sign-in is clearly unavailable rather than showing a broken login.
- [ ] With a ZUNO-owned public client ID, Microsoft authentication returns to ZUNO and Minecraft services authorize the account.
- [ ] Official game files download and resume safely.
- [ ] Create, load and save a single-player world.
- [ ] Touch controls respond and can be edited.
- [ ] Pause, inventory, chat, keyboard, audio, orientation and background/resume work.
- [ ] Vulkan recovery and OpenGL ES fallback work.
- [ ] Resource packs, shaders and supported Sunrise .smod mods are tested separately.

## Performance
Record actual cold/warm startup time, frame pacing, peak memory, storage, device temperature after 15/30 minutes, battery drain and sanitized crash logs. Do not infer FPS/RAM/GPU values from CI.

## Release gate
Do not call the app playable or publish a production APK until install, setup, sign-in policy, world create/load/save, touch controls, background/resume and crash recovery pass on a physical device. Production also requires a persistent ZUNO signing key in GitHub Actions secrets and publication of the complete corresponding source.