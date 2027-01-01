"""Every price, limit and trial length lives here. Pages and code both read it."""
PLANS = {
    "starter": {"price": 1000, "currency": "USD", "seats": 2, "credits": 100},
    "team": {"price": 5000, "currency": "USD", "seats": 10, "credits": 500},
}
TRIAL_DAYS = 7
GRACE_DAYS = 7
