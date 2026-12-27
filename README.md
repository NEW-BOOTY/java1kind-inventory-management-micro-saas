# Inventory Management (micro-SaaS)

Created by Devin B. Royal

Copyright © 2026 Devin B. Royal. All Rights Reserved.

## Proprietary source snapshot

This repository contains proprietary JAVA1KIND™ source code created by Devin B. Royal. Publication of this source does not grant a licence to use, copy, modify, distribute, or create derivative works, except where a separate licence file in this repository expressly grants those rights.

Repository visibility at publication: **public**.

### Included source components

- `.` — source component `portfolio-completion-20261211/MS06-INVENTORY-MANAGEMENT` (32 files)

Runtime state, credentials, private keys, environment files, dependency directories, databases, logs, backups, and generated build caches were excluded from this snapshot.

---

## Project README

<!-- Copyright © 2026 Devin B. Royal. All Rights Reserved. -->
# Inventory Management Platform
JAVA1KIND™ white-label micro-SaaS. **Product ID:** J1K-MS-IMP-006 | **Port:** 5106 | **Version:** 1.0.0

## What it does
- Products with SKU, name, quantity, unit price, category, supplier and per-product low-stock threshold
- Categories and suppliers you create and link to products
- Stock movements in/out recorded in a movement ledger; over-stock-out, negative and invalid movements are rejected
- Dashboard with product / low-stock / supplier / category / movement counts and a low-stock list
- CSV export of active inventory (spreadsheet formula-injection escaped)
- First-run admin setup (password at least 8 characters), hashed passwords, CSRF-protected forms, binds 127.0.0.1 by default (HOST env to widen)

## Limitations
- Single-operator local-first app: one admin account created at setup; no multi-user roles, barcode scanning, purchase orders, or multi-warehouse support in this release
- No product edit/delete UI in this release; corrections are made via stock movements
- SQLite storage under DATA_DIR; no cloud sync

## Run (no Docker required)
```bash
./install.sh
./start.sh
# open http://127.0.0.1:5106 and complete the setup wizard
```
Docker is optional and never required. Env vars: `SECRET_KEY`, `BRAND_NAME`, `DATABASE_URL`, `DATA_DIR`, `PORT`, `HOST`.
<!-- Copyright © 2026 Devin B. Royal. All Rights Reserved. -->

---

Created by Devin B. Royal

Copyright © 2026 Devin B. Royal. All Rights Reserved.
