---
name: is-my-agency-working
description: Reads a Google Ads or Meta change history next to results and shows what was changed, how often, by people or automation, where nothing happened, and whether busy weeks did better. Use when someone asks "is my agency doing anything", "what am I paying for", "is my freelancer working on my ads" or shares a change history. Not for why a cost went up (use why-cpa-changed).
license: MIT
---

# Is anyone working on this account?

A change history shows what was touched in the ad account. It does not show the work around it. Read both sides fairly: few changes can be exactly right.

## What you need

Two exports covering the same dates, at least 12 weeks if you can.

- **History**: Google Ads "Change history", or Meta "Activity history" in Ads Manager. Columns: date, who made the change, what changed. Download or copy it into a CSV.
- **Results**: one row per day with cost and results (sales or leads).

## Steps

1. Run `python3 scripts/changes.py history.csv results.csv`.
2. If it prints `STOP`, say what to export and wait.
3. Ask which names in the table are the agency's. Run it again with `--agency "name,name"`, so changes by the owner or front desk don't count as the agency's work. Use that second run for the answer.
4. Ask what the person agreed to pay for, if they know. Judge against that.
5. Read the gaps next to the table. A gap with steady cost per result may be fine. A gap while cost climbs is worth asking about.
6. If it prints `SMALL SAMPLE` or `No clear difference`, say so before anything else about busy weeks.

## The cutoffs, and why

| Cutoff | Reason |
| --- | --- |
| Gap: 14 days with no change by a person | A weekly or every-other-week check is a common promise |
| Busy week: more changes than the middle week | Compares the account with itself, not with a quota |
| Look at the week after | A change needs some days to show |
| 4 weeks and 30 results per side | Fewer than that and one good day flips the answer |
| 20% apart before calling it different | Weekly cost per result often swings that much on its own |

"Automatic" is judged from the name (rules, scripts, auto-apply, the platform itself). Check any name that looks wrong. A person can approve an automatic change, and a script can be the agency's own work.

## Be fair

- Never say the agency did nothing. Say what the history does not show.
- Not in the history: making ads before upload, page and tracking fixes, reports, calls, planning, and work in other tools.
- Leaving a winning campaign alone is often the right call. Constant changes can restart the platform's learning.
- Don't count changes as a score. One good new ad can matter more than forty keyword edits.
- A busy week that did worse may mean they were reacting to a bad week.

## Answer with

1. Two sentences: how often people touched the account, and the longest gap.
2. The script's two first tables, shortened if long.
3. What the busy weeks did, with its warning.
4. Five polite questions, written so they can be sent as they are, using real dates and changes. Start from these:
   - What were you watching between [date] and [date], when the history shows no changes?
   - These automatic changes are switched on: did we choose that, and do you review them?
   - What did you test in the last month, and what did you learn?
   - Is there work we can't see here, like new ads, page fixes or tracking checks?
   - What is the one thing you want to try next, and how will we know if it worked?

Don't change anything in the ad account. Don't advise firing anyone.

## Example

> People made 12 changes in 12 weeks, and none for 39 days from October 2. The platform's own suggestions kept changing things in that time. Busy weeks showed no clear difference.

Try it: `python3 scripts/changes.py sample/history.csv sample/results.csv`
