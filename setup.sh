#!/bin/sh
set -eu
if ! command -v uv >/dev/null 2>&1; then
    echo "Install uv first: https://docs.astral.sh/uv/getting-started/installation/" >&2
    exit 1
fi
cd "$(dirname "$0")"
exec uv run --no-project --no-env-file --python 3.12 scripts/setup.py
