---
name: weekly-owner-report
description: Turns two weeks of ad exports into a half-page report a busy business owner reads in a minute, with one thing to do. Use when someone asks for a "weekly report", "ad summary for my boss or client", "how did my ads do this week". Not for digging into one cost change (use why-cpa-changed) or testing whether an ad won (use read-ab-test).
license: MIT
---

# The weekly half page

What was spent, what came back, what changed, one thing to do. Every number comes from the script. You only write the sentences.

## What you need

Last week's and this week's campaign exports with campaign, cost and results. Sales value is optional. Or one export by day covering both weeks.

## Steps

1. Run `python3 scripts/weekly.py last_week.csv this_week.csv`, or `python3 scripts/weekly.py by_day.csv 2026-12-14` with the first day of this week.
2. If it prints `STOP`, say what to export instead.
3. Check that the campaigns use the same kind of result. A lead and a purchase can't be added; if they differ, export and report them separately.

## The one thing

The script picks it: the first rule that fits.

1. Money spent and no results at all: check tracking.
2. A campaign spent twice the cost of a result (last week's) and has none: look at it.
3. Cost per result up 25% or more: find out why. With under 30 results in a week: change nothing yet.
4. A campaign with 30 or more results costs at most 70% of the average: give it about 20% more budget. A small step shows whether the price holds.
5. Otherwise change nothing.

The 25%, 30, 20% and 70% are judgment calls, written at the top of the script so you can change them.

## Answer with

Half a page, under 150 words, no table unless asked:

- **Spent and got:** spend, results, cost per result, sales the ad platform claims.
- **Changed:** at most two sentences, the biggest movers.
- **Do this:** the script's one thing, in your words.

Say "the ad platform claims", not "we made". Say "not reported", never 0, for missing numbers. If it prints `SMALL SAMPLE`, say the changes may be luck. Don't add a second action.

## Example

> You spent $875 and got 81 results at $10.80 each. Last week was $820 and 84. One thing to do: check "Video test". It spent $140 and shows no results.

Try it: `python3 scripts/weekly.py sample/last_week.csv sample/this_week.csv`
