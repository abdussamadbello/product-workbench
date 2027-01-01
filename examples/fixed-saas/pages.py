from money import show
from plans import PLANS, TRIAL_DAYS


def pricing_page():
    prices = " ".join(
        f"{name.title()} is {show(p['price'], p['currency'])} a month." for name, p in PLANS.items()
    )
    return f"{prices} Try either one free for {TRIAL_DAYS} days."
