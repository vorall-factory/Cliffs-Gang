"""The owner's rules for a YouTube title. problems("...") says what is wrong with one; an empty list is a good title."""
import re

NAMES = "cliff tank biggs pearl doyle mei rosa pip nettle gus howard linda greg doug".split()


def problems(title: str) -> list[str]:
    words = re.findall(r"[$\w][\w',.$]*", title)
    end = re.search(r"((?:[^\w\s.,!?'$#&-]\ufe0f?\s?)+)$", title)
    faces = re.findall(r"[^\w\s\ufe0f\u200d]", end[1]) if end else []
    shouted = [w for w in words if len(re.sub("[^A-Za-z]", "", w)) > 1 and w.upper() == w]
    bad = []
    if not 2 <= len(words) <= 6:
        bad.append(f"{len(words)} words, it must be 2 to 6")
    if not 1 <= len(shouted) <= 2:
        bad.append("one or two words must be in CAPITALS")
    if not 1 <= len(faces) <= 2:
        bad.append("it must end with one or two emojis")
    if any(w.lower().removesuffix("'s") in NAMES for w in words):
        bad.append("a new viewer does not know the characters' names")
    if re.search(r"#|\b(part|episode|ep)\b", title, re.I):
        bad.append("no hashtags, parts or episode numbers")
    return bad
