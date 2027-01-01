import sqlite3

SCHEMA = """
CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, credits INTEGER NOT NULL DEFAULT 0,
    trial_used INTEGER NOT NULL DEFAULT 0);
CREATE TABLE payments (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, plan TEXT NOT NULL,
    reference TEXT NOT NULL UNIQUE,
    amount INTEGER NOT NULL CHECK (amount >= 0), -- smallest unit, such as cents
    currency TEXT NOT NULL, status TEXT NOT NULL, tx_id TEXT UNIQUE
);
CREATE TABLE refunds (
    id INTEGER PRIMARY KEY, payment_id INTEGER NOT NULL, amount INTEGER NOT NULL CHECK (amount > 0),
    reference TEXT NOT NULL UNIQUE, status TEXT NOT NULL
);
CREATE TABLE credit_changes ( -- never edited: one row for every change, and why
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, amount INTEGER NOT NULL,
    reason TEXT NOT NULL UNIQUE
);
CREATE TABLE subscriptions (
    user_id INTEGER PRIMARY KEY, plan TEXT, status TEXT NOT NULL
        CHECK (status IN ('incomplete','trial','active','past_due','cancelled','ended')),
    seats INTEGER, paid_until TEXT, anchor_day INTEGER, provider_sub_id TEXT
);
"""


def connect():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db
