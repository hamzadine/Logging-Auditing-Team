"""Create the disposable Demo Shop database with synthetic lab data.

Set DEMOSHOP_TEST_PASSWORD before running this script if you want a known
password for the disposable test account. The admin password is generated from
DEMOSHOP_ADMIN_PASSWORD or randomly and is never printed or written to logs.
"""

import os
from pathlib import Path
import secrets
import sqlite3


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "instance" / "shop.db"
test_password = os.environ.get("DEMOSHOP_TEST_PASSWORD") or secrets.token_urlsafe(16)
admin_password = os.environ.get("DEMOSHOP_ADMIN_PASSWORD") or secrets.token_urlsafe(24)

DB_PATH.parent.mkdir(parents=True, exist_ok=True)
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.executescript("""
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS products;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password TEXT NOT NULL,
    is_admin INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    price REAL NOT NULL
);
""")

cur.executemany(
    "INSERT INTO users (username, password, is_admin) VALUES (?, ?, ?)",
    [("testuser", test_password, 0), ("admin", admin_password, 1)],
)
cur.executemany(
    "INSERT INTO products (name, description, price) VALUES (?, ?, ?)",
    [
        ("USB Cable", "1m USB-C charging cable", 4.99),
        ("Wireless Mouse", "2.4GHz wireless mouse", 12.50),
        ("Mechanical Keyboard", "RGB mechanical keyboard", 45.00),
        ("Webcam", "1080p USB webcam", 29.99),
        ("Router", "Dual-band Wi-Fi 6 router", 59.90),
    ],
)
conn.commit()
conn.close()

print(f"Database created at {DB_PATH}")
print("Seeded synthetic users: testuser (normal) and admin (admin)")
print("Passwords were supplied through the environment or generated locally; they were not printed.")
