"""OWNER RULE: what the bot tells, and in what order.

1. The 24 stories of stories.yaml, in order.  2. The 500 ideas of ideas.txt, from the top.
3. Only after that its own ideas, and they must feel like those.
"""
from __future__ import annotations

import random

import yaml

from .show import path

AGREED = yaml.safe_load(open(path("stories.yaml"), encoding="utf-8"))
IDEAS = [dict(zip(("title", "idea"), line.strip().split(" | ", 1))) for line in open(path("ideas.txt"), encoding="utf-8")
         if line.strip() and not line.startswith("#")]


def number(k: int) -> dict:
    """Story number k of the whole show, counted from 0."""
    if k < len(AGREED):
        return AGREED[k]
    if k < len(AGREED) + len(IDEAS):
        return {"n": k + 1, **IDEAS[k - len(AGREED)]}
    return {"n": k + 1, "own": True, "like": random.sample([f"{s['title']}: {s.get('idea') or s.get('chapters', s.get('ideas'))[0]}" for s in AGREED + IDEAS], 14)}
