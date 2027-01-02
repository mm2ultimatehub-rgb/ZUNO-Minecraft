#!/usr/bin/env python3
"""Verify the ZUNO Android source-preparation patch set."""
from pathlib import Path
import sys

ROOT = Path(sys.argv[sys.argv.index("--source") + 1]) if "--source" in sys.argv else Path("upstream/starling")
ROOT = ROOT.resolve()
errors = []

def require(path: str, needle: str, label: str) -> None:
    target = ROOT / path
    if not target.is_file() or needle not in target.read_text(encoding="utf-8"):
        errors.append(f"Missing {label}: {path}")

build = ROOT / "packaging/android/build_apk.py"
if not build.is_file():
    errors.append("Missing Android APK build entrypoint.")
else:
    data = build.read_text(encoding="utf-8")
    for needle, label in [
        ('APPLICATION_ID = "com.mm2ultimatehub.zunominecraft"', "ZUNO application ID"),
        ('LABEL = "ZUNO Minecraft"', "ZUNO app label"),
        ('VERSION_NAME = "0.1.0"', "ZUNO version name"),
        ('VERSION_CODE = 1', "ZUNO version code"),
        ('"--custom-package", "com.mm2ultimatehub.zunominecraft"', "ZUNO aapt2 namespace"),
        ('zuno-minecraft{kind}', "ZUNO APK filename"),
    ]:
        if needle not in data:
            errors.append(f"Missing {label} in build_apk.py.")

manifest = ROOT / "packaging/android/AndroidManifest.xml"
if not manifest.is_file():
    errors.append("Missing Android manifest.")
else:
    data = manifest.read_text(encoding="utf-8")
    if "io.github.juanluci.starling" in data:
        errors.append("Old Java package remains in AndroidManifest.xml.")
    if "com.mm2ultimatehub.zunominecraft.LauncherActivity" not in data:
        errors.append("Manifest does not point to the ZUNO LauncherActivity.")

java_dir = ROOT / "packaging/android/java/com/mm2ultimatehub/zunominecraft"
java_files = list(java_dir.glob("*.java"))
if len(java_files) != 13:
    errors.append(f"Expected 13 migrated Java bridge files, found {len(java_files)}.")
for path in java_files:
    data = path.read_text(encoding="utf-8")
    if "package com.mm2ultimatehub.zunominecraft;" not in data:
        errors.append(f"Wrong Java package declaration: {path.name}")
    if "io.github.juanluci.starling" in data:
        errors.append(f"Old Java namespace remains: {path.name}")

require("crates/sunrise-client/src/android_lib.rs",
        "Java_com_mm2ultimatehub_zunominecraft_StarlingActivity_onStorage",
        "ZUNO JNI bridge symbol")
require("crates/starling-account/src/lib.rs",
        'option_env!("ZUNO_MSA_CLIENT_ID")',
        "build-time ZUNO Microsoft OAuth client")
require("crates/sunrise-client/src/starling_releases.rs",
        "pub const REPOSITORIES: [&str; 0] = [];",
        "disabled Starling release polling")
require("crates/sunrise-client/src/starling_releases.rs",
        'pub const BUILD_SERVER_URL: &str = "";',
        "disabled Starling build-server discovery")
require("crates/sunrise-client/src/ha_launcher/notices.rs",
        "const SOURCES: [&str; 0] = [];",
        "disabled Starling notices")
require("crates/sunrise-client-gameplay/src/game/starling/native_builds.rs",
        'const BUILD_SERVER: &str = "";',
        "disabled Starling build-service fallback")
require("crates/sunrise-client-gameplay/src/game/starling/native_builds.rs",
        "Native mod compilation is disabled until ZUNO provides",
        "safe native-mod compilation guard")
require("crates/sunrise-client-gameplay/src/game/starling/update_offer.rs",
        "if releases::REPOSITORIES.is_empty()",
        "graceful empty update feed")
require("packaging/android/java/com/mm2ultimatehub/zunominecraft/StarlingActivity.java",
        '"Clear server"',
        "removed Starling default server action")

server_file = ROOT / "packaging/android/build-server.txt"
if not server_file.is_file() or server_file.read_text(encoding="utf-8").strip():
    errors.append("Upstream build-server address has not been removed.")
if (ROOT / "packaging/android/java/io/github/juanluci/starling").exists():
    errors.append("Old Java package directory still exists.")

for variant in ("res", "res-preview"):
    icon = ROOT / "packaging/android" / variant / "drawable/zuno_launcher_foreground.xml"
    if not icon.is_file() or "#A3F0F0" not in icon.read_text(encoding="utf-8"):
        errors.append(f"Missing ZUNO launcher icon in {variant}.")
    adaptive = ROOT / "packaging/android" / variant / "mipmap-anydpi-v26/ic_launcher.xml"
    if not adaptive.is_file() or "@drawable/zuno_launcher_foreground" not in adaptive.read_text(encoding="utf-8"):
        errors.append(f"Adaptive icon does not use ZUNO artwork in {variant}.")
    background = ROOT / "packaging/android" / variant / "values/ic_launcher_background.xml"
    if not background.is_file() or "#0B1214" not in background.read_text(encoding="utf-8"):
        errors.append(f"ZUNO icon background missing in {variant}.")

require("packaging/android/java/com/mm2ultimatehub/zunominecraft/StarlingActivity.java",
        '"ZUNO Minecraft"',
        "ZUNO shared-folder name")
require("packaging/android/java/com/mm2ultimatehub/zunominecraft/StarlingActivity.java",
        'new File(Environment.getExternalStorageDirectory(), "Starling")',
        "legacy Starling world-folder migration")
require("packaging/android/java/com/mm2ultimatehub/zunominecraft/LauncherActivity.java",
        '"Starting ZUNO Minecraft again…"',
        "ZUNO restart label")

require("crates/sunrise-client/src/ha_launcher/launcher.rs",
        'Window::default_attributes().with_title("ZUNO Minecraft")',
        "ZUNO native window title")
theme_file = ROOT / "crates/sunrise-client/src/android_control_theme.rs"
if theme_file.is_file():
    theme_data = theme_file.read_text(encoding="utf-8")
    for expected, label in [
        ('preset: ThemePreset::Custom,', "ZUNO custom default theme"),
        ('custom_bg_hex: "#0B1214".into(),', "ZUNO dark background"),
        ('custom_surface_hex: "#1B2C2E".into(),', "ZUNO teal surface"),
        ('custom_accent_hex: "#A3F0F0".into(),', "ZUNO aqua accent"),
        ('else { 0xE6F2F2 };', "ZUNO primary text"),
        ('else { 0x84A0A0 };', "ZUNO muted text"),
        ('(0xFFB454, "#FFB454", "Amber")', "ZUNO amber accent"),
        ('(0xFF9DB8, "#FF9DB8", "Rose")', "ZUNO rose accent"),
        ('(0x9CCAFF, "#9CCAFF", "Sky")', "ZUNO sky accent"),
    ]:
        if expected not in theme_data:
            errors.append(f"Missing {label} in native theme.")
    if 'background_mode: BackgroundMode::Solid,' not in theme_data:
        errors.append("ZUNO default background must remain solid.")
else:
    errors.append("Missing native theme configuration.")
require("crates/sunrise-client/src/ha_launcher/launcher_pages.rs",
        'ui.text(Face::SemiBold, 16.0, 54.0, 10.0, my3_text(), "ZUNO Minecraft");',
        "ZUNO launcher header")
require("crates/sunrise-client/src/ha_launcher/launcher_pages.rs",
        '"Exit ZUNO Minecraft?"',
        "ZUNO exit confirmation")
require("crates/sunrise-client/src/ha_launcher/platform.rs",
        'open_url("https://github.com/mm2ultimatehub-rgb/ZUNO-Minecraft")',
        "ZUNO repository link")
platform = ROOT / "crates/sunrise-client/src/ha_launcher/platform.rs"
if platform.is_file() and ("discord.gg/ztB2D7357R" in platform.read_text(encoding="utf-8")
                           or "starling-client/starling" in platform.read_text(encoding="utf-8")):
    errors.append("A Starling-owned community or repository URL remains.")
require("crates/sunrise-client/src/android.rs",
        'std::env::set_var("SUNRISE_TELEMETRY_URL", "off");',
        "unconditional Android telemetry disable")
require("packaging/android/java/com/mm2ultimatehub/zunominecraft/LauncherActivity.java",
        'text("ZUNO",',
        "ZUNO Android restart banner")
require("packaging/android/java/com/mm2ultimatehub/zunominecraft/NativeMods.java",
        '"ZUNO Minecraft started without it."',
        "ZUNO native-mod fallback message")
require("packaging/android/java/com/mm2ultimatehub/zunominecraft/WorkService.java",
        '.setContentTitle("ZUNO Minecraft")',
        "ZUNO background notification")
require("packaging/android/res/values/diagnostics.xml",
        "ZUNO Minecraft did not finish starting last time.",
        "ZUNO diagnostics recovery message")
require("packaging/android/res/values/diagnostics.xml",
        "ZUNO Minecraft starts with %1$s next time.",
        "ZUNO diagnostics graphics message")
require("crates/sunrise-client/src/ha_launcher/notices.rs",
        "if SOURCES.is_empty() {\n        return Vec::new();",
        "disable stale cached Starling notices")
lang_dir = ROOT / "crates/starling-platform/assets/lang"
try:
    import json
    for language_file in sorted(lang_dir.glob("*.json")):
        translations = json.loads(language_file.read_text(encoding="utf-8"))
        for key, value in translations.items():
            if not isinstance(value, str):
                continue
            if "Starling" in value and key != "starling.credits.founders":
                errors.append(f"Unrebranded user-facing translation: {language_file.name}:{key}")
        if translations.get("starling.credits.founders") != "ZUNO Minecraft, based on Starling (formerly Horizon Android), by JuanLuci and Vasysik":
            errors.append(f"Missing Starling attribution: {language_file.name}")
except (OSError, ValueError) as error:
    errors.append(f"Could not verify bundled translations: {error}")
en = lang_dir / "en_us.json"
if en.is_file():
    values = json.loads(en.read_text(encoding="utf-8"))
    if "stay on this device" not in values.get("starling.perf.share", "").lower():
        errors.append("Performance sharing copy does not explain local-only storage.")
    if "stay on this device" not in values.get("starling.perf.guided.intro", "").lower():
        errors.append("Guided performance test copy does not explain local-only storage.")
    if "trusted https build server" not in values.get("starling.mods.native.not_built_tip", "").lower():
        errors.append("Native mod compilation copy does not explain the missing ZUNO service.")


require("crates/sunrise-theme/src/lib.rs",
        'pub const PIXELIFY_MEDIUM: &[u8]',
        "bundled Pixelify display font")
require("crates/sunrise-theme/src/lib.rs",
        'pub const PIXELIFY_SEMIBOLD: &[u8]',
        "bundled Pixelify semibold font")
require("crates/sunrise-client/src/android_control_theme.rs",
        "Quantize silhouettes to a 24x24 logical grid",
        "crisp pixel-art icon rasterizer")
require("crates/sunrise-client/src/android_control_theme.rs",
        'f(sunrise_theme::fonts::PIXELIFY_SEMIBOLD)',
        "Pixelify display face uses bundled font")
require("crates/sunrise-client/src/android_control_theme.rs",
        "Draw ZUNO's block-stepped pixel Z",
        "pixel ZUNO logo")
require("crates/sunrise-client/src/ha_launcher/launcher_pages.rs",
        "fn draw_pixel_world_preview",
        "Minecraft-style pixel block preview")
require("crates/sunrise-client/src/ha_launcher/launcher_pages.rs",
        "draw_pixel_world_preview(",
        "pixel world preview used by home screen")
require("crates/sunrise-client/src/ha_launcher/launcher_pages.rs",
        "min((w - 32.0) / 12.0)",
        "pixel block preview stays inside narrow phone cards")
if "radius = radius.min(8.0);" not in (ROOT / "crates/sunrise-client/src/ha_launcher/launcher_pages.rs").read_text(encoding="utf-8"):
    errors.append("Launcher button corners were not made blockier.")

require("crates/sunrise-client/src/android_control_theme.rs",
        "    Pixel,",
        "isolated Pixelify font face")
require("crates/sunrise-client/src/android_control_theme.rs",
        "faces: [FontRef<'static>; 5]",
        "multilingual base fonts preserved alongside pixel brand font")
require("crates/sunrise-client/src/ha_launcher/launcher_pages.rs",
        'ui.text(Face::Pixel, 10.5',
        "Pixelify limited to fixed Latin brand tag")

if errors:
    print("ZUNO source verification FAILED:")
    for item in errors:
        print(f" - {item}")
    raise SystemExit(1)

print("ZUNO source verification PASS.")
print("Android/JNI identity and upstream Starling service isolation verified.")
print("A full Rust/Android build and physical-device test are still required.")
