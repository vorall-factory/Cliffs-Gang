"""Reads a script written for people (episodes/NNN/script.txt, short_1.txt ...) and turns it into lines for the voices.

[PLACE. What we see.]   a new scene
(What happens.)         an action
WHO: words              somebody talks
"""
from __future__ import annotations

import re

from .show import CONFIG, path

PAUSE, AFTER_ACTION, NEW_SCENE = .16, .9, .9


def read(number: int, name: str = "script") -> dict:
    title, scenes, lines, gap, acted = "", [], [], .3, False
    for n, raw in enumerate(open(path("episodes", f"{number:03d}", f"{name}.txt"), encoding="utf-8"), 1):
        text = raw.strip()
        if not text:
            continue
        if text.startswith("TITLE:"):
            title = text[6:].strip()
        elif text.startswith("["):
            scenes.append({"place": text.strip("[]"), "first_line": len(lines)})
            gap = max(gap, NEW_SCENE)
        elif text.startswith("("):
            if lines:
                lines[-1].setdefault("then", []).append(text.strip("()"))
            gap = gap + AFTER_ACTION if acted else max(gap, AFTER_ACTION)       # two actions in a row take twice as long
            acted = True
        elif m := re.match(r"([A-Z]+): (.+)", text):
            who = m[1].lower()
            if who not in CONFIG["voices"]:
                raise ValueError(f"line {n}: nobody is called {m[1]}")
            lines.append({"who": who, "text": m[2], "gap": gap})
            gap, acted = PAUSE, False
        else:
            raise ValueError(f"line {n}: not a scene, an action or a spoken line: {text[:60]}")
    return {"n": number, "title": title, "scenes": scenes, "lines": lines}
