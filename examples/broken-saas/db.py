import sqlite3

SCHEMA = """
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, credits INTEGER DEFAULT 0);
CREATE TABLE payments (
    id INTEGER PRIMARY KEY, user_id INTEGER, plan TEXT, reference TEXT,
    amount REAL, currency TEXT, status TEXT, tx_id TEXT
);
CREATE TABLE refunds (id INTEGER PRIMARY KEY, payment_id INTEGER, amount REAL);
CREATE TABLE subscriptions (
    user_id INTEGER, plan TEXT, status TEXT, seats INTEGER,
    paid_until TEXT, provider_sub_id TEXT
);
"""


def connect():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db
