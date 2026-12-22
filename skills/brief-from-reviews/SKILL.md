---
name: brief-from-reviews
description: Turns customer reviews into an ad brief - the words customers use, the problem before, the moment it worked, the objections, and five ad angles each with a hook, a real quoted line and a first frame. Use when someone says "make ad ideas from my reviews", "what do my customers actually say", "I don't know what to put in my ad" or shares a review export. Not for judging an ad that already exists (use roast-my-ad) or checking platform rules (use ad-rule-check).
license: MIT
---

# Ad ideas from your reviews

Your customers already wrote your ads. This finds the lines and builds five angles. An angle is one reason to buy, seen from one person's side.

## What you need

- A CSV of reviews with a column named Review (or Body, Text, Comment), or a .txt file with one review per line.
- What you sell and what it costs, in a sentence, if the reviews don't say.

Don't go and collect reviews from sites yourself. Use the file the person gives. Leave reviewer names out of the brief.

## Steps

1. Run `python3 scripts/quotes.py list reviews.csv`. Row numbers match the spreadsheet (the header is row 1).
2. Read every row, the bad ones too. Note:
   - **Words they use** for the thing and the trouble ("stiff neck", not "cervical discomfort").
   - **The problem before**: what life was like.
   - **The moment it worked**: something you could film.
   - **Objections**: why they almost didn't buy, and complaints.
3. Pick five angles that differ in the reason to buy, not in wording. An angle backed by several rows beats one backed by one; say how many.
4. Save the brief as `brief.md`, then run `python3 scripts/quotes.py check reviews.csv brief.md`.
5. Fix every line it rejects by copying from the row. Don't show the brief until it passes.

## Rules

- Double quotes are only for review words, always followed by `(row N)`. Write hooks and on-screen text without quotes.
- Copy exactly. No fixing spelling, no trimming the middle, no "...". Take a shorter piece instead.
- **A hook** is the first line, written for a stranger. Say "you" where it reads naturally. It must not promise more than the proof says.
- **A first frame** is what is seen before anyone reads: an object, a place, an action. Something a phone can shoot today.
- A review about pain, weight or illness is one person's story. Don't turn it into a promise, and don't ask the viewer whether they have it. Run the angle through ad-rule-check.
- Using a real review in an ad may need the writer's permission. Say so once.
- A complaint that repeats is not an angle. Tell the owner to fix it.
- If it prints `SMALL SAMPLE`, say first that these are ideas to test, not patterns.

## Answer with

1. Words they use, problem before, moment it worked, objections: a few quoted lines each.
2. Five angles: name, hook, proof (quote and row), first frame.
3. Which one to make first, and why, in two sentences.

## Example

> **Angle 1: the drawer** (1 review)
> Hook: Still keeping a drawer of pillows that didn't work out?
> Proof: "I had a drawer full of pillows I gave up on." (row 9)
> First frame: a drawer yanked open, flat pillows spilling out.

Try it: `python3 scripts/quotes.py check sample/reviews.csv sample/brief.md` (the sample brief passes).
