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

if errors:
    print("ZUNO source verification FAILED:")
    for item in errors:
        print(f" - {item}")
    raise SystemExit(1)

print("ZUNO source verification PASS.")
print("Android/JNI identity and upstream Starling service isolation verified.")
print("A full Rust/Android build and physical-device test are still required.")
