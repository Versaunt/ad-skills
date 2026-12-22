---
name: wasted-spend
description: Finds the searches in a Google Ads or Microsoft Advertising search terms export that cost money and brought nothing, adds up the money by shared word, and writes a negative keyword list to paste in. Use when someone asks "where am I wasting money", "which search terms should I block", "give me negative keywords", or shares a search terms report. Not for checking negatives you already have (use negative-conflicts) or for why cost per sale changed (use why-cpa-changed).
license: MIT
---

# Where is my search money going to waste?

A search term is what someone actually typed before seeing your ad. A negative keyword tells the ad platform not to show your ad for searches like that. The script does the adding up. You check the list makes sense and explain it.

## What you need

- A search terms report as CSV, 30 to 90 days, with Search term, Cost (or Spend) and Conversions. Keep the Keyword column if you can, so words you bid on are protected.
- The business name and common spellings of it. Ask for it if you don't have it. Never guess.

In Google Ads, open the search terms report and use the Download button ([Google's help page](https://support.google.com/google-ads/answer/2472708)). In Microsoft Advertising, download the search terms report.

## Steps

1. Ask: "What is your business name, and how do people misspell it?"
2. Run `python3 scripts/wasted_spend.py terms.csv --brand "north peak,northpeak"`. Use `--brand none` only if they say they have no name.
3. If it prints `STOP`, pass on the message in plain words.
4. Read every word and search in the list. Remove any that describes something they do sell, a place they serve, or a misspelling of their name. Say what you removed and why.
5. Read "Too early to judge" too. If a search there is plainly not a customer ("free", "jobs", "how to become"), list it apart as the person's call: the money doesn't prove it, the words do.
6. If it prints `SMALL SAMPLE`, say so first.

## Cutoffs

| Rule | Why |
| --- | --- |
| A word or search is flagged after 2 x the account's cost per result with no result | At the usual rate that money buys two results. Getting none happens about 1 time in 7 by luck alone, so it is a fair sign, not proof. Change with `--times` |
| A word must be in 2 or more searches | With one search, blocking the whole search is safer than blocking a word |
| A word is never blocked if it is in a search that sold, in a keyword, or in your name (singular and plural too) | Blocking it could stop sales |
| Under 15 results is a small sample | The cost per result is still unsettled |

## Match types

The list uses phrase match (`"free"`) for words and exact match (`[running shoe repair]`) for whole searches. Google's [negative keyword rules](https://support.google.com/google-ads/answer/2453972): negatives don't cover plurals or other close variants, so add those yourself. Microsoft negatives are [phrase or exact only](https://learn.microsoft.com/en-us/advertising/campaign-management-service/negativekeyword), so this list works in both.

## Answer with

1. One sentence: how much money, what share of spend, the biggest reason.
2. The word table and the paste-ready list.
3. Anything you took out, and what to check before pasting.

Keep it under 200 words. The person pastes the list; never change the account from this skill. Then suggest running negative-conflicts on the result.

## Example

> $300.00 of $1,091.00 went to searches that never sold, mostly people looking for free things or repairs.

Try it: `python3 scripts/wasted_spend.py sample/search_terms.csv --brand "north peak"`
