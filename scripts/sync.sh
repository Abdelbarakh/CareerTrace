#!/usr/bin/env bash
# Run only under the account that owns the existing local OAuth tokens.
set -euo pipefail
umask 077
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
since="${1:-2023-01-01}"
if [[ $# -gt 1 || ! "$since" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
    printf 'Usage: %s [YYYY-MM-DD]\n' "$0" >&2
    exit 2
fi
python="$root/.venv/bin/python"
if [[ ! -x "$python" ]]; then
    printf 'Create the virtual environment and install requirements first.\n' >&2
    exit 1
fi
"$python" -c 'from datetime import date; import sys; date.fromisoformat(sys.argv[1])' "$since"
exec "$python" "$root/tracker.py" sync --since "$since"
