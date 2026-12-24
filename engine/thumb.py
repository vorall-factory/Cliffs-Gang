"""The thumbnail of a Short. OWNER RULE (Dec 24, 2026): it is SCARY or SILLY, whatever fits the story best, and not the hero every time.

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
    top = copy.deepcopy(max(shots, key=lambda x: points(x, story.get("star"))))
    outside = top["place"] in ("street", "newtown", "yard")
    home = next(h for h in director.PLACES.values() if h["place"] == (top["place"] if outside else "stage"))
    z, side = home["z"], home["side"]
    s: dict = {"place": home["place"], "clean": 1, "color": DARK[int(story.get("place") or sum(map(ord, story["title"]))) % len(DARK)]}
    who = top.get("who") or {}
    monsters = [n for n in who if n in MONSTERS]
    star = story.get("star")
    things = sorted([q for q in top.get("props") or [] if q["thing"] != "lava"] or ([{"thing": star, "size": 1}] if star in director.THINGS else []), key=lambda q: -(q["thing"] == star) * 5 -(q["thing"] in CREEPY) * 2 - (max(q["size"]) if isinstance(q["size"], list) else q["size"]))[:1]
    # who is scared: somebody of this picture, not the hero if there is anybody else, not the same face every time
    cast = [n for n in who if n not in MONSTERS and n != HERO] or [n for n in dict.fromkeys(b.get("who") for b in story.get("beats", [])) if n in director.PEOPLE and n not in MONSTERS and n != HERO] or [HERO]
    one = chosen(story)[0] or cast[sum(map(ord, story["title"])) % len(cast)]
    small = one not in director.ADULTS
    funny = {k: v for k, v in who.get(one, {}).items() if k in ("big", "choc") and not isinstance(v, list)}
    s["who"] = {one: funny | {"at": [-0.62, round(z + 0.35 * side, 2)], "face": "scream", "do": "cheeks"}}
    on = [one]
    if monsters:
        s["who"][monsters[0]] = {"at": [0.55, round(z - 0.45 * side, 2)], "face": "mad", "do": "grab", "scale": 1.15}
        on.append(monsters[0])
    elif "tall" in top:
        s["tall"] = [0.55, 0, round(z - 0.8 * side, 2)]
        on.append("tall")
    elif things or top.get("kevin") is None:
        q = things[0] if things else {"thing": story.get("star") if story.get("star") in director.THINGS else "ghost" if "ghost" in director.THINGS else "monster"}
        s["props"] = [{"thing": q["thing"], "face": "evil", "size": 1.7 if small else 2.3, "at": [0.62, round(z - 0.75 * side, 2)]}]
        if q.get("count", 1) > 6:
            s["props"].append({"thing": q["thing"], "face": "evil", "count": 14, "as": "crowd", "size": 0.45, "at": [0.3, round(z - 0.2 * side, 2)]})
        on.append("prop0")
    if "kevin" in top and not monsters and not s.get("props"):
        s["kevin"] = {"at": [0.5, z - 1.4 * side], "size": 0.8, "eyes": "huge"}
        on.append("kevin")
    s |= {"light": "night", "scary": 1, "cam": {"on": on, "size": "full", "push": 0, "dx": -0.13, "zoom": 0.86, "yaw": -0.22, "pitch": -0.06, "fov": 46, "side": 0}, "on": 0, "at": 0}
    return s


BRIGHT = ("#ffcf4d", "#ff7ac0", "#5fd0ff", "#7ddf6a", "#ff9a4d", "#b58cff")
EVERY = {"giant_head": {"big": 0.6}, "tall": {"tall": 0.55, "fat": -0.12}, "fat": {"fat": 0.7}, "chocolate": {"choc": 1}, "baby": {"scale": 0.6, "big": 0.45}}


def chosen(story: dict) -> tuple[str, str, str]:
    """Who the writer wants in the thumbnail, his face, and the face of the thing. Empty = no idea, or nothing the studio knows."""
    who = director._name(story.get("thumb_who"))
    return (who if who in director.PEOPLE and who not in MONSTERS else "", story["thumb_face"] if story.get("thumb_face") in director.FACES else "",
            story["thing_face"] if story.get("thing_face") in ("happy", "star", "dizzy", "flat", "huge", "dot") else "")


def is_scary(shots: list[dict], story: dict) -> bool:
    """Scary or silly? The writer says what fits. If it did not say, the story's own pictures decide."""
    if story.get("thumb") in ("scary", "silly"):
        return story["thumb"] == "scary"
    creepy = sum("tall" in s or any(p in MONSTERS for p in s.get("who") or {}) or any(q["thing"] in CREEPY for q in s.get("props") or []) for s in shots)
    return creepy >= 0.3 * len(shots)


def silliest(shots: list[dict], story: dict) -> dict:
    """Bright and stupid: somebody who has been turned into something, or the thing of the story, far too big and very pleased."""
    pick = sum(map(ord, story["title"]))
    jokes = [(n, p) for s in shots for n, p in (s.get("who") or {}).items() if any(k in p for k in ("choc", "big", "tall", "fat")) and p.get("tall") != -0.6]
    star = story.get("star") if story.get("star") in director.THINGS else next((q["thing"] for s in shots for q in s.get("props") or []), "")
    many = story.get("star_many") or any(q["thing"] == star and q.get("count", 1) > 6 for s in shots for q in s.get("props") or [])
    cast = [n for n in dict.fromkeys(b.get("who") for b in story.get("beats", [])) if n in director.PEOPLE and n not in MONSTERS]
    others = [n for n in cast if n != HERO] or cast or [HERO]
    wanted, his_face, its_face = chosen(story)
    one, look = wanted or others[pick % len(others)], {}
    jokes = [(n, p) for n, p in jokes if n == wanted] or ([] if wanted else jokes)
    if jokes:
        one, p = next(((n, p) for n, p in jokes if n != HERO), jokes[0])
        look = EVERY["chocolate" if "choc" in p else "baby" if p.get("scale", 1) < 0.7 else "giant_head" if "big" in p else "tall" if "tall" in p else "fat"]
    home = next(h for h in director.PLACES.values() if h["place"] == "stage")
    z = home["z"]
    face, thing_face = [("star", "huge"), ("grin", "dizzy"), ("dizzy", "star"), ("shock", "happy")][pick % 4]
    face, thing_face = his_face or face, its_face or thing_face
    s: dict = {"place": "stage", "clean": 1, "color": BRIGHT[int(story.get("place") or pick) % len(BRIGHT)], "who": {one: {**look, "at": [-0.62 if star else 0, z + 0.35], "face": face, "do": ("cheer", "shrug", "cheeks", "point")[pick % 4]}}}
    on = [one]
    if star:
        s["props"] = [{"thing": star, "face": thing_face, "size": 2.3 if one in director.ADULTS else 1.7, "at": [0.62, z - 0.75]}]
        if many:
            s["props"].append({"thing": star, "face": thing_face, "count": 12, "as": "crowd", "size": 0.42, "at": [0.2, z + 0.15]})
        on.append("prop0")
    elif len(others) > 1:
        two = next(n for n in others if n != one)
        s["who"][one]["at"][0], s["who"][two] = -0.55, {"at": [0.6, z], "face": "flat", "do": "hips"}
        on.append(two)
    s |= {"cam": {"on": on, "size": "full", "push": 0, "dx": -0.16 if star else 0.05, "zoom": 0.94, "yaw": -0.22, "pitch": -0.06, "fov": 46, "side": 0}, "on": 0, "at": 0}
    return s


def best(shots: list[dict], story: dict) -> dict:
    return (scariest if is_scary(shots, story) else silliest)(shots, story)


def make(story: dict, file: str) -> str:
    lines = [{"who": "nobody", "text": "", "start": 50, "end": 51, "env": [0], "words": []}]
    with film.camera("story", lines, "short", {"SHOTS": [best(director.build(story)[1], story)], "LENGTH": 40, "QUIET": 1}) as shoot:
        picture = shoot(0.7)
    with open(file, "wb") as f:
        f.write(picture)
    return file


if __name__ == "__main__":
    day, place = sys.argv[1:]
    name = out(f"{day}_short_{place}")
    print("[thumb]", make(json.load(open(f"{name}_story.json", encoding="utf-8")), f"{name}_thumb.jpg"))
