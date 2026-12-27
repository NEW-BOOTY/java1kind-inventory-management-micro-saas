#!/usr/bin/env bash
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
# Inventory Management Platform — Start Script
set -euo pipefail
PRODUCT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PRODUCT_ID="$(cat "$PRODUCT_DIR/PRODUCT-ID" 2>/dev/null || echo 'J1K-MS-IMP-006')"
DATA_DIR="${DATA_DIR:-${HOME}/.java1kind/${PRODUCT_ID}}"
PORT="${PORT:-5106}"
export FLASK_APP="$PRODUCT_DIR/src/app.py"
export DATA_DIR
export PORT
if [ ! -x "$DATA_DIR/venv/bin/python" ]; then echo "Run ./install.sh first." >&2; exit 1; fi
mkdir -p "$DATA_DIR"
if [ -z "${SECRET_KEY:-}" ]; then
  if [ ! -s "$DATA_DIR/secret_key" ]; then
    "$DATA_DIR/venv/bin/python3" -c 'import secrets; print(secrets.token_hex(32))' > "$DATA_DIR/secret_key"
    chmod 600 "$DATA_DIR/secret_key"
  fi
  SECRET_KEY="$(cat "$DATA_DIR/secret_key")"
fi
export SECRET_KEY
export DATABASE_URL="${DATABASE_URL:-sqlite:///$DATA_DIR/app.db}"
"$DATA_DIR/venv/bin/python" "$PRODUCT_DIR/src/app.py" &
echo $! > "$DATA_DIR/app.pid"
echo "Inventory Management Platform started on http://127.0.0.1:$PORT (PID: $(cat $DATA_DIR/app.pid))"
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
