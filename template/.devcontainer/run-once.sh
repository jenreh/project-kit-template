#!/bin/bash
set -eu

# All Reflex modes share .web. The kernel releases this lock on exit.
exec 9>"$HOME/.reflex-run.lock"
if ! flock -n 9; then
    echo "Reflex is already running in this dev container. Stop it with Ctrl+C in the original terminal first." >&2
    exit 1
fi
exec "$@"
