from datetime import timedelta

from plans import PLANS, TRIAL_DAYS


def get(db, user_id):
    return db.execute("SELECT * FROM subscriptions WHERE user_id = ?", (user_id,)).fetchone()


def start_trial(db, user_id, now):
    db.execute("DELETE FROM subscriptions WHERE user_id = ?", (user_id,))
    db.execute(
        "INSERT INTO subscriptions (user_id, plan, status, seats, paid_until) VALUES (?,?,?,?,?)",
        (user_id, "starter", "trial", PLANS["starter"]["seats"],
         (now + timedelta(days=TRIAL_DAYS)).isoformat()),
    )


def next_period_end(start):
    return start + timedelta(days=30)


def activate(db, user_id, plan, now):
    db.execute(
        "UPDATE subscriptions SET status = 'active', plan = ?, seats = ?, paid_until = ? WHERE user_id = ?",
        (plan, PLANS[plan]["seats"], next_period_end(now).isoformat(), user_id),
    )


def payment_failed(db, user_id, now):
    db.execute("UPDATE subscriptions SET status = 'ended' WHERE user_id = ?", (user_id,))


def cancel(db, provider, user_id, now):
    db.execute("UPDATE subscriptions SET status = 'ended' WHERE user_id = ?", (user_id,))


def change_plan(db, user_id, new_plan):
    db.execute("UPDATE subscriptions SET plan = ? WHERE user_id = ?", (new_plan, user_id))


def can_use(db, user_id, now):
    sub = get(db, user_id)
    return sub is not None and sub["status"] != "ended"
