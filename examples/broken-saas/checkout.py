import uuid

from plans import PLANS


def start_checkout(db, user_id, form):
    """The browser posts the chosen plan and amount here."""
    plan = PLANS[form["plan"]]
    reference = uuid.uuid4().hex
    amount = form.get("amount", plan["price"])
    db.execute(
        "INSERT INTO payments (user_id, plan, reference, amount, currency, status) VALUES (?,?,?,?,?,?)",
        (user_id, form["plan"], reference, amount, plan["currency"], "pending"),
    )
    db.execute(
        "INSERT INTO subscriptions (user_id, plan, status, seats) VALUES (?,?,?,?)",
        (user_id, form["plan"], "active", plan["seats"]),
    )
    return {"reference": reference, "amount": amount, "currency": plan["currency"]}
