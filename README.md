# Ad skills

**15 free AI skills for anyone paying for ads. A script does the math. The AI explains it.**

Ask an AI "where am I wasting money?" and it will add up your spreadsheet in its head. Sometimes it's wrong, and it always sounds sure. These skills hand the counting to a small tested script, so the numbers are right and the AI only does the talking.

- **Nothing to connect.** Works from a plain export of Google, Meta, TikTok or Amazon ads. No account, no key.
- **Never guesses.** If a column is missing, it stops and says what to export.
- **Says when it's luck.** Small samples are called small before any advice.
- **Can't touch your ads.** Every skill only reads.
- **Written for owners.** You don't need to know what CPA means. It tells you.

## What it looks like

```
> why did my leads get so expensive this week?

Your cost per lead went from $20.00 to $30.77. Almost all of it is the page:
the same share of people clicked, but far fewer left their details.

| What moved           | Before | After  | Change | Share of the cost change |
| Results per click    | 3.57%  | 2.41%  | -33%   | +$9.86 |
| Price of 1,000 views | $16.67 | $17.54 | +5%    | +$1.28 |
| Click rate           | 2.33%  | 2.37%  | +2%    | -$0.37 |
```

And from the roast:

> **All about you.** Seven mentions of yourself and zero of the person holding the phone. This isn't an ad, it's a diary with a button.

## Install

**Claude Code**

```bash
claude plugin marketplace add Versaunt/ad-skills
claude plugin install ad-skills@ad-skills
```

**Claude on the web or desktop:** download a skill's folder as a zip and add it as a custom skill in settings. Each folder works alone.

**Codex, Cursor and others that read SKILL.md:** copy the folders in `skills/` to wherever your tool keeps its skills.

**No AI at all:** the scripts run by themselves. `python3 skills/wasted-spend/scripts/wasted_spend.py export.csv --brand "your name"`

## The skills

| Ask | Skill | Give it |
| --- | --- | --- |
| **Where's my money going?** | | |
| Which searches cost money and never sold? | [wasted-spend](skills/wasted-spend) | Search terms export |
| Am I blocking searches that do sell? | [negative-conflicts](skills/negative-conflicts) | Negative list and search terms |
| Will my budget last the month? | [budget-pacing](skills/budget-pacing) | Daily spend and your budget |
| What's the most I can pay for a sale? | [break-even](skills/break-even) | A few numbers |
| **What happened?** | | |
| Why did my cost per lead go up? | [why-cpa-changed](skills/why-cpa-changed) | Two periods |
| Which ads are worn out? | [tired-ads](skills/tired-ads) | Export by ad and day |
| Did version B really win? | [read-ab-test](skills/read-ab-test) | Views, clicks and results per version |
| Why doesn't the ad platform match my store? | [numbers-dont-match](skills/numbers-dont-match) | Orders and platform claims by day |
| What should I know this week, in a minute? | [weekly-owner-report](skills/weekly-owner-report) | Two weekly exports |
| Is my agency doing anything? | [is-my-agency-working](skills/is-my-agency-working) | Change history |
| **Is this ad any good?** | | |
| Roast my ad | [roast-my-ad](skills/roast-my-ad) | The ad |
| Will it get rejected? | [ad-rule-check](skills/ad-rule-check) | The ad |
| What do customers say I should advertise? | [brief-from-reviews](skills/brief-from-reviews) | Reviews |
| Does my Google ad fit? | [search-ad-length-check](skills/search-ad-length-check) | Headlines and descriptions |
| Are my links tagged right? | [utm-check](skills/utm-check) | A list of links |

Every skill has a made-up sample, so you can try it before using your own data.

## Is the math right?

```bash
python3 -m unittest discover tests
```

Each sample has a problem planted in it. The tests check that the script finds it, gives the right number, leaves the healthy rows alone, and stops on a broken file. Python 3.9 or newer, nothing to install.

Every cutoff is written in its SKILL.md with the reason. Disagree with one? Change it, or open an issue and say why.

## What it won't do

It can't see your account, so it only knows what's in the export. It won't change anything for you. The rule check isn't legal advice, and only the platform decides what gets approved.

## Add a skill

Read [STANDARD.md](STANDARD.md), copy `skills/why-cpa-changed`, and open a pull request with a sample and a test. An export that breaks a script is just as useful: open an issue with the header row and a few made-up lines, never real customer data.

## Who made this

The people behind [GaaS](https://trygaas.com), an AI that makes and runs your ads for you. You don't need it for anything here.

Looking for a way to connect AI to your ad accounts? See [awesome-ads-mcp](https://github.com/Versaunt/awesome-ads-mcp), our list of every option we could find, including our competitors.

MIT license.
