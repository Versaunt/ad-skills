---
name: numbers-dont-match
description: Compares store orders with the sales an ad platform claims, day by day, and explains the gap. Use when someone says "Meta says more sales than Shopify", "Google conversions don't match my orders", "is my tracking broken" or "why are the numbers different". Not for why cost per sale changed (use why-cpa-changed).
license: MIT
---

# Why don't the numbers match?

They rarely do. What matters is whether the gap holds steady or just changed, and whether some days lost tracking.

## What you need

The same days from both, 28 is good, at least 14 to judge whether a gap is new.

- Store: an order export (one row per order or item, with date and order number), or a table with Day and Orders. Remove test and cancelled orders first.
- Ad platform: an export by day with purchases, from one platform, set to the purchase result only.

## Steps

1. Run `python3 scripts/mismatch.py store.csv platform.csv`.
2. If it prints `STOP`, say what to export.
3. Explain the result: STEADY, NEW or CAN'T TELL, then each day to check.
4. For a day that may have dropped, ask what changed: website, checkout, tracking code, cookie banner, or an ad pause. A paused ad looks the same as lost tracking.

The platform claims only orders it credits to ads, so claiming fewer than the store is normal. No level of gap is "correct"; look for change.

## Normal reasons for a gap

Help pages opened 2026-12-22. Platforms change these, so check the link.

- **Seen, not clicked.** Meta can count a sale within 1 day of someone only seeing the ad ([Meta attribution settings](https://www.facebook.com/business/help/460276478298895)). Google leaves these out of "Conversions" but has them in "All conversions" ([Google](https://support.google.com/google-ads/answer/6270625)).
- **Attribution window**, how long after an ad a sale still counts. Meta: click windows of 1 or 7 days (same Meta page). Google: set per conversion action, 30 days by default ([Google](https://support.google.com/google-ads/answer/3123169)).
- **Which day.** Google's main column uses the click's day, not the sale's; the "by conv. time" columns use the sale's ([Google](https://support.google.com/google-ads/answer/6270625)). TikTok uses the day the ad was seen or clicked ([TikTok](https://ads.tiktok.com/help/article/conversion-discrepancies)). Meta's developer page shows a sale can be dated either way ([Meta](https://developers.facebook.com/documentation/ads-commerce/marketing-api/reference/ad-account/insights)).
- **Time zone.** The ad account's day may start at a different hour than the store's ([Meta](https://www.facebook.com/business/help/754049591334898), [Google](https://support.google.com/google-ads/answer/17006726), [TikTok](https://ads.tiktok.com/help/article/about-reporting-discrepancies-between-tiktok-ads-manager-and-mmps)).
- **Refunds.** Google takes a returned sale off only if you send it an adjustment ([Google](https://support.google.com/google-ads/answer/7686447)). For Meta and TikTok I found no such page, so compare orders before refunds.
- **Blockers and devices.** Ad blockers can stop the tracking code, and platforms match people across devices in their own way ([Meta](https://www.facebook.com/business/help/147965221941551)).

## Cutoffs, and why

- **Usual day** is the middle value of claimed divided by orders.
- **Dropped**: under 40% of usual, when at least 5 claims were expected.
- **Double counting**: claims over 120% of store orders, or twice usual, with at least 5 claims.
- **New gap**: the last 7 ordinary days differ by 25% or more, and by more than luck.

## Answer with

One sentence on the gap, the days to check, and the two or three reasons that fit. Under 200 words. Don't edit tracking or ads from this skill.

## Example

> The platform claims about two of every three orders, and that has held steady. December 9 is different: 34 orders, 2 claimed. Check what changed on the site that day.

Try it: `python3 scripts/mismatch.py sample/store.csv sample/platform.csv`
