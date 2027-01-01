import uuid

from plans import PLANS


def start_checkout(db, user_id, form):
    """The browser chooses a plan. The server decides what it costs."""
    plan = PLANS[form["plan"]]
    reference = uuid.uuid4().hex
    db.execute(
        "INSERT INTO payments (user_id, plan, reference, amount, currency, status) VALUES (?,?,?,?,?,?)",
        (user_id, form["plan"], reference, plan["price"], plan["currency"], "pending"),
    )
    db.execute(
        "INSERT OR IGNORE INTO subscriptions (user_id, plan, status) VALUES (?,?,'incomplete')",
        (user_id, form["plan"]),
    )
    return {"reference": reference, "amount": plan["price"], "currency": plan["currency"]}
