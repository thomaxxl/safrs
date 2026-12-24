#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python_bin="${PYTHON_BIN:-python3.12}"
"$python_bin" -m venv .venv
mkdir -p tmp
if [[ -n ${SAFRS_SOURCE:-} ]]; then
    safrs="${SAFRS_SOURCE}[fastapi]"
elif [[ . -ef ../../safrs_playbook/starter && -f ../../safrs/__init__.py ]]; then
    safrs='../../[fastapi]'
else
    safrs='safrs[fastapi]==3.3.0'
fi
.venv/bin/python -m pip install -q -r backend/requirements.txt "$safrs"
.venv/bin/python -m pip check
client=tmp/safrs-jsonapi-client
ref=4dc5299ad7c0415eeb278bf2a93dc02e621b8c26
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
