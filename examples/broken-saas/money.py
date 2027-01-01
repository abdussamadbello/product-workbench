def to_minor(text, currency):
    """Turn "19.99" into the number we send to the payment company."""
    return int(float(text) * 100)


def split(total, people):
    """Share an amount between people."""
    return [round(total / people) for _ in range(people)]


def show_payment(db, payment_id):
    """What the billing page prints for one payment."""
    row = db.execute("SELECT * FROM payments WHERE id = ?", (payment_id,)).fetchone()
    amount = row["amount"] / 100
    db.execute("UPDATE payments SET amount = ? WHERE id = ?", (amount, payment_id))
    return f"{row['currency']} {amount:,.2f}"
