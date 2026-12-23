#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export API_PORT="${API_PORT:-5656}"
export UI_PORT="${UI_PORT:-5173}"
.venv/bin/python - "$API_PORT" "$UI_PORT" <<'PORTS'
import socket
import sys
for port in sys.argv[1:]:
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", int(port)))
PORTS
.venv/bin/python -m uvicorn app:app --app-dir backend --host 127.0.0.1 --port "$API_PORT" &
api=$!
cleanup() {
    trap - EXIT INT TERM
    if [[ -n ${ui:-} ]]; then kill "$ui" 2>/dev/null || true; fi
    kill "$api" 2>/dev/null || true
    wait || true
}
trap cleanup EXIT
trap 'exit 130' INT TERM
for ((i=0;i<100;i++)); do
    kill -0 "$api" || exit 1
    if curl -fs "http://127.0.0.1:$API_PORT/ui/admin/admin.yaml" >/dev/null; then break; fi
    sleep .2
done
curl -fsS "http://127.0.0.1:$API_PORT/ui/admin/admin.yaml" >/dev/null
cd frontend
node node_modules/vite/bin/vite.js --host 127.0.0.1 --port "$UI_PORT" --strictPort &
ui=$!
while kill -0 "$api" && kill -0 "$ui"; do sleep 1; done
exit 1
