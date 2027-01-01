def refund(db, provider, payment_id, amount):
    payment = db.execute("SELECT * FROM payments WHERE id = ?", (payment_id,)).fetchone()
    provider.refund(payment["tx_id"], amount)
    db.execute("INSERT INTO refunds (payment_id, amount) VALUES (?, ?)", (payment_id, amount))
    return "refunded"
