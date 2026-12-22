---
name: read-ab-test
description: Says whether an ad test or A/B test has a real winner or the gap is just luck, and how much more data it needs. Use when someone asks "which ad won", "is this significant", "can I turn off version B", "how long should I run this test" or pastes two or more versions with views, clicks and results. Not for ads wearing out over time (use tired-ads) or a before-and-after change in cost (use why-cpa-changed).
license: MIT
---

# Is there a winner yet?

Two versions never score the same, even when they are equally good. The script says how often luck alone would make a gap this big.

## What you need

A CSV with a version or ad name column, views (impressions or visitors), and results. Clicks, cost and date are optional. If the person pastes numbers, save them as CSV and run the script. A version with no results needs a typed 0.

## Steps

1. Ask what counts as winning, if unclear. Sales and leads beat clicks.
2. Run `python3 scripts/read_test.py test.csv`. Add `--on clicks` for clicks per view, or `--on after-click` for results per click (landing pages).
3. If it prints `STOP`, pass on the message.
4. Ask whether only one thing differs between versions, and whether they ran at the same time to the same kind of people. If not, say the result can't tell what caused the gap.

## What it prints

- **WINNER**: one version beat every other. Move the budget to it.
- **NO WINNER YET**: keep running, or pick either if the needed number is far beyond what you can afford. It may name versions that are safe to switch off.
- **TOO EARLY**: don't name a winner, don't say which one is "ahead" as if it mattered.

## Rules, and why

- **Two-proportion test**, the standard check for comparing two rates.
- **Under 5 chances in 100** of luck to call it real.
- **More versions, stricter bar**: the luck number is multiplied by the number of pairs (the Bonferroni fix), because many versions give many chances to get lucky.
- **7 days** at least when the file has dates, so every weekday is in it.
- **Every version needs enough views to expect 20 results** before anything is called.
- **More data needed** assumes today's gap is real and aims to catch it 8 times in 10.
- **Checking every day and stopping at the first win** makes false winners. Pick an end date or size first.

## Answer with

1. The verdict in one sentence.
2. The script's table.
3. What to do now, and how many more results are needed or when to look again.

Keep it under 150 words. Don't turn "luck makes this gap 3 times in 100" into "97% sure it is better"; say "very unlikely to be luck". Never change an ad from this skill.

## Example

> No winner yet. "Question opening" and "Customer quote" are too close to separate. "Price opening" is clearly behind, so you can switch it off.

Try it: `python3 scripts/read_test.py sample/test.csv`
