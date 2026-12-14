#!/bin/sh
set -eu
cd "$(dirname "$0")"
if ! docker info >/dev/null 2>&1; then
    echo "Start Docker with Linux containers and try again." >&2
    exit 1
fi
docker compose build bridge
docker compose run --rm setup "$@"
if [ "${1:-}" = "--replace" ]; then
    docker compose down
fi
echo "Starting SkyBlock. The first run can take several minutes."
if ! docker compose up -d --wait --wait-timeout 480; then
    echo "Inspect docker compose logs --tail 15 bridge tunnel or run sh start.sh --replace to change settings." >&2
    exit 1
fi
echo 'Ready. Open https://chatgpt.com/plugins and choose + > Add custom MCP server > Tunnel.'
echo 'Select your tunnel, choose No authentication, then create and install the plugin.'
echo 'You can close this window. Keep Docker running. To stop, run docker compose down.'
