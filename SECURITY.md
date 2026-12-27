<!-- Copyright © 2026 Devin B. Royal. All Rights Reserved. -->
# Security — Inventory Management Platform
- Passwords hashed with Werkzeug PBKDF2; setup requires at least 8 characters
- Flask-Login session authentication; CSRF tokens on all POST forms; SameSite=Lax session cookie
- Binds 127.0.0.1 by default (set HOST explicitly to widen); SECRET_KEY persisted under DATA_DIR by start.sh
- SQLite stored in ~/.java1kind/J1K-MS-IMP-006/ (or DATA_DIR)
<!-- Copyright © 2026 Devin B. Royal. All Rights Reserved. -->
