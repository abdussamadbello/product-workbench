import money
from plans import PLANS
from provider import ProviderTimeout


def refund(db, provider, payment_id, amount):
    payment = db.execute("SELECT * FROM payments WHERE id = ?", (payment_id,)).fetchone()

    # An earlier try with no reply? Finish that one. Never start a second.
    waiting = db.execute(
        "SELECT * FROM refunds WHERE payment_id = ? AND status = 'checking'", (payment_id,)
    ).fetchone()
    if waiting is None:
        already = db.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM refunds WHERE payment_id = ?", (payment_id,)
        ).fetchone()[0]
        if payment["status"] != "successful" or amount <= 0 or already + amount > payment["amount"]:
            raise ValueError("That is more than was paid")
        count = db.execute("SELECT COUNT(*) FROM refunds WHERE payment_id = ?", (payment_id,)).fetchone()[0]
        reference = f"refund-{payment_id}-{count + 1}"
        with db:  # saved before we contact anybody
            db.execute(
                "INSERT INTO refunds (payment_id, amount, reference, status) VALUES (?,?,?,'checking')",
                (payment_id, amount, reference),
            )
    else:
        amount, reference = waiting["amount"], waiting["reference"]

    try:
        provider.refund(payment["tx_id"], amount, idempotency_key=reference)
    except ProviderTimeout:
        return "checking"

    with db:
        db.execute("UPDATE refunds SET status = 'sent' WHERE reference = ?", (reference,))
        credits = PLANS[payment["plan"]]["credits"] * amount // payment["amount"]
        money.change_credits(db, payment["user_id"], -credits, reference)
    return "refunded"
