#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python3 -m py_compile contracts/*.py
python3 scripts/verify_bundle.py
python3 -m pytest "$@"
