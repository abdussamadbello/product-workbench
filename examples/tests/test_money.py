"""One test for each money rule. Run with APP=broken-saas or APP=fixed-saas."""
import unittest

from helpers import NOW, add_user, app, new_world, send


class Money(unittest.TestCase):
    def setUp(self):
        self.db, self.provider = new_world()

    def checkout(self, **form):
        return app("checkout").start_checkout(self.db, add_user(self.db), {"plan": "starter", **form})

    def credits(self):
        return self.db.execute("SELECT credits FROM users").fetchone()[0]

    def paid(self):
        order = self.checkout()
        tx = self.provider.pay(order["reference"], 1000, "USD")
        send(self.db, self.provider, "evt_1", "payment.succeeded", reference=order["reference"], tx_id=tx)
        return tx

    def test_01_amounts_are_exact(self):
        self.assertEqual(app("money").to_minor("19.99", "USD"), 1999)

    def test_02_looking_never_changes_the_amount(self):
        self.checkout()
        first = app("money").show_payment(self.db, 1)
        self.assertEqual(app("money").show_payment(self.db, 1), first)

    def test_03_currencies_have_different_decimals(self):
        self.assertEqual(app("money").to_minor("500", "JPY"), 500)
        self.assertEqual(app("money").to_minor("1.234", "KWD"), 1234)

    def test_04_parts_add_up_to_the_total(self):
        self.assertEqual(sum(app("money").split(1000, 3)), 1000)

    def test_05_the_server_sets_the_price(self):
        self.assertEqual(self.checkout(amount=1)["amount"], 1000)

    def test_06_a_short_payment_buys_nothing(self):
        order = self.checkout()
        tx = self.provider.pay(order["reference"], 1, "USD")
        send(self.db, self.provider, "evt_1", "payment.succeeded", reference=order["reference"], tx_id=tx)
        self.assertEqual(self.credits(), 0)

    def test_07_a_forged_message_is_refused(self):
        order = self.checkout()
        tx = self.provider.pay(order["reference"], 1000, "USD")
        code = send(self.db, self.provider, "evt_1", "payment.succeeded", signature="forged",
                    reference=order["reference"], tx_id=tx)
        self.assertEqual((code, self.credits()), (400, 0))

    def test_08_the_same_message_twice_counts_once(self):
        tx = self.paid()
        ref = self.provider.transactions[tx]["reference"]
        send(self.db, self.provider, "evt_1", "payment.succeeded", reference=ref, tx_id=tx)
        self.assertEqual(self.credits(), 100)

    def test_08b_two_messages_at_the_same_moment_count_once(self):
        """The second message arrives while the first is still asking the payment company."""
        order = self.checkout()
        tx = self.provider.pay(order["reference"], 1000, "USD")
        details = {"reference": order["reference"], "tx_id": tx}
        verify, arrived = self.provider.verify, []

        def slow_verify(tx_id):
            if not arrived:
                arrived.append(True)
                send(self.db, self.provider, "evt_2", "payment.succeeded", **details)
            return verify(tx_id)

        self.provider.verify = slow_verify
        send(self.db, self.provider, "evt_1", "payment.succeeded", **details)
        if not arrived:  # this app never asks, so send the second message now
            send(self.db, self.provider, "evt_2", "payment.succeeded", **details)
        self.assertEqual(self.credits(), 100)

    def test_09_a_retried_refund_is_sent_once(self):
        tx = self.paid()
        self.provider.lose_next_refund_reply = True
        for _ in range(2):
            try:
                app("refunds").refund(self.db, self.provider, 1, 400)
            except Exception:
                pass
        self.assertEqual(self.provider.refunded_total(tx), 400)

    def test_10_a_lost_message_is_found_later(self):
        order = self.checkout()
        self.provider.pay(order["reference"], 1000, "USD")  # and no message ever arrives
        app("jobs").every_few_minutes(self.db, self.provider, NOW)
        self.assertEqual(self.credits(), 100)

    def test_11_a_refund_takes_back_what_was_given(self):
        self.paid()
        app("refunds").refund(self.db, self.provider, 1, 1000)
        self.assertEqual(self.credits(), 0)
        with self.assertRaises(ValueError):
            app("refunds").refund(self.db, self.provider, 1, 1)

    def test_12_revenue_counts_only_money_that_arrived(self):
        self.paid()
        self.db.execute("INSERT INTO payments (user_id, plan, reference, amount, currency, status) "
                        "VALUES (1, 'team', 'x', 5000, 'USD', 'failed')")
        self.db.execute("INSERT INTO payments (user_id, plan, reference, amount, currency, status) "
                        "VALUES (1, 'team', 'y', 700, 'EUR', 'successful')")
        self.assertEqual(app("reports").revenue(self.db), {"USD": 1000, "EUR": 700})


if __name__ == "__main__":
    unittest.main()
