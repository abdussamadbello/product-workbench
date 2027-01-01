import hmac
import json

import payments
import subscriptions
from provider import sign


def handle_webhook(db, provider, body, signature, now):
    if not hmac.compare_digest(sign(body), signature or ""):
        return 400
    event = json.loads(body)
    data = event["data"]

    if event["type"] == "payment.succeeded":
        payments.confirm(db, provider, data["tx_id"], now)
    elif event["type"] == "payment.failed":
        subscriptions.payment_failed(db, data["user_id"], now)
    elif event["type"] == "subscription.updated":
        # The message may be old. Ask for the state as it is now.
        subscriptions.sync(db, provider, data["subscription_id"])
    return 200
