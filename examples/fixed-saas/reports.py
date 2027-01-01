def revenue(db):
    """Money that arrived, less money sent back, for each currency on its own."""
    rows = db.execute("""
        SELECT p.currency, SUM(p.amount) - COALESCE(SUM(r.total), 0) AS total
        FROM payments p
        LEFT JOIN (SELECT payment_id, SUM(amount) AS total FROM refunds GROUP BY payment_id) r
            ON r.payment_id = p.id
        WHERE p.status = 'successful' GROUP BY p.currency
    """)
    return {row["currency"]: row["total"] for row in rows}
