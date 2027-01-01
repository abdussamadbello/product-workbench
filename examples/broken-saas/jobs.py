from datetime import datetime

import subscriptions


def every_few_minutes(db, provider, now):
    """Small clean-up jobs."""
    db.execute("DELETE FROM payments WHERE status = 'abandoned'")


def every_night(db, provider, now):
    """Roll subscriptions over to the next month."""
    for sub in db.execute("SELECT * FROM subscriptions WHERE paid_until IS NOT NULL").fetchall():
        if datetime.fromisoformat(sub["paid_until"]) > now:
            continue
        if sub["status"] == "active":
            db.execute(
                "UPDATE subscriptions SET paid_until = ? WHERE user_id = ?",
                (subscriptions.next_period_end(now).isoformat(), sub["user_id"]),
            )
        else:
            db.execute(
                "UPDATE subscriptions SET status = 'ended' WHERE user_id = ?", (sub["user_id"],)
            )
