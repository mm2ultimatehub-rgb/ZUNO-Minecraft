#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SUBMODULE="$ROOT/upstream/starling"
EXPECTED="$(tr -d '[:space:]' < "$ROOT/UPSTREAM_COMMIT")"

if [[ ! -d "$SUBMODULE/.git" && ! -f "$SUBMODULE/.git" ]]; then
  echo "::error::Starling submodule is missing. Clone with --recurse-submodules or run git submodule update --init --recursive."
  exit 1
fi

ACTUAL="$(git -C "$SUBMODULE" rev-parse HEAD)"
if [[ "$ACTUAL" != "$EXPECTED" ]]; then
  echo "::error::Unexpected Starling revision. Expected $EXPECTED, got $ACTUAL"
  exit 1
fi

for required in LICENSE README.md THIRD_PARTY_NOTICES.md; do
  if [[ ! -f "$SUBMODULE/$required" ]]; then
    echo "::error::Required upstream source/notice file is missing: $required"
    exit 1
  fi
done

if ! grep -q '^Required Notice: Copyright The Starling contributors' "$SUBMODULE/LICENSE"; then
  echo "::error::Starling Required Notice was not found in LICENSE."
  exit 1
fi

echo "Starling source pin verified: $ACTUAL"
echo "Upstream license and third-party notices are present."
