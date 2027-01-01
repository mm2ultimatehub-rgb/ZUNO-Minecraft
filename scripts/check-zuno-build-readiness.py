#!/usr/bin/env python3
"""Report whether the pinned upstream snapshot is ready for a ZUNO Android build.

This is intentionally a blocking audit, not an automatic rewrite. Rewriting package
names or OAuth endpoints with broad text substitutions is unsafe.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config" / "zuno-build-migration.json").read_text())
errors = []

identity = CONFIG["identity"]
for key in ("application_id", "java_package", "version"):
    if identity[key].get("status") == "blocked":
        errors.append(f"Identity migration incomplete: {key}")

for service in CONFIG["services"]:
    if service["status"] not in ("preserve", "reviewed_and_replaced", "disabled_in_zuno_build"):
        errors.append(f"Service not cleared for release: {service['id']} ({service['status']})")

print("ZUNO Minecraft build readiness")
print(f"Upstream: {CONFIG['upstream']['repository']}")
print(f"Pinned commit: {CONFIG['upstream']['commit']}")
if errors:
    print("\nBLOCKED — no distributable ZUNO APK should be built yet:")
    for item in errors:
        print(f" - {item}")
    sys.exit(1)
print("PASS — migration manifest reports all release gates cleared.")
