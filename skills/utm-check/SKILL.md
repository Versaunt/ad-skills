---
name: utm-check
description: Checks the tracking tags (utm) on a list of ad or email links for missing, misspelled or mixed-case tags, double question marks, spaces, and one campaign written several ways, then prints fixed links. Use when someone asks "check my UTMs", "why is my campaign split into two rows in analytics", "are these tracking links right", or pastes a list of tagged links. Not for checking ad text length (use search-ad-length-check).
license: MIT
---

# Are my tracking links right?

UTM tags are the bits after the `?` in a link that tell your analytics where a visitor came from. A small typo makes a new row, or loses the visit's source.

## What you need

Links in a `.txt` file, one per line, or a CSV with a column named URL, Final URL, Link or Landing page.

## Steps

1. If the links were pasted in chat, save them to a `.txt` file, one per line.
2. Run `python3 scripts/utm_check.py links.txt`.
3. If it prints `STOP`, pass on the message in plain words.
4. For missing tags, ask what the value should be. Never invent one.
5. Read the values for things a script can't know, such as `fb` and `facebook` used for the same place, or a typo inside a campaign name.
6. Tell them to open one fixed link and check the page loads before replacing live ones.

## Rules

| Rule | Why |
| --- | --- |
| `utm_source`, `utm_medium`, `utm_campaign` are required | Google says to [always use these three](https://support.google.com/analytics/answer/10917952) |
| Lowercase values | Values are [case sensitive](https://support.google.com/analytics/answer/10917952), so `Facebook` and `facebook` are two rows |
| Spaces become `_` | A space turns into `%20` or breaks the link |
| Names that differ only by `-`, `_`, spaces or capitals are one campaign | The most used spelling wins |
| `utm_id` and values in `{ }` are left as written | IDs and platform placeholders must not change |

Changing a live tag starts a new row in analytics from that day. Old data stays under the old name. Editing an ad's link may also send it back to review.

## Answer with

1. One sentence: how many links are wrong and the most common mistake.
2. The problem table and fixed links.
3. Anything still needing an answer from them.

Keep it short. Never edit live ads from this skill.

## Example

> 4 of 6 links have a problem. Your winter campaign is written two ways, so analytics would show it twice.

Try it: `python3 scripts/utm_check.py sample/links.csv`
