"""Turns a story written by the bot into a script and a shot list that the studio can film.

The writer only says WHO is there, how they feel, what they do and which silly things are around. This file decides where
everybody stands and where the camera goes, so nobody is cut off or hidden. Anything the studio does not know is dropped
or replaced, never filmed wrong.
"""
from __future__ import annotations

import re

from .show import CONFIG, path

KIDS = ("pip",)
TOWN = ("cliff", "tank", "mayor", "pearl", "doyle", "mei", "rosa")      # Quietville
ODDLY = ("nettle", "gus")                                                  # the other town
MONSTERS = ("howard", "linda", "greg", "doug")                             # the ones who can talk
ADULTS = TOWN + ODDLY + MONSTERS
PEOPLE = (*TOWN, *KIDS, *ODDLY, *MONSTERS)
EXTRA = ()
_moves = open(path("studio", "moves.js"), encoding="utf-8").read()
FACES = tuple(re.findall(r"^  (\w+): \{", _moves, re.M))
MOVES = tuple(m for m in re.findall(r"^  (\w+): \(", _moves, re.M) if m not in ("sit", "eat", "sockpull", "turn", "tumble"))   # those need a chair, a sock or their own camera
THINGS = tuple(re.findall(r"^  (\w+)\(g\) \{", open(path("studio", "props.js"), encoding="utf-8").read(), re.M))
SOUNDS = tuple(re.findall(r'^    "(\w+)":', open(path("engine", "story_score.py"), encoding="utf-8").read().split("SOUND = {")[1].split("\n}")[0], re.M))
EFFECTS = {"giant_head": {"big": [0.1, 0.75]}, "fat": {"fat": [0.1, 0.85]}, "tall": {"tall": [0.05, 0.75], "fat": -0.15},
           "flat": {"tall": -0.6, "fat": 0.5}, "tiny": {"scale": 0.45}, "giant": {"scale": 1.45}, "float": {"y": [0.15, 0.65]},
           "spin": {"turn": [0, 12.56], "slow": 1}, "upside_down": {"roll": 3.1416, "y": 3.35}, "chocolate": {"choc": 1}, "ten_of_them": {"clones": 8},
           "baby": {"scale": 0.55, "big": 0.45}, "glow": {"glow": 1}, "cry": {"tears": 1}}
MOVE_THINGS = ("still", "bounce", "float", "spin", "shake", "dance", "fall", "walk", "chase", "pop")
WHERE = ("behind", "beside", "front", "alone", "above")
SIZES = ("face", "close", "mid", "full")
PLACES = {  # where people stand (from the camera to the wall), how far behind them there is room, how many fit side by side
    "street": dict(place="street", z=2.0, back=3.6, side=1), "newtown": dict(place="newtown", z=2.0, back=3.6, side=1),
    "castle": dict(place="castle", z=-0.3, back=1.4, side=1), "bakery": dict(place="bakery", z=-0.1, back=1.5, side=1),
    "townhall": dict(place="townhall", z=0.1, back=1.3, side=1), "stage": dict(place="stage", z=0, back=1.6, side=1)}
STAGE = ("#7ddf8a", "#ff9ad5", "#8fd0ff", "#ffcf4d", "#c79bff", "#ff8a5c")
STICKER = ("#ffd62e", "#ffffff", "#ff5a4f", "#7ddf8a")


def _name(x) -> str:
    x = re.sub(r"[^a-z]", "", str(x).lower())
    return {"mayorbiggs": "mayor", "biggs": "mayor", "grannypearl": "pearl", "granny": "pearl", "officerdoyle": "doyle", "officer": "doyle", "police": "doyle", "tankthebaker": "tank",
            "baker": "tank", "reporter": "rosa", "mayornettle": "nettle", "othermayor": "nettle", "gusthebus": "gus", "busdriver": "gus", "werewolf": "howard", "mummy": "linda",
            "yeti": "greg", "zombie": "doug", "vampire": "cliff", "kid": "pip", "town": "street", "quietville": "street", "oddly": "newtown", "home": "castle"}.get(x, x)


def _pick(x, allowed, default):
    x = re.sub(r"[^a-z_]", "", str(x or "").lower())
    return next((a for a in allowed if a.lower() == x), default)


def _num(x, low, high, default):
    try:
        return max(low, min(high, float(x)))
    except (TypeError, ValueError):
        return default


def _list(x) -> list:
    return x if isinstance(x, list) else [x] if x else []


def _stand(names: list[str], home: dict) -> dict[str, list[float]]:
    """Where everybody stands: the small ones in front, the tall ones behind, wide enough apart to see every face."""
    z, s = home["z"], home["side"]
    if len(names) <= 3:
        gap = 1.0 if any(n in ADULTS for n in names) else 0.84
        order = names if len(names) < 3 else [names[1], names[0], names[2]]       # the first one named is in the middle
        return {n: [round((i - (len(order) - 1) / 2) * gap, 2), z - (0 if n == names[0] else 0.12) * s] for i, n in enumerate(order)}
    rows = [[n for n in names if n in KIDS], [n for n in names if n not in KIDS + ADULTS], [n for n in names if n in ADULTS]]
    rows = [r for r in rows if r]
    out = {}
    for k, row in enumerate(rows):
        shift = 0.3 if len(rows) > 1 and k and len(row) == len(rows[k - 1]) else 0
        for i, n in enumerate(row):
            out[n] = [round((i - (len(row) - 1) / 2) * 0.92 + shift, 2), round(z + (0.35 - 0.8 * k) * s, 2)]
    return out


def shot(raw: dict, speaker: str, n: int, before: str) -> dict:
    """One picture. raw = what the writer asked for."""
    place = _pick(raw.get("place"), PLACES, before)
    home = PLACES[place]
    s: dict = {"place": home["place"], "clean": 1}               # clean: without the leftovers of other stories
    people, extra = {}, {}
    for p in _list(raw.get("people"))[:6]:
        p = p if isinstance(p, dict) else {"name": str(p).split(":")[0], "face": (str(p).split(":") + ["", ""])[1], "do": (str(p).split(":") + ["", ""])[2]}
        who = _name(p.get("name"))
        look = {"face": _pick(p.get("face"), FACES, "calm"), "do": _pick(p.get("do"), MOVES, "stand")}
        if who in PEOPLE:
            people[who] = look | EFFECTS.get(_pick(p.get("effect"), EFFECTS, ""), {})
        elif who in EXTRA:
            extra[who] = look
    alone = any(isinstance(o, dict) and _pick(o.get("thing"), THINGS, "") for o in _list(raw.get("things")))
    if not people and not extra and not alone and speaker in PEOPLE:
        people[speaker] = {"face": ("calm", "serious", "grin", "flat", "shock")[n % 5], "do": ("stand", "hips", "point", "shrug", "wave")[n % 5]}
    people = dict(list(people.items())[:5])
    for who, at in _stand(list(people), home).items():
        people[who]["at"] = at
        if who in KIDS:
            people[who].pop("scale", None) if people[who].get("scale") == 1.45 else None
    subjects = list(people)
    if people:
        s["who"] = people
    if "gerald" in extra:
        if people:
            s["gerald"] = {"over": next(iter(people)), "tag": 1, "eyes": "happy"}
        else:
            s["gerald"] = {"at": [0, 1.7, home["z"]], "tag": 1, "eyes": "happy", "rain": 0.7}
        subjects.append("gerald")
    if "honk" in extra:
        s["honk"] = {"at": [round(max((p["at"][0] for p in people.values()), default=-0.95) + 0.95, 2), home["z"]], "honks": [0.3]}
        subjects.append("honk")
    if "kevin" in extra and place in ("yard", "stage"):
        size = 0.8 if place == "stage" else 1.5
        s["kevin"] = {"at": [0, home["z"] - (1.3 if place == "stage" else 3.2) * bool(people)], "size": size, "eyes": "happy"}
        subjects.append("kevin")

    if "tallone" in extra:
        s["tall"] = [0 if not people else 0.9, 0, round(home["z"] - home["side"] * min(home["back"], 1.3), 2)]
        s["light"] = "night"
        subjects.append("tall")

    # silly things
    props = []
    for o in _list(raw.get("things"))[:2]:
        if not isinstance(o, dict) or not (thing := _pick(o.get("thing"), THINGS, "")):
            continue
        where = _pick(o.get("where"), WHERE, "behind") if people else "alone"
        count = int(_num(o.get("count"), 1, 45, 1))
        big = {"tiny": 0.3, "small": 0.5, "normal": 0.8, "big": 1.4, "giant": 2.4}.get(str(o.get("size")).lower(), 0.8 if count == 1 else 0.5)
        big = min(big, 0.6 if count > 12 else 0.8 if count > 4 else 1.4 if count > 1 else 2.4, 1.9 if place in ("castle", "bakery", "townhall") else 2.4)
        q = {"thing": thing, "size": big}
        if count > 1:
            q["count"] = count
            q["as"] = "pile" if str(o.get("as")) == "pile" and count <= 30 else "crowd" if count > 4 else "row"
        if (move := _pick(o.get("move"), MOVE_THINGS, "still")) != "still":
            q["move"] = move
        if o.get("face"):
            q["face"] = _pick(o["face"], ("happy", "star", "flat", "shut", "huge", "dizzy", "dot"), "calm")
        sg, z = home["side"], home["z"]
        if where == "behind":
            q["at"] = [0 if count > 1 or big > 1.2 else 0.75, round(z - sg * min(home["back"], 0.9 + big * 0.45), 2)]
        elif where == "beside":
            q["at"] = [round(max(p["at"][0] for p in people.values()) + 0.55 + big * 0.5, 2), z]
            if count > 1:
                q["at"], q["size"] = [0, round(z - sg * min(home["back"], 0.9), 2)], min(big, 0.6)
        elif where == "front":
            q["size"] = min(big, 0.42)
            q["at"] = [0 if count > 1 else 0.3, round(z + sg * 0.75, 2)]
            q["as"] = "row"
            q["count"] = min(count, 5)
        elif where == "above":
            q["size"], q["y"], q["move"] = min(big, 0.8), 2.0, q.get("move", "float")
            q["at"], q["count"] = [0, z], min(count, 4)
        else:
            q["at"] = [0, z]
        q["seen"] = where in ("alone", "beside", "above") or (where == "behind" and big > 1.2 and count == 1)
        props.append(q)

    # camera
    size = _pick(raw.get("size"), SIZES, "close" if len(subjects) < 2 else "mid")
    star = _name(raw.get("focus"))
    near = star in people and size in ("face", "close")
    subjects += [f"prop{i}" for i, q in enumerate(props) if q["seen"]]
    on = [star] if near else subjects
    if on == [star]:                                      # a close-up: a thing at the edge would only be cut off
        props = [q for q in props if q["at"][1] * home["side"] < home["z"] * home["side"] - 0.3 or q.get("y")]
        subjects = [x for x in subjects if not x.startswith("prop")] + [f"prop{i}" for i, q in enumerate(props) if q["seen"]]
    for q in props:
        q.pop("seen")
    if props:
        s["props"] = props
    if len(on) > 2 or props or "kevin" in s:
        size = "full" if size in ("full", "mid") or any(x.startswith("prop") for x in on) else size
        if len(on) > 2 and size == "face":
            size = "close"
    if any(p.get("scale", 1) < 1 or p.get("tall") or p.get("y") or p.get("fat") or p.get("clones") for p in people.values()):
        size, on = "full", subjects
    s["cam"] = {"on": on or ["cliff"], "size": size, **({"punch": 1} if raw.get("punch") else {"push": 0.1})}
    if not subjects:
        s["who"] = {"cliff": {"at": [0, home["z"]], "face": "calm", "do": "stand"}}

    # extras
    if place == "stage":
        s["color"] = STAGE[n % len(STAGE)]
    if text := re.sub(r"[^\w\s$%+\-!?.,'=&]", "", str(raw.get("text") or "")).strip().upper():
        if len(text) <= 16:
            s["words"] = [[text, 205, "#6df06a" if "AURA" in text and "-" not in text else "#ff4f45" if "AURA" in text else STICKER[n % len(STICKER)], 0.1, min(170, int(1500 / max(6, len(text))))]]
    if raw.get("night") and place != "castle":
        s["light"] = "night"
    special = str(raw.get("special") or "").lower()
    if "line" in special:
        s["lines"] = True
    if "shake" in special:
        s["shake"] = 0.7
    if "storm" in special and place in ("street", "newtown", "stage"):
        s["storm"] = 1
    if "flash" in special:
        s["flash"] = 1
    if sounds := [x for x in (_pick(x, SOUNDS, "") for x in _list(raw.get("sound"))) if x][:2]:
        s["sfx"] = [sounds[0], [sounds[1], 0.35]] if len(sounds) > 1 else sounds
    return s


def _show_star(story: dict, beat: dict, pictures: list[dict], first: bool) -> list[dict]:
    """The thing the story is about gets its own big picture whenever somebody talks about it, with a new silly face each time."""
    star = _pick(story.get("star"), THINGS, "")
    said = (str(beat.get("say") or "") + " " + str(beat.get("action") or "")).lower()
    if not star or not (first or re.search(rf"\b{star}(s|es)?\b", said)):
        return pictures
    big = lambda p: any(isinstance(o, dict) and _pick(o.get("thing"), THINGS, "") == star and str(o.get("where")) == "alone" for o in _list(p.get("things")))
    if any(big(p) for p in pictures):
        return pictures
    n = story["_star"] = story.get("_star", -1) + 1
    many = str(story.get("star_many")).lower() == "true"
    own = {"place": pictures[0].get("place"), "people": [], "size": "full", "punch": n % 2 == 0, "sound": pictures[0].get("sound") if first else [], "text": pictures[0].get("text") if first else "",
           "things": [{"thing": star, "count": 24 if many else 1, "size": "small" if many else ("big", "giant")[n % 2], "where": "alone",
                       "move": ("bounce", "still", "dance", "shake")[n % 4], "face": ("calm", "flat", "huge", "happy", "dot", "star")[n % 6]}]}
    if first:
        return [own, *pictures][:4]
    return [pictures[0], own, *pictures[1:]][:4] if beat.get("say") else [own, *pictures][:3]


def _own_pictures(beat: dict, n: int) -> list[dict]:
    """When nobody chose the pictures: whoever talks, or whoever the line is about, with a face that fits the words."""
    said = str(beat.get("say") or beat.get("action") or "").lower()
    about = [w for w in PEOPLE + EXTRA if re.search(rf"\b{w}\b", said)]
    about += [q for word, q in (("vampire", "cliff"), ("baker", "tank"), ("granny", "pearl"), ("officer", "doyle"), ("police", "doyle"), ("reporter", "rosa"), ("news", "rosa"), ("werewolf", "howard"), ("mummy", "linda"), ("yeti", "greg"), ("zombie", "doug"), ("kid", "pip")) if re.search(rf"\b{word}\b", said) and q not in about]
    who = _name(beat.get("who"))
    who = who if who in PEOPLE else ""
    things = [t for t in THINGS if re.search(rf"\b{t}(s|es)?\b", said)][:1]
    face = "yell" if said.endswith("!") else "worried" if "?" in said else ("serious", "calm", "flat", "nervous")[n % 4]
    do = "panic" if re.search(r"run|help|no!|falling|escape", said) else "point" if "!" in said else ("stand", "hips", "shrug", "fold")[n % 4]
    cast = [who] if who else (about[:2] or ([] if things else [("cliff", "mayor", "cliff", "pearl")[n % 4]]))
    out = [{"people": [{"name": p, "face": face if i == 0 else "blank", "do": do if i == 0 else "stand"} for i, p in enumerate(cast)], "size": "close" if len(cast) == 1 else "mid",
            "things": [{"thing": things[0], "size": "big" if not cast else "normal", "where": "behind" if cast else "alone", "face": "calm"}] if things else []}]
    others = [p for p in about if p not in cast][:1] or ([("cliff", "tank", "cliff", "doyle")[n % 4]] if who != ("cliff", "tank", "cliff", "doyle")[n % 4] else [])
    if len(said.split()) > 8 and others:
        out.append({"people": [{"name": others[0], "face": ("blank", "flat", "shock", "dot")[n % 4], "do": "stand"}], "size": "face"})
    return out


def build(story: dict) -> tuple[str, list[dict]]:
    """(the script as text, the shot list)"""
    text, shots, spoken, place = [f"TITLE: {story['title']}", ""], [], -1, "street"
    rooms = [p for p in _list(story.get("places")) if p in PLACES and p != "castle"] or ["street", "townhall", "bakery"]      # nobody walks into Cliff's castle by accident
    since, moved, night = 0, None, False
    n = 0
    for beat in story["beats"]:
        pictures = [x for x in _list(beat.get("shots")) if isinstance(x, dict)] or _own_pictures(beat, n)
        who = _name(beat.get("who"))
        say = re.sub(r"\s+", " ", str(beat.get("say") or "")).replace("*", "").strip().strip('"')
        if say and who in CONFIG["voices"]:
            text.append(f"{who.upper()}: {say}")
            spoken += 1
        elif spoken >= 0:
            text.append(f"({re.sub(r'[()]', '', str(beat.get('action') or 'A silly moment.'))})")
        else:
            continue                                      # the first thing is always somebody talking
        pictures = _show_star(story, beat, pictures, first=spoken <= 0 and bool(say))
        for k, raw in enumerate(pictures[:4]):
            asked = _pick(raw.get("place"), PLACES, place)
            if asked != place:
                since, moved = 0, None
            # the same room for too long is boring: when the narrator speaks again, we are somewhere else in the story
            if since >= 7 and who == "narrator" and k == 0 and len(rooms) > 1:
                moved = rooms[(rooms.index(moved or asked) + 1) % len(rooms)] if (moved or asked) in rooms else rooms[0]
                since = 0
            elif since >= 7 and who == "narrator" and k == 0:
                night, since = not night, 0                    # the whole story is in one place: then it gets dark, and later light again
            place, since = asked, since + 1
            if night:
                raw = {**raw, "night": True}
            if moved:
                raw = {**raw, "place": moved}
            s = shot(raw, who, n, moved or place)
            n += 1
            s = ({"on": spoken} if say else {"after": spoken}) | s
            s["cue"] = [k, len(pictures[:4]), re.sub(r"[^a-z0-9 ]", "", str(raw.get("at_word") or "").lower()).split(" ")[0]]
            shots.append(s)
    return "\n".join(text) + "\n", shots


def time_shots(shots: list[dict], lines: list[dict], end: float) -> list[dict]:
    """After the voices are recorded: every picture gets its exact moment. Too short ones go, too long ones get a second angle."""
    groups: dict = {}
    for s in shots:
        groups.setdefault((s.get("on", s.get("after")), "after" in s), []).append(s)
    timed = []
    for (i, after), group in sorted(groups.items()):
        line = lines[i]
        nxt = lines[i + 1]["start"] - 0.09 if i + 1 < len(lines) else end
        a, b = (line["end"] + 0.04, nxt) if after else (0 if i == 0 else line["start"] - 0.09, line["end"] + 0.04 if (i, True) in groups else nxt)
        for s in group:
            k, of, word = s.pop("cue", [0, 1, ""])
            t = a + (b - a) * k / of
            if word and k and not after:
                hit = [w[1] for w in line["words"] if re.sub(r"[^a-z0-9]", "", w[0].lower()) == word]
                t = min(hit, key=lambda x: abs(x - t)) - 0.05 if hit else t
            timed.append((t if k else a, s))
    timed.sort(key=lambda x: x[0])
    keep: list = []
    for t, s in timed:
        if keep and t - keep[-1][0] < 0.55:
            if "after" in s:
                keep[-1] = (keep[-1][0], s)
            continue
        keep.append((t, s))
    out = []
    for i, (t, s) in enumerate(keep):
        stop = keep[i + 1][0] if i + 1 < len(keep) else end
        out.append((t, s))
        length, cam = stop - t, s["cam"]
        if length > 3.4 and "props" not in s:              # a new angle, so the picture never sits still
            talking = next((l["who"] for l in lines if l["start"] <= t + length / 2 <= l["end"]), "")
            one = talking if talking in s.get("who", {}) else next(iter(s.get("who", {})), None)
            if one:
                still = lambda q: {a: b[1] if isinstance(b, list) and a != "at" else b for a, b in q.items()}
                second = {k: v for k, v in s.items() if k not in ("sfx", "words", "flash", "on", "after")}
                near = "face" if cam["size"] in ("close", "mid") else "close"
                if any(x in s["who"][one] for x in ("scale", "tall", "fat", "y", "clones")):
                    near = "mid"
                out.append((t + length * 0.52, second | {"who": {n: still(q) for n, q in s["who"].items()}, "cam": {"on": [one], "size": near, "push": 0.1}}))
    for t, s in out:                                       # the music: calm at first, faster while it gets worse, calm again
        s["mood"] = "night" if s.get("light") == "night" else "chase" if 0.42 * end < t < 0.8 * end else "day"
    return [{**{k: v for k, v in s.items() if k not in ("on", "after", "word")}, "on": 0, "at": round(max(0, t), 3)} for t, s in out]
