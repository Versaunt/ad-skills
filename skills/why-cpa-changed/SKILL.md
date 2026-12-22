---
name: why-cpa-changed
description: Explains why the cost per sale or lead went up or down between two periods, and which one thing caused most of it. Use when someone asks "why did my CPA go up", "why are my leads more expensive", "what changed in my ads this week", or shares two ad exports. Works with Meta, Google, TikTok and Amazon exports. Not for finding wasted keywords (use wasted-spend) or judging one ad test (use read-ab-test).
license: MIT
---

# Why did my cost per result change?

A cost per result can only move for three reasons: views got pricier, fewer people clicked, or fewer clickers bought. The script splits the change between them so the parts add up exactly. You explain it and say what to do.

## What you need

One of these, for two periods of the same length (7 days against the 7 days before is a good start):

- Two CSV exports, one per period, or one export broken down by day.
- Columns: cost, impressions, clicks, results. A campaign column makes the answer better.
- Or the same numbers from a connected ad account. Save them as CSV with those column names and run the script anyway.

If a column is missing, say which one and where to add it. Never fill it in yourself.

## Steps

1. Run `python3 scripts/why_cpa.py before.csv after.csv`, or `python3 scripts/why_cpa.py daily.csv 2026-12-08` with the first day of the second period.
2. If it prints `STOP`, pass on the message in plain words and wait for a better file.
3. Check the totals it prints against what the person sees in their ad account. If they differ, stop and find out why (time zone, different result column, a filter).
4. Take the row with the biggest share. That is the cause to talk about. Mention the others only if they are at least a third of it.
5. If it prints `SMALL SAMPLE`, say the change may be luck, before anything else.
6. Look at "Where the money went". If spend moved to a campaign that was always pricier, the mix changed and nothing broke. Say that.

## What each cause usually means

| Cause | Check first | Then |
| --- | --- | --- |
| Pricier views | A holiday or sale season, a new audience, a much bigger budget | Wait out a season; undo a sudden audience or budget change |
| Fewer clicks | The same ads running for weeks, a new ad with a weaker opening | Make new ads; keep the offer the same so you learn one thing |
| Fewer results per click | The page, price, stock, checkout, and whether tracking still counts | Test the page on a phone and place a test order before touching ads |

These are places to look, not proof. Say "check", not "this is because", until the person confirms it.

## Answer with

1. One sentence: old cost, new cost, and the main cause.
2. The script's first table.
3. Two checks to do today, in order, each with what they'd see if it is the cause.
4. What not to change yet, and when to look again.

Keep it under 200 words. Explain any ad word the first time you use it. Don't change anything in an ad account from this skill.

## Example

> Your cost per lead went from $20.00 to $30.77. Almost all of it is the page: the same share of people clicked, but far fewer left their details.

Try it: `python3 scripts/why_cpa.py sample/before.csv sample/after.csv`
