#!/usr/bin/env bash
set -euo pipefail

NETWORK_NAME="olist_bi_net"
PG_CONTAINER="olist-postgres"
MB_CONTAINER="olist-metabase"
PG_VOLUME="olist_pg_data"
MB_VOLUME="olist_metabase_data"

PG_USER="${OLIST_PG_USER:-metabase}"
PG_PASSWORD="${OLIST_PG_PASSWORD:-metabase}"
PG_DB="${OLIST_PG_DB:-olist_bi}"
PG_HOST_PORT="${OLIST_PG_PORT:-5433}"

docker network inspect "${NETWORK_NAME}" >/dev/null 2>&1 || docker network create "${NETWORK_NAME}"

# Remove stopped/failed container in 'Created' state if port binding failed previously
if docker ps -a --filter "name=^/${PG_CONTAINER}$" --filter "status=created" --format '{{.Names}}' | grep -qx "${PG_CONTAINER}"; then
  docker rm "${PG_CONTAINER}" >/dev/null
fi

if ! docker ps -a --format '{{.Names}}' | grep -qx "${PG_CONTAINER}"; then
  docker run -d \
    --name "${PG_CONTAINER}" \
    --network "${NETWORK_NAME}" \
    -e POSTGRES_USER="${PG_USER}" \
    -e POSTGRES_PASSWORD="${PG_PASSWORD}" \
    -e POSTGRES_DB="${PG_DB}" \
    -p "${PG_HOST_PORT}:5432" \
    -v "${PG_VOLUME}:/var/lib/postgresql/data" \
    postgres:16
else
  docker start "${PG_CONTAINER}" >/dev/null
fi

if ! docker ps -a --format '{{.Names}}' | grep -qx "${MB_CONTAINER}"; then
  docker run -d \
    --name "${MB_CONTAINER}" \
    --network "${NETWORK_NAME}" \
    -p 3000:3000 \
    -v "${MB_VOLUME}:/metabase-data" \
    -e MB_DB_FILE=/metabase-data/metabase.db \
    metabase/metabase:latest
else
  docker start "${MB_CONTAINER}" >/dev/null
fi

echo "PostgreSQL running on localhost:${PG_HOST_PORT} (container: ${PG_CONTAINER}:5432)"
echo "Metabase running on http://localhost:3000 (container: ${MB_CONTAINER})"

