"""The most you can pay for a sale or a lead without losing money.

Online sales:
  break_even.py --price 40 --cost 10 --shipping 5 --fee-pct 2.9 --fee-flat 0.30 --refunds 5 [--return-cost 6] [--resell 80] [--orders 1.5] [--cpa 25]
Leads:
  break_even.py --close-rate 20 --job-profit 900 [--orders 1] [--cpl 60]

--return-cost: what you pay to get one return back. --resell: how many of 100 returned items you can sell again.
Percentages are whole numbers: 2.9 means 2.9%. Type 0 for a cost you don't have.
"""
import math
import re
import sys

from adcsv import BadInput, currency, money, run, table

SALES = ["price", "cost", "shipping", "fee-pct", "fee-flat", "refunds"]
LEADS = ["close-rate", "job-profit"]


def parse(args):
    known = [*SALES, *LEADS, "return-cost", "resell", "orders", "cpa", "cpl"]
    currency["sign"] = next((c for a in args for c in a if c in "£€₹¥"), "$")
    got = {}
    if len(args) % 2:
        raise BadInput(__doc__)
    for flag, text in zip(args[::2], args[1::2]):
        name = flag[2:]
        if not flag.startswith("--") or name not in known:
            raise BadInput(f"don't know '{flag}'. {__doc__}")
        try:
            n = float(re.sub("[$£€₹¥]", "", text).replace(",", "").replace("%", ""))
        except ValueError:
            n = math.nan
        if not (math.isfinite(n) and n >= 0):
            raise BadInput(f"{flag} needs a number that is 0 or more, not '{text}'.")
        got[name] = n
    wanted = LEADS if "close-rate" in got or "job-profit" in got else SALES
    missing = [f"--{f}" for f in wanted if f not in got]
    if missing:
        raise BadInput(f"still need {', '.join(missing)}. Ask for the number; don't guess it.")
    return got


def per_order(a):
    """Money left from one order after refunds, product, shipping and card fees, before ads."""
    fees = a["price"] * a["fee-pct"] / 100 + a["fee-flat"]
    returned = a["refunds"] / 100
    back = returned * (a.get("resell", 0) / 100 * a["cost"] - a.get("return-cost", 0))
    return a["price"] * (1 - returned) - a["cost"] - a["shipping"] - fees + back


def leads(a):
    close = a["close-rate"] / 100
    if not 0 < close <= 1:
        raise BadInput("--close-rate must be above 0 and at most 100.")
    customer = a["job-profit"] * a.get("orders", 1)
    print(f"Close rate used: {a['close-rate']:g}% ({close * 100:g} of every 100 leads buy).\n")
    rows = [["Profit per customer before ads", money(customer)], ["Most you can pay per customer", money(customer)],
            ["Most you can pay per lead", money(customer * close)]]
    if "cpl" in a:
        rows += [["Your cost per lead", money(a["cpl"])], ["What that makes each customer cost", money(a["cpl"] / close)],
                 ["Left per customer after ads", money(customer - a["cpl"] / close)]]
    print(table(["Number", "Amount"], rows))


def sales(a):
    if a["refunds"] >= 100 or a["price"] <= 0:
        raise BadInput("--price must be above 0 and --refunds under 100.")
    left, orders = per_order(a), a.get("orders", 1)
    if orders < 1:
        raise BadInput("--orders is orders per customer including the first, so it is at least 1.")
    if left <= 0:
        print(f"You lose {money(-left)} on every order before paying for ads. No ad can fix that: change price or costs first.")
        return
    roas = lambda most: f"{a['price'] / most:.2f}"
    rows = [["Left from one order before ads", money(left)], ["Most you can pay per sale (first order pays it back)", money(left)],
            ["Break-even ROAS", roas(left)]]
    if orders > 1:
        rows += [[f"Most per new customer, counting {orders:g} orders", money(left * orders)], ["Break-even ROAS, counting repeats", roas(left * orders)]]
    if "cpa" in a:
        rows += [["Your cost per sale", money(a["cpa"])], ["Left on the first order", money(left - a["cpa"])]]
        if orders > 1:
            rows.append(["Left after repeat orders", money(left * orders - a["cpa"])])
    print(table(["Number", "Amount"], rows))
    print("\nBefore rent, salaries and tax. A refunded order is counted as losing the shipping and fee, and the product unless it can be sold again.")
    if a["refunds"] > 10 and not {"return-cost", "resell"} & set(a):
        print("ASK: with this many returns, who pays return postage and whether items can be resold move the answer a lot. Add --return-cost and --resell.")


def main():
    a = parse(sys.argv[1:])
    (leads if "close-rate" in a else sales)(a)


if __name__ == "__main__":
    run(main)
