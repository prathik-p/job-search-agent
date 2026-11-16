#!/bin/bash
# Runs once, on the first start with an empty Postgres volume.
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
  CREATE EXTENSION IF NOT EXISTS vector;
  CREATE DATABASE ${N8N_DB:-n8n};
EOSQL
