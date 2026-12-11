#!/bin/sh
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$root${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1

case "${1:-}" in
    assemble) shift; exec python3 -m src.assembler "$@" ;;
    test) shift; exec python3 -m unittest discover -s "$root/tests" -v "$@" ;;
    *) echo "Использование: $0 {assemble|test}" >&2; exit 2 ;;
esac
