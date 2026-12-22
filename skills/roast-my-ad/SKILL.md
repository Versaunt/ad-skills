---
name: roast-my-ad
description: Roasts an ad with three funny, accurate burns and then writes a better version. Use when someone says "roast my ad", "tear this ad apart", "is my ad copy any good", "make fun of my ad" or pastes an ad and wants honest feedback. Not for checking whether a platform will reject it (use ad-rule-check) or for finding new angles from reviews (use brief-from-reviews).
license: MIT
---

# Roast my ad

Up to three burns, each a real fault, quoted from the ad. A good ad gets fewer. Then the fix. Then before and after.

## What you need

The words of the ad. A picture or a script of the video helps. If you only get a link you can't open, ask for the text.

## Steps

1. Save the text and run `python3 scripts/count.py ad.txt --brand "Their Name"`. Any count you mention comes from this table.
2. Pick the three faults that cost the most, in this order:
   1. The first line would not stop anyone (it greets, announces or talks about the company).
   2. A stranger can't tell what is sold, to do what.
   3. Nothing to believe: no number, price, name, proof or detail.
   4. It talks about itself more than to the reader.
   5. Vague words any company could say.
   6. No clear next step, or a weak one.
   7. Too long: a sentence over 20 words, or the point sits past the first 125 characters.
3. Write one burn for each, then the fix.

## Rules for the jokes

- Joke about the words on the page. Never about the person, their looks, background, accent, money, town or customers, and never about who is shown in a picture.
- Every burn quotes the ad exactly. If you can't quote it (something is missing), name what is missing.
- One or two sentences each. Short enough to screenshot.
- New joke every time. No "bro", no swearing unless they ask.
- If the ad is good, say so. Give fewer burns. Never invent a fault to make three.

## Rules for the fix

- Never invent a price, number, review, award or deadline. Write `[your number]` and say what goes there.
- Keep their product and their offer. Change how it is said.
- One idea, one next step.
- Don't ask the reader about their health, body, money trouble or other personal traits. Platforms reject that.

## Answer with

1. **The roast**: three numbered burns, each with the fault named in two or three words.
2. **The fix**: what to change, one line per burn.
3. **Before** and **After**, one under the other.
4. One line on what to fill in. Nothing else. A funny answer that runs long stops being funny.

## Example

The ad in `sample/ad.txt`. The count: talks about itself 7 times, the reader 0 times.

> **1. All about you.** "We", "we", "our", "we're", "our". Seven mentions of yourself, counting your name, and zero of the person holding the phone. This isn't an ad, it's a diary with a button.
>
> **2. Empty words.** "Our innovative roasting journey elevates every morning." It's a bean. It goes in the hot thing. Nobody packed a bag.
>
> **3. No reason to move.** "Learn more." About what? The only fact in the whole ad is that you like coffee. So does everyone awake.
>
> **Fix:** open on the cup they'll drink, swap the adjectives for one fact, ask for the order.
>
> **Before:** We are passionate about coffee. At Bean There, we believe our innovative roasting journey elevates every morning. We source premium beans and we're proud of our quality! Learn more.
>
> **After:** Your coffee, roasted [day you roast] and at your door by [delivery day]. First bag [your price]. Order yours.
>
> Fill in the three blanks with true ones.

Try it: `python3 scripts/count.py sample/ad.txt --brand "Bean There"`
