#!/bin/bash
set -e

SERVICES="backend frontend"

if [ $# -gt 0 ]; then
  SERVICES="$*"
fi

echo "Reconstruindo: $SERVICES"
docker compose build $SERVICES
docker compose up -d $SERVICES
echo "Concluído."
