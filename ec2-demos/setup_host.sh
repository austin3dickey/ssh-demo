#!/usr/bin/env bash
# Run on the EC2 host from this directory: installs Postgres (listening on localhost only, the
# Ubuntu default), creates a "sharks" database owned by the current user, installs the Python
# environment, and loads the Australian Shark-Incident Database into it (see load_data.py).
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

db_exists=$(sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname = 'sharks'")
if [ "$db_exists" != "1" ]; then
  sudo -u postgres createdb --owner "$USER" sharks
fi

if ! command -v uv >/dev/null; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi
uv sync
uv run python load_data.py

echo "Done. Tables in sharks:"
psql --dbname sharks -c '\dt+'
