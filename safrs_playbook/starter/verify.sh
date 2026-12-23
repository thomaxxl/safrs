#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export TEST_DB="$work/browser.sqlite"
PYTHONPATH=backend .venv/bin/python -m unittest discover -s tests -v
cd frontend
npm run build
npm test
