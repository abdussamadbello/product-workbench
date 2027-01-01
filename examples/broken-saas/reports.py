def revenue(db):
    """The number at the top of the dashboard."""
    return db.execute("SELECT SUM(amount) FROM payments").fetchone()[0]
