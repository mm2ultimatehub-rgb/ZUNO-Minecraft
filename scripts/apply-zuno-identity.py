#!/usr/bin/env python3
"""Apply deterministic ZUNO identity and service-isolation edits to the pinned engine."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys

OLD_PACKAGE = "io.github.juanluci.starling"
NEW_PACKAGE = "com.mm2ultimatehub.zunominecraft"
OLD_JNI = "Java_io_github_juanluci_starling_"
NEW_JNI = "Java_com_mm2ultimatehub_zunominecraft_"
JAVA_OLD = Path("packaging/android/java/io/github/juanluci/starling")
JAVA_NEW = Path("packaging/android/java/com/mm2ultimatehub/zunominecraft")

class PatchError(RuntimeError):
    pass

def replace_required(text: str, old: str, new: str, label: str, expected: int = 1) -> str:
    count = text.count(old)
    if count == expected:
        return text.replace(old, new)
    if count == 0 and text.count(new) >= expected:
        return text
    raise PatchError(f"{label}: expected {expected} occurrence(s), found {count}.")

def transform_file(root: Path, relative: str, changes: list[tuple[str, str, int]]) -> None:
    path = root / relative
    if not path.is_file():
        raise PatchError(f"Required upstream file is missing: {relative}")
    text = path.read_text(encoding="utf-8")
    for old, new, expected in changes:
        text = replace_required(text, old, new, relative, expected)
    path.write_text(text, encoding="utf-8")

def apply(root: Path) -> None:
    root = root.resolve()
    if not (root / "Cargo.toml").is_file() or not (root / "packaging/android/build_apk.py").is_file():
        raise PatchError(f"{root} does not look like the pinned Starling source tree.")

    transform_file(root, "packaging/android/build_apk.py", [
        ('APPLICATION_ID = "io.github.juanluci.starling"', f'APPLICATION_ID = "{NEW_PACKAGE}"', 1),
        ('LABEL = "Starling"', 'LABEL = "ZUNO Minecraft"', 1),
        ('VERSION_NAME = "0.9.4"', 'VERSION_NAME = "0.1.0"', 1),
        ('VERSION_CODE = 19', 'VERSION_CODE = 1', 1),
        ('"io/github/juanluci/starling/R.java"', '"com/mm2ultimatehub/zunominecraft/R.java"', 1),
        ('"--custom-package", "io.github.juanluci.starling"', f'"--custom-package", "{NEW_PACKAGE}"', 1),
        ('f"starling{kind}-{VERSION_NAME}-{args.abi}.apk"', 'f"zuno-minecraft{kind}-{VERSION_NAME}-{args.abi}.apk"', 1),
    ])
    transform_file(root, "packaging/android/AndroidManifest.xml", [(OLD_PACKAGE, NEW_PACKAGE, 8)])

    java_old, java_new = root / JAVA_OLD, root / JAVA_NEW
    if java_old.is_dir():
        java_files = sorted(java_old.glob("*.java"))
        if len(java_files) != 13:
            raise PatchError(f"Expected 13 Android Java bridge files, found {len(java_files)}.")
        for path in java_files:
            text = path.read_text(encoding="utf-8")
            if text.count(f"package {OLD_PACKAGE};") != 1:
                raise PatchError(f"Unexpected package declaration in {path.relative_to(root)}.")
            text = text.replace(OLD_PACKAGE, NEW_PACKAGE)
            target = java_new / path.name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        for path in java_files:
            path.unlink()
        for directory in (java_old, java_old.parent, java_old.parent.parent,
                          java_old.parent.parent.parent, java_old.parent.parent.parent.parent):
            try:
                directory.rmdir()
            except OSError:
                pass
    elif not java_new.is_dir() or len(list(java_new.glob("*.java"))) != 13:
        raise PatchError("Android Java package is neither pristine nor fully migrated.")

    transform_file(root, "crates/sunrise-client/src/android_lib.rs",
                   [(OLD_JNI, NEW_JNI, 9)])

    account_path = root / "crates/starling-account/src/lib.rs"
    if not account_path.is_file():
        raise PatchError("Missing crates/starling-account/src/lib.rs.")
    account = account_path.read_text(encoding="utf-8")
    account = replace_required(
        account,
        'pub const CLIENT_ID: &str = "f2719b6f-5617-4631-b2d7-a21defa191fc";',
        'pub const CLIENT_ID: &str = match option_env!("ZUNO_MSA_CLIENT_ID") {\n'
        '    Some(value) => value,\n'
        '    None => "",\n'
        '};',
        "Microsoft OAuth client ID",
    )
    account = replace_required(
        account,
        "/// Starling's Azure app (a public client: its ID is no secret).",
        "/// ZUNO's configured Microsoft OAuth public-client ID (not a secret).",
        "Microsoft OAuth documentation",
    )
    old_env_doc = "/// The Azure app: " + chr(96) + "STARLING_MSA_CLIENT_ID" + chr(96) + " overrides Starling's own (a test app); empty means\n/// none."
    account = replace_required(
        account,
        old_env_doc,
        "/// ZUNO_MSA_CLIENT_ID is embedded at build time; an empty value disables Microsoft sign-in.",
        "Microsoft OAuth build configuration",
    )
    account = replace_required(
        account,
        '    match std::env::var("STARLING_MSA_CLIENT_ID") {\n'
        '        Ok(id) => Some(id.trim().to_owned()).filter(|id| !id.is_empty()),\n'
        '        Err(_) => Some(CLIENT_ID.to_owned()),\n'
        '    }',
        '    match std::env::var("ZUNO_MSA_CLIENT_ID") {\n'
        '        Ok(id) => Some(id.trim().to_owned()).filter(|id| !id.is_empty()),\n'
        '        Err(_) => (!CLIENT_ID.is_empty()).then(|| CLIENT_ID.to_owned()),\n'
        '    }',
        "Microsoft OAuth client selection",
    )
    account = replace_required(account, 'user_agent(&format!("starling/{}"',
        'user_agent(&format!("zuno-minecraft/{}"', "HTTP user agent")
    account = account.replace("Microsoft refused Starling's app registration (client ID).",
                              "Microsoft refused ZUNO's app registration (client ID).")
    account = account.replace("The Minecraft services refused Starling: its app is not approved by Mojang.",
                              "The Minecraft services refused ZUNO: its app is not approved by Mojang.")
    account_path.write_text(account, encoding="utf-8")

    transform_file(root, "crates/sunrise-client/src/ha_launcher/notices.rs", [
        ('const SOURCES: [&str; 2] = [\n'
         '    "https://starling.vasys.ru/notices.json",\n'
         '    "https://raw.githubusercontent.com/starling-client/starling-client.github.io/main/notices.json",\n'
         '];',
         'const SOURCES: [&str; 0] = [];', 1)
    ])
    transform_file(root, "crates/sunrise-client/src/starling_releases.rs", [
        ('pub const REPOSITORIES: [&str; 2] = ["starling-client/starling", "JuanLuci/starling"];',
         'pub const REPOSITORIES: [&str; 0] = [];', 1),
        ('pub const BUILD_SERVER_URL: &str = "https://raw.githubusercontent.com/starling-client/starling/starling/packaging/android/build-server.txt";',
         'pub const BUILD_SERVER_URL: &str = "";', 1),
        ('fn the_published_build_server_is_a_good_address() {\n'
         '        let published = include_str!("../../../packaging/android/build-server.txt");\n'
         '        assert!(build_server_address(published).is_some());',
         'fn zuno_does_not_publish_an_upstream_build_server() {\n'
         '        let published = include_str!("../../../packaging/android/build-server.txt");\n'
         '        assert!(published.trim().is_empty());\n'
         '        assert!(build_server_address(published).is_none());', 1),
    ])
    transform_file(root, "crates/sunrise-client-gameplay/src/game/starling/native_builds.rs", [
        ('const BUILD_SERVER: &str = "https://starling-compile.starling-client.workers.dev";',
         'const BUILD_SERVER: &str = "";', 1),
        ('fn published_server(version: &str) -> String {\n'
         '    let file = dir().join(PUBLISHED_SERVER);',
         'fn published_server(version: &str) -> String {\n'
         '    if releases::BUILD_SERVER_URL.is_empty() {\n'
         '        return String::new();\n'
         '    }\n'
         '    let file = dir().join(PUBLISHED_SERVER);', 1),
        ('    let server = for_development\n'
         '        .or_else(|| custom.clone())\n'
         '        .unwrap_or_else(|| published_server(version));',
         '    let server = for_development\n'
         '        .or_else(|| custom.clone())\n'
         '        .unwrap_or_else(|| published_server(version));\n'
         '    if server.trim().is_empty() {\n'
         '        return Err("Native mod compilation is disabled until ZUNO provides a build service or you configure a trusted HTTPS server.".into());\n'
         '    }', 1),
    ])
    build_server = root / "packaging/android/build-server.txt"
    if not build_server.is_file():
        raise PatchError("Missing packaging/android/build-server.txt.")
    build_server.write_text("\n", encoding="utf-8")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("upstream/starling"))
    args = parser.parse_args()
    try:
        apply(args.source)
    except (OSError, PatchError) as error:
        print(f"ZUNO source patch failed: {error}", file=sys.stderr)
        return 1
    print("Applied ZUNO Android identity, OAuth isolation, updater, notices and build-server patches.")
    print(f"Source: {args.source.resolve()}")
    print("This prepares source only; it does not build or validate an APK.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
