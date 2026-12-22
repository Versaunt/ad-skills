---
name: break-even
description: Works out the most you can pay per sale or lead from ads without losing money, and your break-even ROAS. Use when someone asks "what CPA can I afford", "what is my break-even ROAS", "is $30 per sale profitable", "what should I pay per lead" or "what target should I set". Takes a few numbers, no file. Not for explaining why cost changed (use why-cpa-changed).
license: MIT
---

# How much can you pay for a sale?

CPA is what you pay in ads for one sale. ROAS is sales money divided by ad money. The script finds the point where ads stop paying for themselves.

## What you need

For online sales, per average order: price, product cost, shipping you pay, card fee (percent and flat), refunds (percent of orders). Optional: orders per customer including the first, and your current cost per sale.

For leads: close rate (how many of 100 leads buy) and profit per job before ads. Optional: jobs per customer and cost per lead.

Ask for anything missing, one short question. Don't fill in a typical number. A cost that doesn't exist is 0.

## Steps

1. Run one of:
   `python3 scripts/break_even.py --price 40 --cost 10 --shipping 5 --fee-pct 2.9 --fee-flat 0.30 --refunds 5 --orders 1.5 --cpa 25`
   `python3 scripts/break_even.py --close-rate 20 --job-profit 900 --cpl 60`
2. If it prints `STOP`, ask for what it names.

## How it counts

- Left per order = price after refunds, minus product, shipping and card fee.
- Most per sale = that amount. Break-even ROAS = price divided by it.
- A refunded order is counted as losing product, shipping and fee. Add `--return-cost` (what one return costs you to get back) and `--resell` (how many of 100 returned items you can sell again). Above 10% returns, ask for both: they can move the answer by a third or more.
- Repeat orders count the same as the first. That money arrives later, so say it is only safe if you can wait and the repeat number comes from your own records.
- Leads: most per lead = profit per customer times close rate.
- Rent, salaries and tax are not included.

## Answer with

1. One sentence: the most they can pay per sale or lead.
2. The script's table.
3. Whether today's cost is above or below it, and by how much. Suggest aiming below break-even, since break-even earns nothing.

Keep it under 150 words. Ad platforms report sales before refunds, and often claim more or fewer than the store saw, so compare with the store's own numbers.

## Example

> You can pay up to $21.54 for a sale, a break-even ROAS of 1.86. At $25 you lose $3.46 on the first order and only make it back if customers return.
