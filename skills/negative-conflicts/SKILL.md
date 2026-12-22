---
name: negative-conflicts
description: Finds negative keywords that are blocking a keyword you bid on or a search that already sold, and says how to fix each one. Use when someone asks "are my negatives blocking good traffic", "why did my clicks drop after adding negatives", "check my negative keyword list", or shares a negative list with keywords or search terms. Not for finding new negatives to add (use wasted-spend).
license: MIT
---

# Are my negative keywords blocking sales?

A negative keyword stops your ad from showing. One that is too wide quietly turns away buyers.

## What you need

- The negative keywords: CSV with a "Negative keyword" or "Keyword" column, plus Match type, Campaign and Ad group if you have them. A `.txt` list, one per line, also works. `[word]` means exact and `"word"` means phrase.
- What should still get through: a search terms report with Conversions (only searches that sold are checked), or a keyword export.

A search terms report only shows searches your ad appeared on, so use dates from before the negatives were added, or also check the keyword export.

## Steps

1. Run `python3 scripts/negative_conflicts.py negatives.csv search_terms.csv`. Add `--microsoft` for Microsoft Advertising, where a negative with no match type is phrase match.
2. If it prints `STOP`, pass on the message in plain words.
3. Run it a second time against the keyword export if you have one.
4. If a negative is on a shared list or at account level, it applies everywhere. Ask, because the file may not show it.

## The match rules it uses

From Google's [negative keyword help page](https://support.google.com/google-ads/answer/2453972):

| Negative | Blocks a search that | Still allows |
| --- | --- | --- |
| Broad `running shoes` | has all the words, in any order | `running shoe` |
| Phrase `"running shoes"` | has the words together, in order | `shoes running` |
| Exact `[running shoes]` | is exactly those words | `blue running shoes` |

- Negatives don't match close variants: plurals and synonyms are separate. Google does cover misspellings and capitals; the script can't check misspellings.
- A negative past the 16th word of a long search does not block it.
- Microsoft supports [phrase and exact negatives only](https://learn.microsoft.com/en-us/advertising/campaign-management-service/negativekeyword).

## How the fix is chosen

It suggests the widest narrower type that stops blocking everything that sold: phrase, then exact. If none does, remove the negative. A fix can let some unwanted searches back in, so say that.

"Results at risk" counts past sales from the blocked searches. It is what could be lost, not a proven loss.

## Answer with

1. One sentence: how many negatives are in the way, and the worst one.
2. The table.
3. Which to change today, and to look again in 2 weeks.

Keep it under 200 words. The person makes the changes; this skill never edits an account.

## Example

> Your negative "trail" is blocking "trail running shoes", which sold 8 times. Change it to the exact match [trail].

Try it: `python3 scripts/negative_conflicts.py sample/negatives.csv sample/search_terms.csv`
