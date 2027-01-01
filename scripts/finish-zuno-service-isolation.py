#!/usr/bin/env python3
"""Finish ZUNO branding and fail-closed handling for upstream-owned services."""
from pathlib import Path
import sys

ROOT = Path(sys.argv[sys.argv.index("--source") + 1]) if "--source" in sys.argv else Path("upstream/starling")
ROOT = ROOT.resolve()

def replace_once(path: str, old: str, new: str, label: str) -> None:
    target = ROOT / path
    if not target.is_file():
        raise RuntimeError(f"Missing {path}")
    data = target.read_text(encoding="utf-8")
    count = data.count(old)
    if count == 1:
        data = data.replace(old, new)
    elif count == 0 and new in data:
        pass
    else:
        raise RuntimeError(f"{label}: expected one match, found {count}")
    target.write_text(data, encoding="utf-8")

# With no ZUNO release feed, do not ask GitHub for an empty set of repositories.
replace_once(
    "crates/sunrise-client-gameplay/src/game/starling/update_offer.rs",
    "fn check(current: &str) -> Result<Option<Release>, String> {\n    let mut found = Vec::new();",
    "fn check(current: &str) -> Result<Option<Release>, String> {\n"
    "    if releases::REPOSITORIES.is_empty() {\n"
    "        return Ok(None);\n"
    "    }\n"
    "    let mut found = Vec::new();",
    "empty update feed handling",
)

# Replace the old default-server action with an explicit clear action.
java_activity = "packaging/android/java/com/mm2ultimatehub/zunominecraft/StarlingActivity.java"
replace_once(java_activity, '"Use Starling' + chr(39) + 's"', '"Clear server"',
             "native mod server dialog label")

# User-facing text and clipboard label use ZUNO's name.
replace_once(
    "packaging/android/java/com/mm2ultimatehub/zunominecraft/LauncherActivity.java",
    '"Handing the file to Starling..."',
    '"Handing the file to ZUNO Minecraft..."',
    "file handoff title",
)
replace_once(
    "packaging/android/java/com/mm2ultimatehub/zunominecraft/LauncherActivity.java",
    '"Starting Starling again…"',
    '"Starting ZUNO Minecraft again…"',
    "restart title",
)
replace_once(
    java_activity,
    '"The game another server sends back runs inside Starling with full "',
    '"The game another server sends back runs inside ZUNO Minecraft with full "',
    "external build-server warning",
)
replace_once(
    java_activity,
    'ClipData.newPlainText("Starling", text)',
    'ClipData.newPlainText("ZUNO Minecraft", text)',
    "clipboard label",
)

# Move the public game folder to ZUNO Minecraft but keep existing Starling worlds.
old_folder = (
    '        String name = id.endsWith(".dev") ? "StarlingDev"\n'
    '                : id.endsWith(".preview") ? "StarlingPreview" : "Starling";\n'
    '        return allowed\n'
    '                ? new File(Environment.getExternalStorageDirectory(), name).getPath()\n'
    '                : null;'
)
new_folder = (
    '        String name = id.endsWith(".dev") ? "ZUNO Minecraft Dev"\n'
    '                : id.endsWith(".preview") ? "ZUNO Minecraft Preview" : "ZUNO Minecraft";\n'
    '        File target = new File(Environment.getExternalStorageDirectory(), name);\n'
    '        File legacy = new File(Environment.getExternalStorageDirectory(), "Starling");\n'
    '        if (allowed && !target.exists() && legacy.isDirectory() && !legacy.renameTo(target)) {\n'
    '            return legacy.getPath();\n'
    '        }\n'
    '        return allowed ? target.getPath() : null;'
)
replace_once(java_activity, old_folder, new_folder, "legacy world-folder migration")

# ZUNO adaptive launcher icon: dark teal background with a block-stepped Z mark.
icon = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#A3F0F0"
        android:pathData="M24,28h60v16H40v8h12v8h12v8h12v8h8v16H24V76h44v-8H56v-8H44v-8H32v-8H24z" />
</vector>
'''
for variant in ("res", "res-preview"):
    icon_dir = ROOT / "packaging/android" / variant
    drawable = icon_dir / "drawable"
    drawable.mkdir(parents=True, exist_ok=True)
    (drawable / "zuno_launcher_foreground.xml").write_text(icon, encoding="utf-8")

    adaptive = icon_dir / "mipmap-anydpi-v26" / "ic_launcher.xml"
    if not adaptive.is_file():
        raise RuntimeError(f"Missing adaptive icon resource: {adaptive.relative_to(ROOT)}")
    data = adaptive.read_text(encoding="utf-8")
    data = data.replace("@mipmap/ic_launcher_foreground", "@drawable/zuno_launcher_foreground")
    if "@drawable/zuno_launcher_foreground" not in data:
        raise RuntimeError(f"Adaptive icon update failed: {adaptive.relative_to(ROOT)}")
    adaptive.write_text(data, encoding="utf-8")

    background = icon_dir / "values" / "ic_launcher_background.xml"
    if not background.is_file():
        raise RuntimeError(f"Missing icon background resource: {background.relative_to(ROOT)}")
    data = background.read_text(encoding="utf-8")
    import re
    data, count = re.subn(r'(<color name="ic_launcher_background">)[^<]+(</color>)',
                          r'\g<1>#0B1214\g<2>', data)
    if count != 1:
        raise RuntimeError(f"Icon background update failed: {background.relative_to(ROOT)}")
    background.write_text(data, encoding="utf-8")

    # The old raster foreground artwork is not shipped alongside the ZUNO icon.
    for density in ("mipmap-mdpi", "mipmap-hdpi", "mipmap-xhdpi",
                    "mipmap-xxhdpi", "mipmap-xxxhdpi"):
        raster = icon_dir / density / "ic_launcher_foreground.png"
        if raster.exists():
            raster.unlink()

print("Applied empty-updater handling, Starling service guards, ZUNO UI labels, legacy folder migration and launcher icon.")
