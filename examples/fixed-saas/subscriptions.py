import calendar
from datetime import datetime, timedelta

from plans import GRACE_DAYS, PLANS, TRIAL_DAYS

# What each stage allows. A stage that isn't listed allows nothing.
ALLOWED = {"trial", "active", "past_due", "cancelled"}


def get(db, user_id):
    return db.execute("SELECT * FROM subscriptions WHERE user_id = ?", (user_id,)).fetchone()


def start_trial(db, user_id, now):
    first = db.execute(
        "UPDATE users SET trial_used = 1 WHERE id = ? AND trial_used = 0", (user_id,)
    ).rowcount
    if not first:
        return False
    db.execute(
        "INSERT OR REPLACE INTO subscriptions (user_id, plan, status, seats, paid_until) VALUES (?,?,?,?,?)",
        (user_id, "starter", "trial", PLANS["starter"]["seats"],
         (now + timedelta(days=TRIAL_DAYS)).isoformat()),
    )
    return True


def next_period_end(start, anchor_day=None):
    """The same day next month, or the last day if that month is shorter."""
    day = anchor_day or start.day
    year, month = (start.year + 1, 1) if start.month == 12 else (start.year, start.month + 1)
    return start.replace(year=year, month=month, day=min(day, calendar.monthrange(year, month)[1]))


def activate(db, user_id, plan, now):
    """Called only after a payment is confirmed. This is the only code that adds paid time."""
    sub = get(db, user_id)
    start, anchor = now, now.day
    if sub["status"] in ("active", "past_due", "cancelled") and sub["paid_until"]:
        start, anchor = datetime.fromisoformat(sub["paid_until"]), sub["anchor_day"]
    db.execute(
        "UPDATE subscriptions SET status='active', plan=?, seats=?, paid_until=?, anchor_day=? WHERE user_id=?",
        (plan, PLANS[plan]["seats"], next_period_end(start, anchor).isoformat(), anchor, user_id),
    )


def payment_failed(db, user_id, now):
    db.execute(
        "UPDATE subscriptions SET status = 'past_due' WHERE user_id = ? AND status = 'active'", (user_id,)
    )


def cancel(db, provider, user_id, now):
    """Stop future charges. Keep what they have already paid for."""
    sub = get(db, user_id)
    if sub["provider_sub_id"]:
        provider.cancel_subscription(sub["provider_sub_id"])
    db.execute("UPDATE subscriptions SET status = 'cancelled' WHERE user_id = ?", (user_id,))


def end(db, user_id):
    """Every road to the end comes through here, so nothing is left behind."""
    db.execute(
        "UPDATE subscriptions SET status='ended', plan=NULL, seats=0, paid_until=NULL, anchor_day=NULL "
        "WHERE user_id = ?", (user_id,)
    )


def change_plan(db, user_id, new_plan):
    db.execute(
        "UPDATE subscriptions SET plan = ?, seats = ? WHERE user_id = ?",
        (new_plan, PLANS[new_plan]["seats"], user_id),
    )


def sync(db, provider, sub_id):
    current = provider.get_subscription(sub_id)["status"]
    row = db.execute("SELECT user_id FROM subscriptions WHERE provider_sub_id = ?", (sub_id,)).fetchone()
    if current == "ended":
        end(db, row["user_id"])
    else:
        db.execute("UPDATE subscriptions SET status = ? WHERE provider_sub_id = ?", (current, sub_id))


def access_ends(sub):
    until = datetime.fromisoformat(sub["paid_until"])
    # An active customer whose renewal is late gets the same grace as a failed payment.
    return until + timedelta(days=GRACE_DAYS) if sub["status"] in ("active", "past_due") else until


def can_use(db, user_id, now):
    sub = get(db, user_id)
    if sub is None or sub["status"] not in ALLOWED or not sub["paid_until"]:
        return False
    return now < access_ends(sub)
