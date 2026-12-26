# Demo Shop — corrected application logging package

This package contains two isolated lab builds for the IRIC Logging, Auditing
and Intrusion Detection project:

- `app.py` — intentionally vulnerable SQL queries for the approved lab demo.
- `app_secure.py` — parameterized-query version for the before/after comparison.
- `audit_logging.py` — shared sanitized JSONL event logger.
- `init_db.py` — creates a disposable SQLite database with synthetic data.

Never expose either build to the Internet. Run it only on the team’s isolated
lab VM/network. The vulnerable build is intentionally unsafe.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Use a disposable password only for the lab account.
export DEMOSHOP_TEST_PASSWORD='choose-a-disposable-lab-password'
python3 init_db.py
```

Prepare the shared log destination when using Yahya’s web VM:

```bash
sudo install -d -m 0750 /var/log/demoshop
sudo touch /var/log/demoshop/app.log
sudo chown "$USER":"$USER" /var/log/demoshop/app.log
export DEMOSHOP_LOG_PATH=/var/log/demoshop/app.log
```

Start one build at a time:

```bash
python3 app.py
# or, for the secure comparison:
python3 app_secure.py
```

If the shared directory is not prepared, the application falls back to
`instance/app.log` and prints the chosen path without writing credentials.

## Logging contract

The application writes one JSON object per line. Login POSTs produce exactly
one `LOGIN_SUCCESS` or `LOGIN_FAILED` record after the authentication decision.
Other requests produce a sanitized `HTTP_REQUEST` record. Records contain:

- UTC `timestamp`
- generated `event_id`
- `application`, `event`, `source_ip`, `method`, and route `path`
- `outcome`, actual `status_code`, and `test: true`

Passwords, cookies, tokens, request values, raw request bodies, and SQL
statements are never written to the application log. The direct peer address is
used; untrusted forwarding headers are ignored.

## Evidence workflow

### C1 — redacted login event pair

Use a disposable account for one successful sign-in and one mistyped password.
Inspect the log before sharing it:

```bash
grep -E 'LOGIN_SUCCESS|LOGIN_FAILED' /var/log/demoshop/app.log
```

Confirm that the two records have different event IDs and contain no password,
cookie, token, request body, or SQL text. Send only the two sanitized JSON lines
to Amine and Abdelhaq.

### C2 — normal remote visit

From Hamza’s VM `192`, visit Yahya’s private Apache address once. Record the UTC
time and confirm the request appears in Apache’s access log and in the central
collector. The app record uses only the route path, not the query string.

### C3 — separate security evidence

Keep brute-force/SSH simulation separate from web-login outcomes. For SQL
injection, use only instructor-approved sanitized evidence and identify which
trusted component reported it. A search request or database error alone does
not prove injection. Keep the vulnerable build off the shared monitoring host.

## Resetting the disposable database

Running `init_db.py` resets the local SQLite database. Do not include
`instance/shop.db`, `instance/app.log`, `access.log`, `venv/`, or credentials in
the package shared with the team.
