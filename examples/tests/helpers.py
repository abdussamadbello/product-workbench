import importlib
import os
import sys
from datetime import datetime
from pathlib import Path

APP = os.environ.get("APP", "fixed-saas")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / APP))

NOW = datetime(2027, 1, 15, 9, 0)


def app(name):
    return importlib.import_module(name)


def new_world():
    return app("db").connect(), app("provider").FakeProvider()


def add_user(db):
    return db.execute("INSERT INTO users (email, credits) VALUES ('ada@example.com', 0)").lastrowid


def send(db, provider, event_id, kind, signature=None, **data):
    body = app("provider").event(event_id, kind, **data)
    return app("webhooks").handle_webhook(db, provider, body, signature or app("provider").sign(body), NOW)
