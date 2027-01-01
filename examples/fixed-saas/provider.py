"""A pretend payment company. It keeps everything in memory and never uses the network."""
import hashlib
import hmac
import json

SECRET = "test-secret"


class ProviderTimeout(Exception):
    """The request may or may not have worked. The caller can't tell."""


class FakeProvider:
    def __init__(self):
        self.transactions = {}
        self.refunds = {}
        self.subscriptions = {}
        self.lose_next_refund_reply = False

    def pay(self, reference, amount, currency, status="successful"):
        tx_id = f"tx_{len(self.transactions) + 1}"
        self.transactions[tx_id] = {
            "id": tx_id, "reference": reference, "amount": amount,
            "currency": currency, "status": status,
        }
        return tx_id

    def verify(self, tx_id):
        return dict(self.transactions[tx_id])

    def find_by_reference(self, reference):
        return [dict(t) for t in self.transactions.values() if t["reference"] == reference]

    def refund(self, tx_id, amount, idempotency_key=None):
        key = idempotency_key or f"auto_{len(self.refunds) + 1}"
        self.refunds.setdefault(key, {"tx_id": tx_id, "amount": amount})
        if self.lose_next_refund_reply:
            self.lose_next_refund_reply = False
            raise ProviderTimeout()
        return dict(self.refunds[key])

    def refunded_total(self, tx_id):
        return sum(r["amount"] for r in self.refunds.values() if r["tx_id"] == tx_id)

    def get_subscription(self, sub_id):
        return dict(self.subscriptions[sub_id])

    def cancel_subscription(self, sub_id):
        self.subscriptions[sub_id]["will_charge_again"] = False


def sign(body: str) -> str:
    return hmac.new(SECRET.encode(), body.encode(), hashlib.sha256).hexdigest()


def event(event_id, kind, **data):
    return json.dumps({"id": event_id, "type": kind, "data": data})
