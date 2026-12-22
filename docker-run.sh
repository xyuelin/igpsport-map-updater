#!/usr/bin/env bash
set -euo pipefail

IMAGE="${IMAGE:-binavi-map-compiler}"

if [ "$#" -lt 1 ]; then
    echo "Usage: ./docker-run.sh <extracted-binavi-package-dir>" >&2
    exit 1
fi

BINAVI_DIR="$1"
shift

if [ "$#" -gt 0 ]; then
    echo "Error: unknown argument '$1'" >&2
    exit 1
fi

if [ ! -d "$BINAVI_DIR" ]; then
    echo "Error: '$BINAVI_DIR' is not a directory." >&2
    exit 1
fi

BINAVI_ABS="$(cd "$BINAVI_DIR" && pwd)"

mkdir -p download tmp output packages

docker run --rm \
    --user "$(id -u):$(id -g)" \
    -e JAVA_TMP_DIR="${JAVA_TMP_DIR:-/work/tmp}" \
    -e JAVA_XMS="${JAVA_XMS:-}" \
    -e JAVA_XMX="${JAVA_XMX:-}" \
    -v "$BINAVI_ABS:/work/input" \
    -v "$PWD/download:/work/download" \
    -v "$PWD/tmp:/work/tmp" \
    -v "$PWD/output:/work/output" \
    -v "$PWD/packages:/work/packages" \
    "$IMAGE" uv run python build_binavi_package.py /work/input
