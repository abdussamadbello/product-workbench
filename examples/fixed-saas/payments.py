"""One place that decides a payment is real. The webhook, the return page and the
scheduled check all come here."""
import money
import subscriptions
from plans import PLANS


def confirm(db, provider, tx_id, now):
    tx = provider.verify(tx_id)
    payment = db.execute(
        "SELECT * FROM payments WHERE reference = ?", (tx["reference"],)
    ).fetchone()
    if payment is None or tx["status"] != "successful":
        return "not paid"
    if tx["amount"] != payment["amount"] or tx["currency"] != payment["currency"]:
        db.execute("UPDATE payments SET status = 'needs review' WHERE id = ? AND status = 'pending'",
                   (payment["id"],))
        return "needs review"

    with db:  # all of this happens, or none of it
        claimed = db.execute(
            "UPDATE payments SET status = 'successful', tx_id = ? WHERE id = ? AND status = 'pending'",
            (tx_id, payment["id"]),
        ).rowcount
        if not claimed:
            return "already handled"
        money.change_credits(db, payment["user_id"], PLANS[payment["plan"]]["credits"],
                             f"payment {payment['id']}")
        subscriptions.activate(db, payment["user_id"], payment["plan"], now)
    return "paid"
