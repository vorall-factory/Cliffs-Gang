"""OWNER RULE: what the bot tells, and in what order.

1. The 24 stories of stories.yaml in order, with one crazy thing from ideas.txt after each of them.
2. The rest of the 500 ideas, from the top.  3. Only after that its own ideas, and they must feel like those.
"""
from __future__ import annotations

import random

import yaml

from .show import path

AGREED = yaml.safe_load(open(path("stories.yaml"), encoding="utf-8"))
IDEAS = [dict(zip(("title", "idea"), line.strip().split(" | ", 1))) for line in open(path("ideas.txt"), encoding="utf-8")
         if line.strip() and not line.startswith("#")]


# One big story about Cliff, then something crazy that happens in town, then the next big story, and so on.
LIST = [x for pair in zip(AGREED, IDEAS) for x in pair] + IDEAS[len(AGREED):]


COUNT = len(LIST)


def number(k: int, taken: int = 0) -> dict:
    """Story number k of the whole show, counted from 0. taken = how many of the last ideas were already told as Short 10."""
    if k < COUNT - taken:
        return {**LIST[k], "n": k + 1}
    return {"n": k + 1, "own": True, "like": random.sample([f"{s['title']}: {s.get('idea') or s['chapters'][0]}" for s in LIST], 14)}
