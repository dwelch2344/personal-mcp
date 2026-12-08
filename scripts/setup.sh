#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
umask 077
[ -f accounts.toml ] || cp accounts.example.toml accounts.toml
[ -f .env.bluesky_personal ] || cp .env.bluesky.example .env.bluesky_personal
[ -f .env.mastodon_personal ] || cp .env.mastodon.example .env.mastodon_personal
python3 configure.py
docker compose -f compose.generated.json --profile gateway build
printf '%s\n' 'Edit accounts.toml and account .env files, then run scripts/mcp-stdio.sh via your MCP client.'
