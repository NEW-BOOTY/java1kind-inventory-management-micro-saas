#!/usr/bin/env bash
# Copyright © Devin B. Royal. All Rights Reserved.
# Inventory Management Platform — Uninstall Script
set -euo pipefail
PRODUCT_ID="J1K-MS-IMP-006"
DATA_DIR="${HOME}/.java1kind/${PRODUCT_ID}"
./stop.sh 2>/dev/null || true
rm -rf "$DATA_DIR"
echo "Inventory Management Platform uninstalled."
# Copyright © Devin B. Royal. All Rights Reserved.
