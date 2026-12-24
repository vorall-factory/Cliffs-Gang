"""The thumbnail of a Short. OWNER RULE (Dec 24, 2026): it is the SCARIEST moment of the story, not the hero every time.

python -m engine.thumb 261225 3      # out/261225_short_3_thumb.jpg

Every picture of the story gets points for how scary it is. The best one is drawn once more, by night, without words on it.
"""
from __future__ import annotations

import copy
import json
import sys

from . import director, film
from .show import out

HERO = director.PEOPLE[0]
SCARED = ("scream", "shock", "yell", "cry", "nervous", "worried", "dizzy")
CREEPY = ("monster", "ghost", "spider", "skeleton", "coffin", "slime", "bat", "squid", "elevator", "robot", "pumpkin", "ufo", "whale", "crab", "locker", "book", "tooth", "beard")
MONSTERS = ("howard", "linda", "greg", "doug")


def points(s: dict, star: str = "") -> float:
    """How scary is this picture?"""
    who, things = s.get("who") or {}, s.get("props") or []
    n = 6.0 * ("tall" in s) + 2.5 * ("kevin" in s) + 1.5 * (s.get("light") == "night") + 0.7 * bool(s.get("shake")) + 0.7 * bool(s.get("lines"))
    n += 2.5 * sum(p in MONSTERS for p in who)
    for q in things:
        size = q["size"] if not isinstance(q["size"], list) else max(q["size"])
        n += 1.5 * size + 1.5 * (q["thing"] in CREEPY) + 1.5 * (q.get("move") == "chase") + (1.5 if q.get("count", 1) > 6 else 0)
    faces = [p.get("face") for p in who.values()]
    n += min(4, 2.0 * sum(f in SCARED[:3] for f in faces) + 0.8 * sum(f in SCARED[3:] for f in faces))
    n += 1.2 * sum(1 for p in who.values() if p.get("scale", 1) > 1.2 or p.get("big") or p.get("clones") or p.get("roll"))
    n += 3 * any(q["thing"] == star for q in things)            # what the title is about
    if not things and "tall" not in s and "kevin" not in s and not any(p in MONSTERS for p in who):
        n -= 4                                                   # nothing to be scared of in the picture
    if list(who) == [HERO]:
        n -= 3                                                   # only the hero again
    return n


DARK = ("#5a1230", "#2c1a66", "#0f3a5c", "#174a2c", "#5c2a0c")


def scariest(shots: list[dict], story: dict) -> dict:
    """The scariest picture, made ready: dark, ONE big scary thing that is awake, and somebody next to it who just saw it."""
    best = copy.deepcopy(max(shots, key=lambda x: points(x, story.get("star"))))
    outside = best["place"] in ("street", "newtown", "yard")
    home = next(h for h in director.PLACES.values() if h["place"] == (best["place"] if outside else "stage"))
    z, side = home["z"], home["side"]
    s: dict = {"place": home["place"], "clean": 1, "color": DARK[sum(map(ord, story["title"])) % len(DARK)]}
    who = best.get("who") or {}
    monsters = [n for n in who if n in MONSTERS]
    star = story.get("star")
    things = sorted([q for q in best.get("props") or [] if q["thing"] != "lava"] or ([{"thing": star, "size": 1}] if star in director.THINGS else []), key=lambda q: -(q["thing"] == star) * 5 -(q["thing"] in CREEPY) * 2 - (max(q["size"]) if isinstance(q["size"], list) else q["size"]))[:1]
    # who is scared: somebody of this picture, not the hero if there is anybody else, not the same face every time
    cast = [n for n in who if n not in MONSTERS and n != HERO] or [n for n in dict.fromkeys(b.get("who") for b in story.get("beats", [])) if n in director.PEOPLE and n not in MONSTERS and n != HERO] or [HERO]
    one = cast[sum(map(ord, story["title"])) % len(cast)]
    small = one not in director.ADULTS
    funny = {k: v for k, v in who.get(one, {}).items() if k in ("big", "choc") and not isinstance(v, list)}
    s["who"] = {one: funny | {"at": [-0.62, round(z + 0.35 * side, 2)], "face": "scream", "do": "cheeks"}}
    on = [one]
    if monsters:
        s["who"][monsters[0]] = {"at": [0.55, round(z - 0.45 * side, 2)], "face": "mad", "do": "grab", "scale": 1.15}
        on.append(monsters[0])
    elif "tall" in best:
        s["tall"] = [0.55, 0, round(z - 0.8 * side, 2)]
        on.append("tall")
    elif things or best.get("kevin") is None:
        q = things[0] if things else {"thing": story.get("star") if story.get("star") in director.THINGS else "ghost" if "ghost" in director.THINGS else "monster"}
        s["props"] = [{"thing": q["thing"], "face": "evil", "size": 1.7 if small else 2.3, "at": [0.62, round(z - 0.75 * side, 2)]}]
        if q.get("count", 1) > 6:
            s["props"].append({"thing": q["thing"], "face": "evil", "count": 14, "as": "crowd", "size": 0.45, "at": [0.3, round(z - 0.2 * side, 2)]})
        on.append("prop0")
    if "kevin" in best and not monsters:
        s["kevin"] = {"at": [0.5, z - 1.4 * side], "size": 0.8, "eyes": "huge"}
        on.append("kevin")
    s |= {"light": "night", "scary": 1, "cam": {"on": on, "size": "full", "push": 0, "dx": -0.13, "zoom": 0.86, "yaw": -0.22, "pitch": -0.06, "fov": 46, "side": 0}, "on": 0, "at": 0}
    return s


def make(story: dict, file: str) -> str:
    _, shots = director.build(story)
    lines = [{"who": "nobody", "text": "", "start": 50, "end": 51, "env": [0], "words": []}]
    with film.camera("story", lines, "short", {"SHOTS": [scariest(shots, story)], "LENGTH": 40, "QUIET": 1}) as shoot:
        picture = shoot(0.7)
    with open(file, "wb") as f:
        f.write(picture)
    return file


if __name__ == "__main__":
    day, place = sys.argv[1:]
    name = out(f"{day}_short_{place}")
    print("[thumb]", make(json.load(open(f"{name}_story.json", encoding="utf-8")), f"{name}_thumb.jpg"))
