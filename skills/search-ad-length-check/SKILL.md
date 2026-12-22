---
name: search-ad-length-check
description: Checks Google responsive search ad headlines and descriptions for lines over the character limit, near-duplicates, too few lines, all caps and repeated words, then rewrites only the lines that fail. Use when someone asks "do my headlines fit", "check my search ad copy", "character count for Google ads", or shares headlines and descriptions. Not for link tags (use utm-check).
license: MIT
---

# Will my search ad text fit?

A responsive search ad is a set of headlines and descriptions that Google mixes and matches.

## What you need

A CSV with columns `Headline 1`, `Headline 2`, ..., `Description 1`, ... (one ad per row), or a text file with lines like `Headline: Warm winter boots` and `Description: ...`.

## Steps

1. Run `python3 scripts/ad_length.py ads.csv`.
2. If it prints `STOP`, pass on the message in plain words.
3. Rewrite only the lines in the table. Leave passing lines alone. Keep the same offer and facts; don't invent prices, discounts or claims.
4. Put the new lines in a copy of the file and run it again. Repeat until it prints `PASS`, or explain why a line stays (a brand name in capitals, for example).

## Rules

| Rule | Where it comes from |
| --- | --- |
| Headlines up to 30 characters, 3 to 15 per ad | [Google's responsive search ad help](https://support.google.com/google-ads/answer/7684791) |
| Descriptions up to 90 characters, 2 to 4 per ad | Same page |
| Chinese, Japanese and Korean characters count as 2 | Same page |
| `{KeyWord:Boots}` is counted as `Boots` | The [default word](https://support.google.com/google-ads/answer/2454041) shows when a keyword can't |
| No gimmicky capitals, punctuation or repetition | Google's [editorial policy](https://support.google.com/adspolicy/answer/6021546) |

The script's own cutoffs, which are stricter or simpler than Google's review:

- Near-duplicate: 85% the same letters, or the same words in another order. Lines that close give Google nothing new to try.
- Shouting: a word of 4 or more capital letters. Shorter ones are often real abbreviations.
- Repeated words are checked inside one line. Google also objects to repetition across lines, so read the set as a whole.

Passing here does not mean Google will approve the ad.

## Answer with

1. One sentence: how many lines fail and the main reason.
2. A table: old line, new line, new length (from the second run).
3. Whether it now passes.

Keep it short. Never publish or edit an ad from this skill.

## Example

> 4 lines need work. "Waterproof Boots For Winter Hiking" is 34 characters; "Waterproof Hiking Boots" is 23.

Try it: `python3 scripts/ad_length.py sample/ads.csv`
