#!/usr/bin/env bash
set -euo pipefail

if [ ! -f .env ]; then
  MINIO_PASS=$(openssl rand -base64 24 | tr -dc 'A-Za-z0-9' | head -c 24)
  MQTT_PASS=$(openssl rand -base64 24 | tr -dc 'A-Za-z0-9' | head -c 24)

  cat > .env <<ENVEOF
MINIO_ROOT_USER=clinsense_minio
MINIO_ROOT_PASSWORD=${MINIO_PASS}
MQTT_USER=clinsense_device
MQTT_PASSWORD=${MQTT_PASS}
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
AWS_DEFAULT_REGION=us-east-1
LOCALSTACK_ENDPOINT=http://127.0.0.1:4566
MINIO_ENDPOINT=http://127.0.0.1:9000
ENVEOF
  echo ".env gerado com senhas aleatorias."
fi

set -a
source .env
set +a

mkdir -p mosquitto/config
if [ ! -f mosquitto/config/passwd ]; then
  HOST_PWD=$(pwd -W 2>/dev/null || pwd)
  MSYS_NO_PATHCONV=1 docker run --rm -v "${HOST_PWD}/mosquitto/config:/mosquitto/config" eclipse-mosquitto:2 \
    sh -c "mosquitto_passwd -b -c /mosquitto/config/passwd '${MQTT_USER}' '${MQTT_PASSWORD}' && chmod 644 /mosquitto/config/passwd"
  echo "Arquivo de senha do Mosquitto gerado."
fi

docker compose up -d --wait
docker compose ps
