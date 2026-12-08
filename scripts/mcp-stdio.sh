#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 configure.py >&2
if python3 -c 'import json,sys; sys.exit(not bool(json.load(open("gateway.generated.json"))))'; then
  docker compose -f compose.generated.json up -d >&2
fi
exec docker compose -f compose.generated.json run --rm -T --no-deps --quiet-build gateway
