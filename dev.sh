#!/bin/sh
# Run the site for local development.
# Production must set SECRET_KEY itself; this script only makes up a throwaway
# key when none is set, so sessions and CSRF tokens end when the server stops.
set -eu
cd "$(dirname "$0")"
if [ -z "${SECRET_KEY:-}" ]; then
    SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
    export SECRET_KEY
    echo "SECRET_KEY is not set: using a random key for this run only." >&2
fi
exec python3 run.py
