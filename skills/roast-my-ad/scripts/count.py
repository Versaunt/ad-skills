"""Count the things in an ad that a roast should be honest about. It counts; it does not judge.

Usage: python3 scripts/count.py ad.txt [--brand "Name"]     (use - to read from a pipe)
"""
import pathlib
import re
import sys

from adcsv import BadInput, run, table

VAGUE = [  # words any company could say about anything
    "innovative", "innovation", "seamless", "seamlessly", "elevate", "elevates", "unlock", "unleash", "empower", "transform",
    "revolutionary", "revolutionize", "game-changer", "game-changing", "cutting-edge", "next-level", "world-class",
    "best-in-class", "solution", "solutions", "premium", "quality", "ultimate", "curated", "bespoke", "leverage",
    "synergy", "streamline", "holistic", "passionate", "excellence", "journey", "experience", "amazing", "leading",
]
SHOWN = 125  # about what a phone feed shows of the main text before "See more"
LONG = 20  # a sentence over 20 words is hard to take in while scrolling


def find(words, text):
    return [m.group(0) for m in re.finditer(r"(?<![\w-])(" + "|".join(map(re.escape, words)) + r")(?![\w-])", text, re.I)]


def main():
    args = sys.argv[1:]
    brand = ""
    if "--brand" in args:
        i = args.index("--brand")
        brand, args = "".join(args[i + 1:i + 2]), args[:i] + args[i + 2:]
    if len(args) != 1:
        raise BadInput("Give one text file with the ad in it, or - to paste it in.")
    raw = sys.stdin.read() if args[0] == "-" else pathlib.Path(args[0]).read_text(encoding="utf-8-sig")
    text = raw.strip().replace("\u2019", "'")
    words = re.findall(r"[\w$%'][\w$%',.-]*", text)
    if not words:
        raise BadInput("There is no ad text here. Paste the words of the ad.")
    sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    us = find(["we're", "we've", "we'll", "we", "our", "us", "i'm", "i", "my"], text)
    if brand:
        us += find([brand], text)
    you = find(["you're", "you've", "you'll", "yours", "your", "you"], text)
    vague = find(VAGUE, text)
    numbers = re.findall(r"\$?\d[\d,.]*%?", text)
    first = text.split("\n")[0]
    print(table(["Count", "Number", "What was found"], [
        ["Words", len(words), ""],
        ["Longest sentence (words)", max(len(s.split()) for s in sentences), f"over {LONG}" if max(len(s.split()) for s in sentences) > LONG else ""],
        ["Talks about itself", len(us), ", ".join(us)],
        ["Talks to the reader (you)", len(you), ", ".join(you)],
        ["Vague words", len(vague), ", ".join(vague)],
        ["Numbers", len(numbers), ", ".join(n.rstrip(".,") for n in numbers)],
        ["Exclamation marks", text.count("!"), ""],
        ["First line (characters)", len(first), f"may be cut off after about {SHOWN}" if len(first) > SHOWN else ""],
    ]))


run(main)
