#!/usr/bin/env bash
set -euo pipefail

docker compose down -v --remove-orphans
rm -f mosquitto/config/passwd
echo "Ambiente encerrado e volumes removidos."
