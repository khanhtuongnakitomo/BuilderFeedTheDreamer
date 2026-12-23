#!/bin/sh
set -eu
cd "$(dirname "$0")"
export VIRTUAL_ENV="$PWD/.venv/linux"
export PATH="$VIRTUAL_ENV/bin:$PATH"
export GIT_CEILING_DIRECTORIES="${GIT_CEILING_DIRECTORIES:-$VIRTUAL_ENV}"
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
export HARBOR_TELEMETRY=0 LITELLM_LOCAL_MODEL_COST_MAP=True
if [ ! -x "$VIRTUAL_ENV/bin/track2" ] || [ ! -f kit/track2.json ]; then
    echo "Run sh ./setup.sh first to install Track 2." >&2
    exit 1
fi
cd kit
case "${1:-}" in
    v1)
        if [ "$#" -gt 1 ]; then
            echo "Use run --help for custom options." >&2
            exit 2
        fi
        if [ ! -f .env.team ]; then
            echo "Add api-keys.json and rerun sh ./setup.sh before using V1." >&2
            exit 1
        fi
        set -- run -p tasks/examples/d4.tong-tien-hoa-don.s0008 --agent-import-path team.agent:V1Agent -n 1
        ;;
    "")
        echo "Shortcut: sh ./track2.sh v1 runs one D4 example using V Pro."
        set -- --help
        ;;
esac
case "${2:-}:${3:-}" in
    --help:*|-h:*|*:--help|*:-h) exec "$VIRTUAL_ENV/bin/track2" "$@" ;;
esac
case "$1" in
    doctor|run|batch)
        if ! docker version --format '{{.Server.Version}}' >/dev/null 2>&1; then
            echo "Cannot reach the Docker daemon. Check docker version and WSL integration." >&2
            exit 1
        fi
        ;;
esac
exec "$VIRTUAL_ENV/bin/track2" "$@"
