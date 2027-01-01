"""One test for each subscription rule. Run with APP=broken-saas or APP=fixed-saas."""
import unittest
from datetime import datetime, timedelta

from helpers import NOW, add_user, app, new_world, send


class Subscriptions(unittest.TestCase):
    def setUp(self):
        self.db, self.provider = new_world()
        self.subs = app("subscriptions")

    def active(self, plan="starter"):
        user = add_user(self.db)
        self.db.execute(
            "INSERT INTO subscriptions (user_id, plan, status, seats, paid_until, provider_sub_id) "
            "VALUES (?,?,'active',?,?,'sub_1')",
            (user, plan, app("plans").PLANS[plan]["seats"], datetime(2027, 2, 15).isoformat()))
        self.provider.subscriptions["sub_1"] = {"status": "active", "will_charge_again": True}
        return user

    def test_01_an_unknown_stage_gets_no_access(self):
        user = self.active()
        self.db.execute("PRAGMA ignore_check_constraints = ON")
        self.db.execute("UPDATE subscriptions SET status = 'unpaid'")
        self.assertFalse(self.subs.can_use(self.db, user, NOW))

    def test_02_access_stops_when_paid_time_runs_out(self):
        user = self.active()
        self.assertFalse(self.subs.can_use(self.db, user, datetime(2027, 6, 1)))

    def test_03_no_access_before_the_first_payment(self):
        user = add_user(self.db)
        app("checkout").start_checkout(self.db, user, {"plan": "team"})
        self.assertFalse(self.subs.can_use(self.db, user, NOW))

    def test_04_one_trial_each(self):
        user = add_user(self.db)
        self.subs.start_trial(self.db, user, NOW)
        later = NOW + timedelta(days=20)
        app("jobs").every_night(self.db, self.provider, later)
        self.subs.start_trial(self.db, user, later)
        self.assertFalse(self.subs.can_use(self.db, user, later))

    def test_05_no_payment_means_no_new_month(self):
        self.active()
        app("jobs").every_night(self.db, self.provider, datetime(2027, 2, 16))
        paid_until = self.db.execute("SELECT paid_until FROM subscriptions").fetchone()[0]
        self.assertEqual(paid_until, datetime(2027, 2, 15).isoformat())

    def test_06_a_failed_card_is_not_the_end(self):
        user = self.active()
        send(self.db, self.provider, "evt_1", "payment.failed", user_id=user)
        self.assertTrue(self.subs.can_use(self.db, user, datetime(2027, 2, 16)))
        self.assertFalse(self.subs.can_use(self.db, user, datetime(2027, 3, 16)))

    def test_07_cancelling_stops_charges_and_keeps_paid_time(self):
        user = self.active()
        self.subs.cancel(self.db, self.provider, user, NOW)
        self.assertFalse(self.provider.subscriptions["sub_1"]["will_charge_again"])
        self.assertTrue(self.subs.can_use(self.db, user, datetime(2027, 2, 14)))
        self.assertFalse(self.subs.can_use(self.db, user, datetime(2027, 2, 16)))

    def test_08_the_ending_leaves_nothing_behind(self):
        user = add_user(self.db)
        self.subs.start_trial(self.db, user, NOW)
        app("jobs").every_night(self.db, self.provider, NOW + timedelta(days=20))
        sub = self.subs.get(self.db, user)
        self.assertEqual((sub["status"], sub["plan"], sub["seats"], sub["paid_until"]), ("ended", None, 0, None))

    def test_09_a_new_plan_brings_its_own_limits(self):
        user = self.active("team")
        self.subs.change_plan(self.db, user, "starter")
        self.assertEqual(self.subs.get(self.db, user)["seats"], 2)

    def test_10_months_are_not_30_days(self):
        self.assertEqual(self.subs.next_period_end(datetime(2027, 1, 31)), datetime(2027, 2, 28))
        self.assertEqual(self.subs.next_period_end(datetime(2027, 3, 15)), datetime(2027, 4, 15))

    def test_11_an_old_message_cannot_undo_a_new_one(self):
        user = self.active()
        self.provider.subscriptions["sub_1"]["status"] = "ended"
        send(self.db, self.provider, "evt_2", "subscription.updated", subscription_id="sub_1", status="ended")
        send(self.db, self.provider, "evt_1", "subscription.updated", subscription_id="sub_1", status="active")
        self.assertEqual(self.subs.get(self.db, user)["status"], "ended")

    def test_12_pages_and_code_make_the_same_promise(self):
        page = app("pages").pricing_page()
        self.assertIn(f"{app('plans').TRIAL_DAYS} days", page)
        self.assertIn(str(app("plans").PLANS["team"]["price"] // 100), page)


if __name__ == "__main__":
    unittest.main()
