#!/usr/bin/env python3
"""Finish safe UI/runtime handling for disabled upstream-owned services."""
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

replace_once(
    "packaging/android/java/com/mm2ultimatehub/zunominecraft/StarlingActivity.java",
    '"Use Starling' + chr(39) + 's"',
    '"Clear server"',
    "native mod server dialog label",
)

print("Applied empty-updater handling and removed the Starling-default server button.")
