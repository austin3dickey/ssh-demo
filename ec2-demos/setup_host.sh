#!/usr/bin/env bash
# Run on the EC2 host from this directory: installs Postgres (listening on localhost only, the
# Ubuntu default), creates a "clinic" database owned by the current user, seeds it with synthetic
# patient data, and installs the Python environment.
set -euo pipefail

cd "$(dirname "$0")"

sudo apt-get update
sudo apt-get install -y postgresql

role_exists=$(sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname = '$USER'")
if [ "$role_exists" != "1" ]; then
  sudo -u postgres createuser "$USER"
fi
# Demo-only password for the Data Connections "User & Password" form. Postgres only listens on
# localhost and the instance is in a private subnet, so nothing off the host can use it.
sudo -u postgres psql -c "ALTER ROLE \"$USER\" WITH LOGIN PASSWORD 'demo'"

db_exists=$(sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname = 'clinic'")
if [ "$db_exists" != "1" ]; then
  sudo -u postgres createdb --owner "$USER" clinic
fi

psql -v ON_ERROR_STOP=1 --dbname clinic --file seed.sql

if ! command -v uv >/dev/null; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
uv sync

echo "Done. Tables in clinic:"
psql --dbname clinic -c '\dt+'
