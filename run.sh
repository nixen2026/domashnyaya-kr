#!/bin/sh
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
if [ -x "$root/.venv/bin/python" ]; then
    exec "$root/.venv/bin/python" -X utf8 "$root/src/main.py" "$@"
fi
exec python3 -X utf8 "$root/src/main.py" "$@"
