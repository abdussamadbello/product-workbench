import payments
import subscriptions


def every_few_minutes(db, provider, now):
    """Ask about every payment we are still waiting for."""
    for row in db.execute("SELECT reference FROM payments WHERE status = 'pending'").fetchall():
        for tx in provider.find_by_reference(row["reference"]):
            payments.confirm(db, provider, tx["id"], now)


def every_night(db, provider, now):
    """End what has run out. This job never adds paid time."""
    for sub in db.execute("SELECT * FROM subscriptions WHERE paid_until IS NOT NULL").fetchall():
        if now >= subscriptions.access_ends(sub):
            subscriptions.end(db, sub["user_id"])
