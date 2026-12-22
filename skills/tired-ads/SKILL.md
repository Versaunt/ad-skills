---
name: tired-ads
description: Finds Meta or TikTok ads that people have seen too often and are wearing out. Use when someone asks "are my ads tired", "is this ad fatigue", "which ads should I replace", "my ad stopped working" or "my frequency is high". Needs an export by ad and by day. Not for explaining a change in cost per result for the whole account (use why-cpa-changed) or comparing versions in a test (use read-ab-test).
license: MIT
---

# Which ads are tired?

An ad is tired when fewer people click it than in its own first good week, while people see it more often or it costs more. The script checks every ad against itself. You explain it and say what to make next.

## What you need

One CSV export with one row per ad per day, at least 14 days, 28 or more is better.

- Meta: Ads Manager, Ads tab, Breakdown by day, with ad name, impressions (views), link clicks, amount spent, frequency and results.
- TikTok: ad report split by date, with ad name, cost, impressions, clicks, frequency and conversions.
- Dates written like 2026-12-08. Frequency is how many times one person saw the ad; in a by-day export it is per day.

## Steps

1. Run `python3 scripts/tired.py ads_by_day.csv`.
2. If it prints `STOP`, say in plain words which column or setting is missing.
3. Report only what the script printed. For each tired ad, say what changed and since when if the person knows.

## Verdicts

| Verdict | Means | Do |
| --- | --- | --- |
| TIRED | Click rate down, and frequency or cost up | Make a new opening or picture for the same offer. Keep the old ad on until the new one has a week |
| WATCH | Click rate down, frequency and cost held | Nothing yet. Check again in a week |
| NEVER WORKED | No week was ever good | Not fatigue. Try a different idea or offer |
| TOO EARLY | Not enough days or views | Wait |
| FINE | Close to its first good week | Leave it |
| STOPPED | No views in the last 7 days of the file | Nothing |

## Cutoffs, and why

- **14 days and 4,000 views** before judging: one week to set the baseline, one to compare.
- **A week needs 2,000 views**: fewer gives only a handful of clicks.
- **Good week**: click rate at least three quarters of the whole file's, or 3 or more results at no more than the file's cost per result. The first such week is the ad's baseline.
- **Click rate down 20%** or more, and too big to be luck (two standard errors).
- **Frequency up 15%** or **cost up 20%**. Cost is cost per result when both weeks have 10 or more results, else cost per 1,000 views.

## Answer with

1. One sentence: how many ads are tired, and which one spends the most.
2. The script's table, tired ones only if the list is long.
3. What to make next for each tired ad, in one line.

Keep it under 200 words. A holiday season can raise cost for every ad at once; if all of them moved together, say that. Never pause or change an ad from this skill.

## Example

> One ad is tired: "Kettle demo video". Its click rate halved, from 1.80% to 0.91%, while people went from seeing it 1.08 to 1.60 times a day.

Try it: `python3 scripts/tired.py sample/ads_by_day.csv`
