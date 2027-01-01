from decimal import Decimal

# Decimal places for the currencies we accept. Anything else is refused, not guessed.
# Check each one against the payment company's own list: some differ from the ISO standard.
DECIMALS = {"USD": 2, "EUR": 2, "GBP": 2, "NGN": 2, "JPY": 0, "KWD": 3}


def to_minor(text, currency):
    """Turn "19.99" into 1999, exactly."""
    scaled = Decimal(text) * (10 ** DECIMALS[currency])
    if scaled != scaled.to_integral_value():
        raise ValueError(f"{text} has too many decimal places for {currency}")
    return int(scaled)


def show(amount, currency):
    places = DECIMALS[currency]
    return f"{currency} {Decimal(amount) / (10 ** places):,.{places}f}"


def split(total, people):
    """Share an amount so the parts always add up. The first few get the spare cents."""
    share, spare = divmod(total, people)
    return [share + 1 if i < spare else share for i in range(people)]


def show_payment(db, payment_id):
    row = db.execute("SELECT * FROM payments WHERE id = ?", (payment_id,)).fetchone()
    return show(row["amount"], row["currency"])


def change_credits(db, user_id, amount, reason):
    """The only place credits change. The same reason can't be used twice."""
    added = db.execute(
        "INSERT OR IGNORE INTO credit_changes (user_id, amount, reason) VALUES (?,?,?)",
        (user_id, amount, reason),
    ).rowcount
    if added:
        db.execute("UPDATE users SET credits = credits + ? WHERE id = ?", (amount, user_id))
