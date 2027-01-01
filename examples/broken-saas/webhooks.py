import json

import subscriptions
from plans import PLANS


def handle_webhook(db, provider, body, signature, now):
    event = json.loads(body)
    data = event["data"]

    if event["type"] == "payment.succeeded":
        payment = db.execute(
            "SELECT * FROM payments WHERE reference = ?", (data["reference"],)
        ).fetchone()
        db.execute(
            "UPDATE payments SET status = 'successful', tx_id = ? WHERE id = ?",
            (data["tx_id"], payment["id"]),
        )
        db.execute(
            "UPDATE users SET credits = credits + ? WHERE id = ?",
            (PLANS[payment["plan"]]["credits"], payment["user_id"]),
        )
        subscriptions.activate(db, payment["user_id"], payment["plan"], now)

    elif event["type"] == "payment.failed":
        subscriptions.payment_failed(db, data["user_id"], now)

    elif event["type"] == "subscription.updated":
        db.execute(
            "UPDATE subscriptions SET status = ? WHERE provider_sub_id = ?",
            (data["status"], data["subscription_id"]),
        )
    return 200
