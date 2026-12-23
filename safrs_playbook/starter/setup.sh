#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python_bin="${PYTHON_BIN:-python3.12}"
"$python_bin" -m venv .venv
mkdir -p tmp
if [[ -n ${SAFRS_SOURCE:-} ]]; then
    source_path="$SAFRS_SOURCE"
else
    ref=495974a5fe9b3fcd23f24c7f11883537ce9f7e2c
    source_path=$(mktemp -d "$PWD/tmp/safrs.XXXXXXXX")
    trap 'rm -rf "$source_path"' EXIT
    git clone --quiet --no-checkout https://github.com/thomaxxl/safrs.git "$source_path"
    git -C "$source_path" checkout -q --detach "$ref"
    git -C "$source_path" apply "$PWD/backend/safrs-fastapi.patch"
fi
.venv/bin/python -m pip install -q -r backend/requirements.txt "$source_path"
client=tmp/safrs-jsonapi-client
ref=2c478a419dd67b6c7eb6dda21be0622debef6050
if [[ ! -d "$client/.git" ]]; then
    git clone --quiet https://github.com/thomaxxl/safrs-jsonapi-client.git "$client"
    git -C "$client" checkout -q --detach "$ref"
fi
if [[ $(git -C "$client" rev-parse HEAD) != "$ref" ]]; then
    echo "Expected client $ref. Move $client aside and rerun setup." >&2
    exit 1
fi
patch="$PWD/frontend/safrs-jsonapi-client.patch"
if ! git -C "$client" apply --reverse --check "$patch" 2>/dev/null; then
    git -C "$client" apply --check "$patch"
    git -C "$client" apply "$patch"
fi
(cd "$client" && npm ci --no-audit --no-fund && npm run build)
(cd frontend && npm ci --no-audit --no-fund)
