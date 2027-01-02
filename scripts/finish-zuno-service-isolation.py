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
    'runs inside Starling with full',
    'runs inside ZUNO Minecraft with full',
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



def replace_count(path: str, old: str, new: str, expected: int, label: str) -> None:
    target = ROOT / path
    if not target.is_file():
        raise RuntimeError(f"Missing {path}")
    data = target.read_text(encoding="utf-8")
    count = data.count(old)
    if count == expected:
        data = data.replace(old, new)
    elif count == 0 and data.count(new) >= expected:
        pass
    else:
        raise RuntimeError(f"{label}: expected {expected} occurrence(s), found {count}")
    target.write_text(data, encoding="utf-8")


# Product identity must reach the native launcher, not just Android's package label.
replace_once(
    "crates/sunrise-client/src/ha_launcher/launcher.rs",
    '"Starling closed in the graphics driver last time. Using OpenGL ES; you can change Rendering mode in Settings."',
    '"ZUNO Minecraft closed in the graphics driver last time. Using OpenGL ES; you can change Rendering mode in Settings."',
    "graphics recovery status",
)
replace_once(
    "crates/sunrise-client/src/ha_launcher/launcher.rs",
    "Window::default_attributes().with_title(\"Starling\")",
    "Window::default_attributes().with_title(\"ZUNO Minecraft\")",
    "native window title",
)

pages = "crates/sunrise-client/src/ha_launcher/launcher_pages.rs"
for old, new, count, label in [
    ('ui.text(Face::SemiBold, 16.0, 54.0, 10.0, my3_text(), "Starling");',
     'ui.text(Face::SemiBold, 16.0, 54.0, 10.0, my3_text(), "ZUNO Minecraft");', 1, "launcher brand"),
    ('"Starting Starling…"', '"Starting ZUNO Minecraft…"', 1, "launcher starting status"),
    ('"Set up Starling"', '"Set up ZUNO Minecraft"', 2, "setup labels"),
    ('"Exit Starling?"', '"Exit ZUNO Minecraft?"', 1, "exit confirmation"),
    ('"Open system Files > Starling."', '"Open system Files > ZUNO Minecraft."', 1, "game folder help"),
    ('"Open system Files > Starling > Worlds. Copy complete world folders while the game is closed."',
     '"Open system Files > ZUNO Minecraft > Worlds. Copy complete world folders while the game is closed."', 1, "world folder help"),
    ('"Open the system Files app and choose Starling."',
     '"Open the system Files app and choose ZUNO Minecraft."', 1, "folder help"),
    ('"Reports are saved in Starling\'s diagnostics."',
     '"Reports are saved in ZUNO Minecraft diagnostics."', 1, "diagnostics folder label"),
    ('"Starling now opens directly in profile {}. Press Launcher in the H menu or the pause menu to come back."',
     '"ZUNO Minecraft now opens directly in profile {}. Press Launcher in the H menu or the pause menu to come back."', 1, "direct launch status"),
    ('"Starling opens in the launcher."', '"ZUNO Minecraft opens in the launcher."', 1, "launcher status"),
]:
    replace_count(pages, old, new, count, label)

# The old footer's Discord button and handler point to a Starling-owned community.
discord_button = (
    '                button(\n'
    '                    &mut ui,\n'
    '                    &mut self.targets,\n'
    '                    [w - 218.0, h - 38.0, 92.0, 28.0],\n'
    '                    "Discord",\n'
    '                    Action::Discord,\n'
    '                    false,\n'
    '                );\n'
)
replace_once(pages, discord_button, "", "remove upstream Discord button")
replace_once(pages, "    Discord,\n", "", "remove Discord action")
discord_handler = (
    '            Some(Action::Discord) => {\n'
    '                self.catalog.status = if crate::ha_launcher::platform::open_discord() {\n'
    '                    "Starling\'s Discord opened."\n'
    '                } else {\n'
    '                    "No app available to open Starling\'s Discord."\n'
    '                }\n'
    '                .into();\n'
    '            }\n'
)
replace_once(pages, discord_handler, "", "remove Discord action handler")

platform = "crates/sunrise-client/src/ha_launcher/platform.rs"
replace_once(
    platform,
    '    open_url("https://github.com/starling-client/starling")',
    '    open_url("https://github.com/mm2ultimatehub-rgb/ZUNO-Minecraft")',
    "ZUNO repository link",
)
discord_functions = (
    '/// Starling\'s Discord server, through its invite (the Discord app takes it when installed).\n'
    'pub fn open_discord() -> bool {\n'
    '    open_url("https://discord.gg/ztB2D7357R")\n'
    '}\n'
)
replace_once(platform, discord_functions, "", "remove Starling Discord endpoint")

# The game-side fallback and launcher use ZUNO wording.
replace_once(
    "crates/sunrise-client/src/android.rs",
    '"Starting Starling again…"',
    '"Starting ZUNO Minecraft again…"',
    "native restart fallback",
)

# Do not allow command-line environment overrides to re-enable Sunrise telemetry on Android.
android = "crates/sunrise-client/src/android.rs"
old_telemetry = (
    '        for (name, value) in [\n'
    '            ("SUNRISE_TELEMETRY_URL", "off"),\n'
    '            ("SUNRISE_NO_DISCORD", "1"),\n'
    '        ] {\n'
    '            if std::env::var_os(name).is_none() {\n'
    '                std::env::set_var(name, value);\n'
    '            }\n'
    '        }'
)
new_telemetry = (
    '        // ZUNO keeps upstream telemetry and Discord integrations disabled on Android.\n'
    '        std::env::set_var("SUNRISE_TELEMETRY_URL", "off");\n'
    '        std::env::set_var("SUNRISE_NO_DISCORD", "1");'
)
replace_once(android, old_telemetry, new_telemetry, "force telemetry and Discord off")

# Remaining Android user-facing surfaces: recovery, work notification and mod fallback.
java_base = "packaging/android/java/com/mm2ultimatehub/zunominecraft/"
replace_once(
    java_base + "LauncherActivity.java",
    'text("STARLING",',
    'text("ZUNO",',
    "Android restart banner brand",
)
replace_count(
    java_base + "NativeMods.java",
    "Starling started without it.",
    "ZUNO Minecraft started without it.",
    2,
    "native mod fallback messages",
)
replace_once(
    java_base + "WorkService.java",
    '"Starling is working"',
    '"ZUNO Minecraft is working"',
    "background service notification",
)
replace_once(
    java_base + "WorkService.java",
    '"Starling at work"',
    '"ZUNO Minecraft is working"',
    "background notification channel",
)
replace_once(
    java_base + "WorkService.java",
    '.setContentTitle("Starling")',
    '.setContentTitle("ZUNO Minecraft")',
    "background notification title",
)
replace_once(
    "packaging/android/res/values/diagnostics.xml",
    "Starling did not finish starting last time.",
    "ZUNO Minecraft did not finish starting last time.",
    "diagnostics recovery message",
)
replace_once(
    "packaging/android/res/values/diagnostics.xml",
    "Starling starts with %1$s next time.",
    "ZUNO Minecraft starts with %1$s next time.",
    "diagnostics graphics message",
)

# Starling notices may be cached from an older install. An empty ZUNO feed means no old notices,
# no hidden background network thread and no old News items are shown.
notices = "crates/sunrise-client/src/ha_launcher/notices.rs"
for signature, guard, label in [
    ("pub fn fetch(private: PathBuf) {",
     "pub fn fetch(private: PathBuf) {\n    if SOURCES.is_empty() {\n        return;\n    }", "notices fetch guard"),
    ("pub fn unread(private: &Path, language: &str, version: &str) -> Vec<Notice> {",
     "pub fn unread(private: &Path, language: &str, version: &str) -> Vec<Notice> {\n    if SOURCES.is_empty() {\n        return Vec::new();\n    }", "notices unread guard"),
    ("pub fn all(private: &Path, language: &str) -> Vec<Notice> {",
     "pub fn all(private: &Path, language: &str) -> Vec<Notice> {\n    if SOURCES.is_empty() {\n        return Vec::new();\n    }", "notices history guard"),
]:
    replace_once(notices, signature, guard, label)

# The native launcher defaults to ZUNO's single dark, flat teal palette.
theme = "crates/sunrise-client/src/android_control_theme.rs"
for (old, new, label) in [
    ('self.custom_bg_hex = "#13111C".into();', 'self.custom_bg_hex = "#0B1214".into();', "theme background fallback"),
    ('self.custom_surface_hex = "#1D192B".into();', 'self.custom_surface_hex = "#1B2C2E".into();', "theme surface fallback"),
    ('self.custom_accent_hex = "#9A7BFF".into();', 'self.custom_accent_hex = "#A3F0F0".into();', "theme accent fallback"),
    ('self.gradient_start_hex = "#1A1333".into();', 'self.gradient_start_hex = "#0B1214".into();', "theme gradient start fallback"),
    ('self.gradient_mid_hex = "#131A2E".into();', 'self.gradient_mid_hex = "#0B1214".into();', "theme gradient middle fallback"),
    ('self.gradient_end_hex = "#0D0B14".into();', 'self.gradient_end_hex = "#0B1214".into();', "theme gradient end fallback"),
    ('preset: ThemePreset::ObsidianViolet,', 'preset: ThemePreset::Custom,', "default theme preset"),
    ('custom_bg_hex: "#13111C".into(),', 'custom_bg_hex: "#0B1214".into(),', "default theme background"),
    ('custom_surface_hex: "#1D192B".into(),', 'custom_surface_hex: "#1B2C2E".into(),', "default theme surface"),
    ('custom_accent_hex: "#9A7BFF".into(),', 'custom_accent_hex: "#A3F0F0".into(),', "default theme accent"),
    ('gradient_start_hex: "#1A1333".into(),', 'gradient_start_hex: "#0B1214".into(),', "default theme gradient start"),
    ('gradient_mid_hex: "#131A2E".into(),', 'gradient_mid_hex: "#0B1214".into(),', "default theme gradient middle"),
    ('gradient_end_hex: "#0D0B14".into(),', 'gradient_end_hex: "#0B1214".into(),', "default theme gradient end"),
    ('blend_rgb(bg_rgb, 0x07060C, 0.35)', 'blend_rgb(bg_rgb, 0x071013, 0.35)', "dark sidebar tone"),
    ('blend_rgb(surf_rgb, 0xFFFFFF, 0.11)', '0x1B2C2E', "dark border color"),
    ('blend_rgb(surf_rgb, 0xFFFFFF, 0.28)', '0x294447', "dark strong border color"),
    ('0x140E26', '0x0B1214', "on-accent text color"),
    ('let text_primary_rgb = if is_light { 0x1A1626 } else { 0xF5F2FC };',
     'let text_primary_rgb = if is_light { 0x1A1626 } else { 0xE6F2F2 };', "primary text color"),
    ('let text_muted_rgb = if is_light { 0x5E5675 } else { 0xA39BBF };',
     'let text_muted_rgb = if is_light { 0x5E5675 } else { 0x84A0A0 };', "muted text color"),
    ('sidebar_bg: color::hex(sidebar_rgb, 246),', 'sidebar_bg: color::hex(sidebar_rgb, 255),', "opaque sidebar"),
    ('header_bg: color::hex(header_rgb, 246),', 'header_bg: color::hex(header_rgb, 255),', "opaque header"),
    ('surface: color::hex(surf_rgb, 245),', 'surface: color::hex(surf_rgb, 255),', "opaque surface"),
    ('surface_dim: color::hex(surf_dim_rgb, 248),', 'surface_dim: color::hex(surf_dim_rgb, 255),', "opaque dim surface"),
    ('surface_bright: color::hex(surf_bright_rgb, 250),', 'surface_bright: color::hex(surf_bright_rgb, 255),', "opaque bright surface"),
    ('surface_selected: color::hex(surf_sel_rgb, 252),', 'surface_selected: color::hex(surf_sel_rgb, 255),', "opaque selected surface"),
]:
    replace_once(theme, old, new, label)

replace_once(
    theme,
    'pub const THEME_ACCENT_SWATCHES: [(u32, &str, &str); 8] = [\n'
    '    (0x9A7BFF, "#9A7BFF", "Violet"),\n'
    '    (0x38BDF8, "#38BDF8", "Cyan"),\n'
    '    (0x34D399, "#34D399", "Emerald"),\n'
    '    (0xF87171, "#F87171", "Crimson"),\n'
    '    (0xFBBF24, "#FBBF24", "Amber"),\n'
    '    (0xF472B6, "#F472B6", "Sakura"),\n'
    '    (0x60A5FA, "#60A5FA", "Cobalt"),\n'
    '    (0xA78BFA, "#A78BFA", "Iris"),\n'
    '];',
    'pub const THEME_ACCENT_SWATCHES: [(u32, &str, &str); 4] = [\n'
    '    (0xA3F0F0, "#A3F0F0", "ZUNO Aqua"),\n'
    '    (0xFFB454, "#FFB454", "Amber"),\n'
    '    (0xFF9DB8, "#FF9DB8", "Rose"),\n'
    '    (0x9CCAFF, "#9CCAFF", "Sky"),\n'
    '];',
    "ZUNO accent swatches",
)

# Localize the product's visible wording in every bundled language file without changing
# internal translation keys (starling.*). Keep the original project explicitly credited.
import json
for language_file in sorted((ROOT / "crates/starling-platform/assets/lang").glob("*.json")):
    try:
        translations = json.loads(language_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Could not parse translation {language_file}: {error}") from error
    for key, value in list(translations.items()):
        if not isinstance(value, str):
            continue
        if key == "starling.credits.founders":
            translations[key] = "ZUNO Minecraft, based on Starling (formerly Horizon Android), by JuanLuci and Vasysik"
            continue
        translations[key] = value.replace("Starling", "ZUNO Minecraft")
    # Keep the upstream authors credited even in language files that omit this key.
    translations["starling.credits.founders"] = (
        "ZUNO Minecraft, based on Starling (formerly Horizon Android), by JuanLuci and Vasysik"
    )
    # These descriptions must be truthful in every locale: no ZUNO telemetry uploads exist.
    translations["starling.perf.share"] = (
        "Performance results stay on this device; the diagnostic ZIP has them too."
    )
    translations["starling.perf.guided.intro"] = (
        "This test build checks what runs fastest on your phone: keep playing normally for a few "
        "minutes while it switches how the world is drawn every 30 seconds. The results (GPU, "
        "settings and FPS) stay on this device. You can stop it in Options → Diagnostics."
    )
    translations["starling.mods.native.not_built_tip"] = (
        "Installed, not in this game yet: Native compilation needs a trusted HTTPS build server; "
        "ZUNO does not provide one yet."
    )
    language_file.write_text(
        json.dumps(translations, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


# ZUNO's restrained voxel identity: pixel display type, crisp icons and a block preview.
replace_once(
    "crates/sunrise-theme/src/lib.rs",
    '    pub const GEIST_MONO: &[u8] = include_bytes!("../fonts/GeistMono-Regular.ttf");\n}',
    '    pub const GEIST_MONO: &[u8] = include_bytes!("../fonts/GeistMono-Regular.ttf");\n'
    '    pub const PIXELIFY_MEDIUM: &[u8] = include_bytes!("../fonts/PixelifySans-Medium.ttf");\n'
    '    pub const PIXELIFY_SEMIBOLD: &[u8] = include_bytes!("../fonts/PixelifySans-SemiBold.ttf");\n}',
    "Pixelify display font exports",
)

pixel_theme = "crates/sunrise-client/src/android_control_theme.rs"
replace_once(
    pixel_theme,
    "    Mono,\n}",
    "    Mono,\n    /// Pixelify is reserved for fixed Latin brand accents; core UI stays multilingual.\n    Pixel,\n}",
    "pixel display face",
)
replace_once(
    pixel_theme,
    "    faces: [FontRef<'static>; 4],",
    "    faces: [FontRef<'static>; 5],",
    "pixel display font slot",
)
replace_once(
    pixel_theme,
    '                f(sunrise_theme::fonts::GEIST_MONO),\n',
    '                f(sunrise_theme::fonts::GEIST_MONO),\n'
    '                f(sunrise_theme::fonts::PIXELIFY_SEMIBOLD),\n',
    "pixel brand font loading",
)

replace_once(
    pixel_theme,
    '''        let nf = n as f32;
        let mut alpha = vec![0.0; (n * n) as usize];
        for y in 0..n {
            for x in 0..n {
                let mut hits = 0;
                for sy in 0..4 {
                    for sx in 0..4 {
                        let u = (x as f32 + (sx as f32 + 0.5) / 4.0) / nf;
                        let v = (y as f32 + (sy as f32 + 0.5) / 4.0) / nf;
                        if icon_hit(icon, u, v) {
                            hits += 1;
                        }
                    }
                }
                alpha[(y * n + x) as usize] = hits as f32 / 16.0;
            }
        }''',
    '''        // Quantize silhouettes to a 24x24 logical grid for crisp pixel-art edges.
        // Upscaling uses nearest-cell sampling: no blur or fractional coverage.
        let grid = n.min(24);
        let grid_f = grid as f32;
        let mut alpha = vec![0.0; (n * n) as usize];
        for y in 0..n {
            for x in 0..n {
                let gx = ((x * grid) / n).min(grid - 1) as f32;
                let gy = ((y * grid) / n).min(grid - 1) as f32;
                let u = (gx + 0.5) / grid_f;
                let v = (gy + 0.5) / grid_f;
                alpha[(y * n + x) as usize] = if icon_hit(icon, u, v) { 1.0 } else { 0.0 };
            }
        }''',
    "crisp pixel icon rasterizer",
)

replace_once(
    pixel_theme,
    '''    /// Draw the stylized two-tone Sunrise `H` mark at `(x, y)` in `size x size` dp.
    pub fn sunrise_logo(&mut self, x: f32, y: f32, size: f32) {
        let theme = active_theme();
        let primary = theme.accent;
        let shadow = color::with_alpha(theme.surface_selected, 0.92);
        self.icon(Icon::SunriseLogo, x, y + 0.5, size, shadow);
        self.icon(Icon::SunriseLogo, x, y, size, primary);
    }''',
    '''    /// Draw ZUNO's block-stepped pixel Z at `(x, y)` in `size x size` dp.
    pub fn sunrise_logo(&mut self, x: f32, y: f32, size: f32) {
        const Z: [&str; 7] = [
            "1111111",
            "0000011",
            "0000110",
            "0001100",
            "0011000",
            "0110000",
            "1111111",
        ];
        let cell = (size / 7.0).floor().max(1.0);
        let inset = (size - cell * 7.0) * 0.5;
        let accent = active_theme().accent;
        for (row, line) in Z.iter().enumerate() {
            for (col, bit) in line.bytes().enumerate() {
                if bit == b'1' {
                    self.rounded(
                        x + inset + col as f32 * cell,
                        y + inset + row as f32 * cell,
                        cell,
                        cell,
                        0.0,
                        accent,
                    );
                }
            }
        }
    }''',
    "ZUNO pixel logo",
)

pages = "crates/sunrise-client/src/ha_launcher/launcher_pages.rs"
pixel_helpers = '''fn draw_pixel_block(ui: &mut Ui, x: f32, y: f32, cell: f32, pixels: [[u32; 4]; 4]) {
    for (row, colors) in pixels.iter().enumerate() {
        for (col, rgb) in colors.iter().enumerate() {
            if *rgb != 0 {
                ui.rounded(
                    x + col as f32 * cell,
                    y + row as f32 * cell,
                    cell,
                    cell,
                    0.0,
                    color::hex(*rgb, 255),
                );
            }
        }
    }
}

fn draw_pixel_world_preview(ui: &mut Ui, x: f32, y: f32, w: f32, h: f32) {
    const GRASS: [[u32; 4]; 4] = [
        [0x9AD978, 0x80C66A, 0xA4E183, 0x70B95E],
        [0x8CBE62, 0x936044, 0x87563D, 0xA06A49],
        [0x79503A, 0x86563D, 0x6E4834, 0x8B5A3F],
        [0x6E4935, 0x76503A, 0x624332, 0x79543B],
    ];
    const STONE: [[u32; 4]; 4] = [
        [0xA8B9B7, 0x7F9290, 0xB8C7C3, 0x829794],
        [0x687A78, 0x748582, 0x5E706D, 0x7E8D89],
        [0x596B69, 0x687A77, 0x536562, 0x71827F],
        [0x485956, 0x5B6C68, 0x465653, 0x61716D],
    ];
    const CRYSTAL: [[u32; 4]; 4] = [
        [0xD5FFFF, 0xA3F0F0, 0xE8FFFF, 0x6DCCCD],
        [0x83DCDD, 0xE0FFFF, 0x8FE2E3, 0x4DAEB1],
        [0x55BFC2, 0x9AE8E9, 0x3E9DA2, 0x6BCED0],
        [0x3B9197, 0x55BFC2, 0x347E85, 0x4DAEB1],
    ];

    ui.rounded(x, y, w, h, 8.0, my3_card_bg());
    ui.border(x, y, w, h, 8.0, my3_card_border());
    ui.text(Face::Pixel, 10.5, x + 12.0, y + 7.0, my3_accent(), "ZUNO VOXEL WORLD");

    let cell = (((h - 32.0) / 4.0).min((w - 32.0) / 12.0)).clamp(6.0, 10.0).floor();
    let tile = cell * 4.0;
    let gap = 8.0;
    let total = tile * 3.0 + gap * 2.0;
    let start_x = x + ((w - total) * 0.5).max(8.0);
    let tile_y = y + 28.0;
    draw_pixel_block(ui, start_x, tile_y, cell, GRASS);
    draw_pixel_block(ui, start_x + tile + gap, tile_y, cell, STONE);
    draw_pixel_block(ui, start_x + (tile + gap) * 2.0, tile_y, cell, CRYSTAL);
}

'''
replace_once(
    pages,
    "impl Launcher {",
    pixel_helpers + "impl Launcher {",
    "voxel preview drawing helpers",
)
replace_once(
    pages,
    '''                ui.text(
                    Face::Regular,
                    14.0,
                    content_x + 22.0,
                    card_y + 52.0,
                    my3_muted(),
                    &format!(
                        "Minecraft 26.3 • Profile {} • {}",
                        self.catalog.config.profile + 1,
                        self.catalog.config.renderer.label()
                    ),
                );

                let btn_y''',
    '''                ui.text(
                    Face::Regular,
                    14.0,
                    content_x + 22.0,
                    card_y + 52.0,
                    my3_muted(),
                    &format!(
                        "Minecraft 26.3 • Profile {} • {}",
                        self.catalog.config.profile + 1,
                        self.catalog.config.renderer.label()
                    ),
                );
                draw_pixel_world_preview(
                    &mut ui,
                    content_x + 14.0,
                    card_y + 90.0,
                    (content_w - 28.0).max(132.0),
                    82.0,
                );

                let btn_y''',
    "voxel art on the Play screen",
)

replace_once(
    pages,
    '''    let [x, y, w, h] = rect;
    ui.rounded(
        x,
        y,
        w,
        h,
        radius,''',
    '''    let [x, y, w, h] = rect;
    let radius = radius.min(8.0);
    ui.rounded(
        x,
        y,
        w,
        h,
        radius,''',
    "crisp block-style launcher buttons",
)


print("Applied ZUNO Android/Rust UI branding, local-only telemetry, upstream community/service isolation, legacy folder migration and launcher icon.")
