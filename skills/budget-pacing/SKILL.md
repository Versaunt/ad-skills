---
name: budget-pacing
description: Says whether this month's ad spend is on track, over or under, how much can be spent per day for the rest of the month, and the day the money runs out. Use when someone asks "am I on pace", "will I blow my budget", "how much can I spend per day", or shares daily spend with a monthly budget. Works with any ad platform. Not for why cost per sale changed (use why-cpa-changed).
license: MIT
---

# Will this month's budget last?

Pacing means comparing how fast you are spending with how much is left.

## What you need

- A CSV with one row per day (per campaign is fine), with Day or Date and Cost or Spend. Export from the 1st of the month through yesterday. Dates like 2026-12-31 are safest; 12/31/2026 is read as month first.
- The budget for the month, and today's date. Ask if you don't have them.

If several platforms share one budget, put them in one file.

## Steps

1. Run `python3 scripts/pacing.py daily.csv --budget 3000 --today 2026-12-22`.
2. If it prints `STOP`, pass on the message in plain words.
3. Pass on any `CHECK` or `SMALL SAMPLE` line before the verdict.
4. Ask whether a sale or holiday is coming before suggesting a cut.

## Cutoffs

| Rule | Why |
| --- | --- |
| Pace is the average of the last 7 finished days | It covers every weekday once and reacts to recent changes |
| Today is left out of the math | An unfinished day would make the pace look low |
| Within 5% of budget is on track | Daily spend swings more than that on its own |

## If the ads are on Google

Google can spend up to [2 times your daily budget on one day, and up to 30.4 times it in a month](https://support.google.com/google-ads/answer/10486637). If you change a budget mid-month, the rest of the month is paced on the new daily budget times the days left. So set daily budgets that add up to the "daily amount left". Campaigns with a total budget work differently; check the account.

## Answer with

1. One sentence: on track, over or under, and by how much.
2. The daily amount left, and the run-out date if there is one.
3. One thing to do today. Lower the weakest campaign first if you know which it is.

Keep it under 150 words. Never change a budget from this skill.

## Example

> You are heading for $3,810 on a $3,000 budget. Spend $69 a day from today, or the money runs out on December 26.

Try it: `python3 scripts/pacing.py sample/daily_spend.csv --budget 3000 --today 2026-12-22`
