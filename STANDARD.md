# How a skill is built here

`skills/why-cpa-changed` is the model. Every skill follows it.

1. **The script does the math, the AI does the talking.** Any number in an answer comes out of a script that has a test. The AI explains it and suggests what to do.
2. **Works from a plain export.** No connector, account or key needed. Numbers from a connected account work too.
3. **Never guess.** A missing column stops the run with one plain sentence that says what to export. "Not reported" is never shown as 0.
4. **Say when it's luck.** A small sample is called small before any advice.
5. **Read only.** A skill never changes an ad account. It gives a list a person can act on.
6. **Plain words.** Written so a shop owner who has never bought an ad can follow it. An ad word is explained the first time.
7. **Rules are written down.** Every cutoff is in the file with the reason for it, so you can change it.

## Files

```
skills/<name>/
  SKILL.md        what it's for, what it needs, steps, cutoffs, what to answer with, an example
  scripts/        Python 3.9+, standard library only; adcsv.py is a copy of shared/adcsv.py
  sample/         a small made-up export with the problem planted in it
tests/test_<name>.py
```

`description` in SKILL.md says when to use the skill, in the words people type, and names the neighbour skill it is not for. SKILL.md stays under 120 lines.

## Tests

Each test runs the script on the sample and checks that it finds the planted problem with the right number, that it doesn't flag the healthy rows, and that a file with a missing column stops with exit code 2. `python3 -m unittest discover tests` runs them all.
