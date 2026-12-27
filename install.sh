#!/usr/bin/env bash
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
# Inventory Management Platform — Installation Script
# Product: J1K-MS-IMP-006
set -euo pipefail
PRODUCT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PRODUCT_ID="$(cat "$PRODUCT_DIR/PRODUCT-ID" 2>/dev/null || echo 'J1K-MS-IMP-006')"
DATA_DIR="${DATA_DIR:-${HOME}/.java1kind/${PRODUCT_ID}}"
mkdir -p "$DATA_DIR/logs" "$DATA_DIR/backups" "$DATA_DIR/data"
cd "$PRODUCT_DIR"
python3 -m venv "$DATA_DIR/venv"
"$DATA_DIR/venv/bin/pip" install -q -r requirements.txt
echo "Inventory Management Platform installed. Run ./start.sh to launch."
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
