#!/usr/bin/env bash
set -euo pipefail

LAMBDA_CIDS=$(docker ps -aq --filter "name=clinsense-localstack-lambda")
if [ -n "${LAMBDA_CIDS}" ]; then
  docker rm -f ${LAMBDA_CIDS}
fi

docker compose down -v --remove-orphans
docker volume prune -f
rm -f mosquitto/config/passwd
echo "Ambiente encerrado e volumes removidos."
