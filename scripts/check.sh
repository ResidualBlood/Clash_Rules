#!/usr/bin/env bash
set -eu

cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
python3 scripts/gen_noad.py --check
exec python3 scripts/check.py
