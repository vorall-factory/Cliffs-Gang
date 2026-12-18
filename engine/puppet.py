"""Cartoon characters drawn entirely in code (cairo vectors).

A character is a small dict ("spec") that the story engine can invent on its own:

    {"name": "Marie", "build": "curvy", "skin": "#7a4a2e", "hair": "braids", "hair_color": "#1c120f",
     "outfit": "scrubs", "top": "#1f2b4d", "bottom": "#1f2b4d", "shoes": "#2d3b5c",
     "lips": "#7d2f38", "extras": ["steth", "badge", "hoops"]}

render(spec, pose, expr, mouth, blink, look, height) -> (RGBA numpy array, anchors)
  pose:  stand, hip, crossed, point, shrug, phone, hands_up, wave, clipboard, pockets
  expr:  neutral, happy, angry, sad, shocked, smug, flirty, worried, crying, laugh
  mouth: 0 closed .. 3 wide open (lip-sync)
  look:  -1 (looks to the left of the screen) .. 1 (right)
anchors: "feet" (x, y) and "mouth" (x, y) in pixels inside the image (for speech-bubble tails).
"""
from __future__ import annotations

import math
import random
import re
from functools import lru_cache

import cairocffi as cairo
import numpy as np

POSES = ["stand", "hip", "crossed", "point", "shrug", "phone", "hands_up", "wave", "clipboard", "pockets"]
EXPRS = ["neutral", "happy", "angry", "sad", "shocked", "smug", "flirty", "worried", "crying", "laugh"]
BUILDS = ["curvy", "slim", "male", "male_big"]
HAIRS = ["braids", "long", "bun", "afro", "ponytail", "curly", "fade", "waves", "buzz", "bald", "bob", "locs"]
OUTFITS = ["scrubs", "coat", "casual", "dress", "suit", "date_dress", "hoodie"]
EXTRAS = ["steth", "badge", "hoops", "studs", "glasses", "beard", "goatee", "necklace", "watch"]

UW, UH = 900, 1120            # unit canvas: x -450..450, y -90..1030 (feet at y=1000)
OX, OY = 450, 90


# ------------------------------------------------------------------ helpers
def hx(h: str, a: float = 1.0):
    """'#rrggbb' -> (r, g, b, a). Anything invalid (e.g. 'light blue' from the writer) -> neutral grey."""
    h = str(h or "").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        h = "8a8a8a"
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def sh(c, f):
    return tuple(max(0.0, min(1.0, v * f)) for v in c[:3]) + (c[3],)


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(4))


def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in stops:
        g.add_color_stop_rgba(o, *c)
    return g


def smooth(ctx, pts, close=True, t=1.0):
    n = len(pts)
    if close:
        P = [pts[-1]] + pts + pts[:2]
    else:
        P = [pts[0]] + pts + [pts[-1]]
    ctx.move_to(*P[1])
    for i in range(1, n + (1 if close else 0)):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) * t / 6, p1[1] + (p2[1] - p0[1]) * t / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) * t / 6, p2[1] - (p3[1] - p1[1]) * t / 6)
        ctx.curve_to(*c1, *c2, *p2)
    if close:
        ctx.close_path()


def poly(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    if close:
        ctx.close_path()


def paint(ctx, fill, line=None, lw=4.0):
    if isinstance(fill, cairo.Pattern):
        ctx.set_source(fill)
    else:
        ctx.set_source_rgba(*fill)
    if line is not None:
        ctx.fill_preserve()
        ctx.set_source_rgba(*line)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    else:
        ctx.fill()


def stroke(ctx, col, lw):
    ctx.set_source_rgba(*col)
    ctx.set_line_width(lw)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()


def ellipse(ctx, x, y, rx, ry, rot=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()


INK = hx("#24140f")


def limb(ctx, pts, w, col, outline=INK):
    for lw, c in ((w + 8, outline), (w, col)):
        smooth(ctx, pts, close=False)
        stroke(ctx, c, lw)


# ------------------------------------------------------------------ body shapes
BODY = {   # half-widths at key heights
    "curvy":    dict(sh=104, chest=112, waist=72, hip=138, thigh=74, knee=44, ankle=28, neck=26, arm=40, female=True, hem=560),
    "slim":     dict(sh=98, chest=96, waist=70, hip=102, thigh=60, knee=40, ankle=26, neck=25, arm=36, female=True, hem=555),
    "male":     dict(sh=132, chest=126, waist=106, hip=106, thigh=62, knee=46, ankle=30, neck=32, arm=46, female=False, hem=590),
    "male_big": dict(sh=142, chest=142, waist=140, hip=126, thigh=72, knee=52, ankle=32, neck=36, arm=52, female=False, hem=600),
}


def torso_pts(b):
    if b["female"]:
        half = [(b["neck"] + 16, 214), (b["sh"], 232), (b["chest"] - 4, 285), (b["chest"], 330),
                (b["waist"] + 12, 388), (b["waist"], 432), (b["hip"] - 10, 500), (b["hip"], b["hem"])]
    else:
        half = [(b["neck"] + 18, 214), (b["sh"], 236), (b["chest"], 300), (b["chest"] - 6, 380),
                (b["waist"], 470), (b["hip"], b["hem"])]
    right = list(half)
    left = [(-x, y) for x, y in reversed(half)]
    return right + left


def legs(ctx, b, col, line=INK, skirt=False):
    top = b["hem"] - 30
    for s in (-1, 1):
        pts = [(s * 4, top), (s * b["hip"], top), (s * (b["hip"] - 6), top + 60), (s * (b["thigh"] + 40), 680),
               (s * (b["knee"] + 34), 790), (s * (b["ankle"] + 30), 960), (s * 12, 960), (s * 12, 790), (s * 8, 650)]
        if not b["female"]:
            pts = [(s * 4, top), (s * b["hip"], top), (s * (b["thigh"] + 46), 700), (s * (b["knee"] + 38), 800),
                   (s * (b["ankle"] + 36), 962), (s * 14, 962), (s * 14, 800), (s * 8, 660)]
        smooth(ctx, pts, t=0.6)
        paint(ctx, lin(-140, 0, 140, 0, [(0, sh(col, 1.08)), (1, sh(col, 0.82))]), line, 5)


def bare_legs(ctx, b, skin):
    for s in (-1, 1):
        limb(ctx, [(s * 50, 640), (s * (b["knee"] + 20), 800), (s * (b["ankle"] + 22), 958)], 50, skin)


def shoes(ctx, b, kind, col):
    for s in (-1, 1):
        x = s * (b["ankle"] + 22)
        if kind == "heels":
            smooth(ctx, [(x - s * 20, 984), (x - s * 18, 952), (x + s * 8, 948), (x + s * 34, 980), (x + s * 40, 1000),
                         (x + s * 4, 996)], t=0.7)
            paint(ctx, col, INK, 4)
            ctx.rectangle(x - s * 20 - 4, 984, 8, 16)
            paint(ctx, sh(col, 0.6), INK, 2)
        else:
            smooth(ctx, [(x - s * 30, 1000), (x - s * 32, 966), (x - s * 4, 944), (x + s * 26, 958), (x + s * 44, 984),
                         (x + s * 40, 1002)], t=0.7)
            paint(ctx, col, INK, 4)
            ctx.rectangle(min(x - s * 32, x + s * 44), 990, 76, 11)
            paint(ctx, hx("#f5f5f2"), INK, 2)


# ------------------------------------------------------------------ hair
def braid(ctx, pts, color, seed, cuffs=True, w=9.5):
    rnd = random.Random(seed)
    path = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 11))
        path += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    path.append(pts[-1])
    marks = {int(len(path) * f) for f in ((0.3, 0.68) if rnd.random() < 0.6 else (0.5,))} if cuffs else set()
    dark = sh(color, 0.45)
    for i, (x, y) in enumerate(path):
        nx, ny = path[min(i + 1, len(path) - 1)]
        ang = math.atan2(ny - y, nx - x) if i < len(path) - 1 else math.pi / 2
        ellipse(ctx, x, y, w, w * 0.62, ang + (0.45 if i % 2 else -0.45))
        paint(ctx, color, dark, 1.8)
        if i in marks:
            ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
            ctx.rectangle(-7, -w - 1, 14, 2 * w + 2); ctx.restore()
            paint(ctx, lin(x, y - 10, x, y + 10, [(0, hx("#ffe9a0")), (0.5, hx("#f0bd3c")), (1, hx("#b07a12"))]), hx("#7a5208"), 1.6)
    x, y = path[-1]
    ellipse(ctx, x, y + 5, w * 0.6, w * 0.8)
    paint(ctx, color)


def hair_back(ctx, spec, b):
    st, col = spec.get("hair", "short"), hx(spec.get("hair_color", "#1c120f"))
    if st == "braids":
        for i in range(-8, 9):
            if abs(i) < 3:
                continue
            s = 1 if i > 0 else -1
            x = i * 9
            braid(ctx, [(x * 0.9, 50), (x * 1.3 + s * 26, 170), (x * 1.4 + s * 40, 300), (x * 1.35 + s * 42, 360 + abs(i) * 16)], col, i + 40)
    elif st == "locs":
        for i in range(-7, 8):
            s = 1 if i >= 0 else -1
            x = i * 10
            braid(ctx, [(x, 40), (x * 1.3 + s * 20, 160), (x * 1.4 + s * 30, 270 + abs(i) * 6)], col, i + 70, cuffs=False, w=11)
    elif st == "long":
        smooth(ctx, [(-70, 30), (-92, 140), (-100, 300), (-84, 380), (0, 360), (84, 380), (100, 300), (92, 140), (70, 30), (0, 0)], t=0.8)
        paint(ctx, lin(-100, 0, 100, 0, [(0, sh(col, 1.1)), (1, sh(col, 0.85))]), sh(col, 0.5), 3)
    elif st == "afro":
        ellipse(ctx, 0, 80, 132, 124)
        paint(ctx, col, sh(col, 0.55), 3)
        rnd = random.Random(3)
        for _ in range(40):
            a, r = rnd.uniform(0, 6.28), rnd.uniform(60, 120)
            ellipse(ctx, r * math.cos(a), 84 + r * 0.94 * math.sin(a), 10, 10)
            paint(ctx, sh(col, 1.25))
    elif st == "ponytail":
        smooth(ctx, [(30, 30), (90, 70), (110, 180), (96, 300), (70, 330), (76, 200), (50, 90)], t=0.8)
        paint(ctx, col, sh(col, 0.5), 3)
    elif st == "bob":
        smooth(ctx, [(-76, 40), (-88, 150), (-70, 200), (0, 190), (70, 200), (88, 150), (76, 40)], t=0.8)
        paint(ctx, col, sh(col, 0.5), 3)


def hair_front(ctx, spec):
    st, col = spec.get("hair", "short"), hx(spec.get("hair_color", "#1c120f"))
    dark = sh(col, 0.5)
    if st in ("braids", "locs", "bun"):
        smooth(ctx, [(-70, 8), (-66, -52), (-34, -90), (0, -97), (34, -90), (66, -52), (70, 8), (56, -26), (24, -52), (0, -55), (-24, -52), (-56, -26)])
        paint(ctx, col, dark, 3)
        ctx.new_path()
        for k in range(-5, 6):
            ctx.move_to(k * 6, -92); ctx.curve_to(k * 10, -74, k * 13, -56, k * 14, -44)
        stroke(ctx, sh(col, 1.9), 2.4)
        ellipse(ctx, 6, -104, 34, 28)
        paint(ctx, col, dark, 3)
        if st == "braids":
            ctx.rectangle(-10, -84, 32, 10); paint(ctx, hx("#f0bd3c"), hx("#9a6a0c"), 1.5)
            braid(ctx, [(-62, -12), (-74, 70), (-82, 170), (-88, 270), (-86, 340)], col, 3)
            braid(ctx, [(62, -12), (76, 70), (84, 160), (90, 240)], col, 4)
        elif st == "locs":
            braid(ctx, [(-60, -10), (-74, 80), (-80, 190)], col, 5, cuffs=False, w=11)
    elif st == "afro":
        smooth(ctx, [(-66, -4), (-62, -60), (-22, -92), (22, -92), (62, -60), (66, -4), (50, -36), (0, -50), (-50, -36)], t=0.8)
        paint(ctx, col, dark, 3)
    elif st == "long":
        smooth(ctx, [(-74, 30), (-70, -50), (-30, -94), (20, -96), (66, -60), (76, 20), (60, -24), (10, -54), (-30, -30), (-56, 10)], t=0.8)
        paint(ctx, lin(0, -96, 0, 30, [(0, sh(col, 1.2)), (1, col)]), dark, 3)
        smooth(ctx, [(-70, 0), (-84, 120), (-74, 230), (-62, 120)], t=0.8)
        paint(ctx, col, dark, 3)
    elif st in ("ponytail", "bob"):
        smooth(ctx, [(-72, 20), (-68, -56), (-24, -96), (28, -96), (68, -56), (72, 20), (52, -26), (0, -44), (-52, -26)], t=0.8)
        paint(ctx, lin(0, -96, 0, 20, [(0, sh(col, 1.2)), (1, col)]), dark, 3)
        if st == "ponytail":
            ctx.rectangle(56, -50, 18, 14); paint(ctx, hx(spec.get("accent", "#e04a6a")))
    elif st == "curly":
        rnd = random.Random(8)
        for i in range(26):
            a = math.pi + i / 25 * math.pi
            ellipse(ctx, 64 * math.cos(a), -20 + 70 * math.sin(a), 22, 20)
            paint(ctx, col, dark, 2)
    elif st in ("fade", "waves", "buzz"):
        top = -96 if st != "buzz" else -84
        smooth(ctx, [(-66, -6), (-64, -56), (-26, top), (26, top), (64, -56), (66, -6), (52, -40), (0, -58), (-52, -40)], t=0.8)
        paint(ctx, col, dark, 3)
        if st == "waves":
            ctx.new_path()
            for k in range(4):
                y = -84 + k * 11
                ctx.move_to(-46, y)
                for j in range(1, 9):
                    ctx.line_to(-46 + j * 11.5, y + (4 if j % 2 else -2))
            stroke(ctx, sh(col, 2.2), 2)


# ------------------------------------------------------------------ face
def face(ctx, spec, expr, mouth, blink, look):
    skin = hx(spec["skin"])
    female = BODY[spec.get("build", "slim")]["female"]
    lips = hx(spec.get("lips", "#8a4a44" if female else "#6e3b33"))
    dark = sh(skin, 0.72)
    lx = look * 5
    # cheeks / blush
    if female or expr in ("flirty",):
        for s in (-1, 1):
            ellipse(ctx, s * 40, 26, 14, 8)
            paint(ctx, hx("#e0605a", 0.25 if expr != "flirty" else 0.45))
    # eyes
    open_ = {"shocked": 1.3, "angry": 0.62, "smug": 0.55, "sad": 0.78, "flirty": 0.6, "worried": 0.95,
             "crying": 0.5, "laugh": 0.15, "happy": 0.85}.get(expr, 1.0)
    if blink:
        open_ = 0.08
    for s in (-1, 1):
        x, y = s * 29, -2
        ctx.save(); ctx.translate(x, y); ctx.scale(1, max(open_, 0.08))
        smooth(ctx, [(-20, 2), (-8, -13), (10, -13), (21, 0), (6, 11), (-10, 10)], t=0.9)
        ctx.restore()
        paint(ctx, hx("#fffaf3"), INK, 2.4)
        if open_ > 0.2:
            ctx.save(); ctx.translate(x, y); ctx.scale(1, open_)
            smooth(ctx, [(-20, 2), (-8, -13), (10, -13), (21, 0), (6, 11), (-10, 10)], t=0.9)
            ctx.restore(); ctx.save(); ctx.clip()
            ix = x + lx + (4 if expr == "smug" else 0)
            ctx.arc(ix, y + 1, 11, 0, 2 * math.pi)
            paint(ctx, lin(0, y - 10, 0, y + 12, [(0, hx("#2c1408")), (1, hx(spec.get("eyes", "#6b3a1c")))]))
            ctx.arc(ix, y + 1, 5.5, 0, 2 * math.pi); paint(ctx, hx("#0c0503"))
            ctx.arc(ix + 3.5, y - 3.5, 3.2, 0, 2 * math.pi); paint(ctx, hx("#ffffff"))
            ctx.arc(ix - 4, y + 5, 1.6, 0, 2 * math.pi); paint(ctx, hx("#ffffff", 0.8))
            ctx.restore()
        if expr == "laugh" and not blink:
            ctx.new_path(); ctx.move_to(x - 18, y + 2); ctx.curve_to(x - 8, y - 12, x + 8, y - 12, x + 18, y + 2)
            stroke(ctx, INK, 4.5)
        # upper lid / lashes
        ctx.save(); ctx.translate(x, y); ctx.scale(1, max(open_, 0.08))
        ctx.new_path(); ctx.move_to(-21, 2); ctx.curve_to(-9, -15, 9, -15, 21, 0)
        ctx.restore()
        stroke(ctx, INK, 4.6 if female else 3.4)
        if female:
            ctx.new_path()
            ox = 21 * s
            ctx.move_to(ox * 0.95, -1 - 13 * (1 - max(open_, .1)) * 0); ctx.line_to(ox * 1.32, -9 * max(open_, 0.3))
            ctx.move_to(ox * 0.7, -9 * max(open_, .1)); ctx.line_to(ox * 0.98, -16 * max(open_, 0.3))
            ctx.save(); ctx.translate(x, y); ctx.restore()
            ctx.save(); ctx.translate(x, y)
            ctx.move_to(21 * s * 0.95, -1); ctx.line_to(21 * s * 1.35, -9)
            ctx.move_to(21 * s * 0.65, -9 * max(open_, .2)); ctx.line_to(21 * s * 0.95, -17 * max(open_, .3))
            ctx.restore()
            ctx.new_path()
            ctx.save(); ctx.translate(x, y)
            ctx.move_to(21 * s * 0.95, -1); ctx.line_to(21 * s * 1.35, -9)
            ctx.move_to(21 * s * 0.62, -10 * max(open_, .2)); ctx.line_to(21 * s * 0.9, -18 * max(open_, .3))
            ctx.restore()
            stroke(ctx, INK, 3.2)
        # tears
        if expr == "crying":
            smooth(ctx, [(x + s * 10, y + 10), (x + s * 14, y + 30), (x + s * 10, y + 46), (x + s * 6, y + 30)], t=0.8)
            paint(ctx, hx("#7fd0ff", 0.85), hx("#3a8fd0"), 1.5)
        # brows
        tilt = {"angry": 0.38, "sad": -0.32, "worried": -0.3, "crying": -0.35, "shocked": -0.08, "smug": 0.16, "flirty": -0.1}.get(expr, -0.04)
        lift = {"shocked": -13, "sad": -4, "worried": -6, "flirty": -5, "angry": 3}.get(expr, 0)
        ctx.save(); ctx.translate(x, -30 + lift)
        rot = -s * tilt
        if expr == "smug":
            rot = -0.2 if s < 0 else 0.12
        ctx.rotate(rot)
        smooth(ctx, [(-20, 4), (-6, -6), (12, -5), (21, 2), (8, 1), (-8, 2)], t=0.8)
        ctx.restore()
        paint(ctx, hx(spec.get("brow", "#1a0d09")), hx(spec.get("brow", "#1a0d09")), 2.5 if female else 4.5)
    # nose
    ctx.new_path()
    ctx.move_to(-2, 12); ctx.curve_to(-11, 28, -9, 34, -1, 35); ctx.curve_to(7, 36, 12, 32, 11, 28)
    stroke(ctx, dark, 3.4)
    ellipse(ctx, -6, 33, 4, 2.5); paint(ctx, sh(skin, 0.6))
    ellipse(ctx, 7, 33, 4, 2.5); paint(ctx, sh(skin, 0.6))
    # mouth
    my = 54
    curve = {"happy": 9, "laugh": 10, "smug": 5, "flirty": 6, "sad": -8, "crying": -9, "angry": -5, "worried": -4}.get(expr, 2)
    if expr in ("shocked",):
        mouth = max(mouth, 2)
    if expr == "laugh":
        mouth = max(mouth, 2)
    if mouth == 0:
        if female:
            smooth(ctx, [(-21, my), (-8, my - 7), (0, my - 5), (8, my - 7), (21, my - (4 if expr == "smug" else 0)),
                         (8, my + 9 + max(curve, 0) * 0.3), (-8, my + 9 + max(curve, 0) * 0.3)], t=0.8)
            paint(ctx, lin(0, my - 8, 0, my + 10, [(0, sh(lips, 1.05)), (1, sh(lips, 0.8))]), sh(lips, 0.55), 2)
            ctx.new_path(); ctx.arc(6, my + 3, 3, 0, 6.3); paint(ctx, hx("#ffffff", 0.35))
        ctx.new_path()
        ctx.move_to(-19, my - curve * 0.2)
        ctx.curve_to(-7, my + curve, 8, my + curve * (1.5 if expr == "smug" else 1), 20, my - (7 if expr == "smug" else curve * 0.2))
        stroke(ctx, INK, 3.2)
    else:
        o = {1: 7, 2: 14, 3: 22}[min(mouth, 3)]
        wdt = 18 if mouth < 3 else 21
        up = max(curve, 0) * 0.5
        smooth(ctx, [(-wdt, my - up), (0, my - 5), (wdt, my - up), (wdt * 0.6, my + o * 0.7), (0, my + o), (-wdt * 0.6, my + o * 0.7)], t=0.9)
        paint(ctx, hx("#4a1416"), INK, 2.4)
        ctx.save()
        smooth(ctx, [(-wdt, my - up), (0, my - 5), (wdt, my - up), (wdt * 0.6, my + o * 0.7), (0, my + o), (-wdt * 0.6, my + o * 0.7)], t=0.9)
        ctx.clip()
        ctx.rectangle(-wdt, my - 8, 2 * wdt, 7 if mouth > 1 else 5); paint(ctx, hx("#fbfbf6"))
        ellipse(ctx, 0, my + o + 2, wdt * 0.55, o * 0.45); paint(ctx, hx("#c2474f"))
        ctx.restore()
        if female:
            ctx.new_path(); ctx.move_to(-wdt - 2, my - up); ctx.curve_to(-8, my - 12, 8, my - 12, wdt + 2, my - up)
            stroke(ctx, lips, 6)
            ctx.new_path(); ctx.move_to(-wdt * 0.7, my + o * 0.8); ctx.curve_to(-6, my + o + 6, 6, my + o + 6, wdt * 0.7, my + o * 0.8)
            stroke(ctx, lips, 5)


def head(ctx, spec, expr, mouth, blink, look):
    skin = hx(spec["skin"])
    female = BODY[spec.get("build", "slim")]["female"]
    ex = spec.get("extras", [])
    # ears
    for s in (-1, 1):
        ellipse(ctx, s * 64, 8, 13, 19)
        paint(ctx, sh(skin, 0.9), INK, 3)
        if "hoops" in ex:
            ctx.new_path(); ctx.arc(s * 66, 40, 14, 0, 6.3); stroke(ctx, hx("#e8b83a"), 4.5)
        elif "studs" in ex:
            ctx.arc(s * 66, 26, 4.5, 0, 6.3); paint(ctx, hx("#f2f2f2"), hx("#9aa"), 1)
    # head shape: softer jaw for women, squarer for men
    if female:
        pts = [(0, -82), (48, -68), (64, -24), (62, 24), (46, 64), (20, 84), (0, 88), (-20, 84), (-46, 64), (-62, 24), (-64, -24), (-48, -68)]
    else:
        pts = [(0, -84), (52, -70), (68, -24), (66, 28), (56, 66), (28, 88), (0, 92), (-28, 88), (-56, 66), (-66, 28), (-68, -24), (-52, -70)]
    smooth(ctx, pts)
    paint(ctx, lin(-66, 0, 66, 0, [(0, sh(skin, 1.07)), (0.55, skin), (1, sh(skin, 0.86))]), INK, 4.5)
    if "beard" in ex or "goatee" in ex:
        hc = hx(spec.get("hair_color", "#1a1110"))
        if "beard" in ex:
            smooth(ctx, [(-64, 20), (-56, 66), (-28, 90), (0, 96), (28, 90), (56, 66), (64, 20), (50, 50), (24, 74), (0, 78), (-24, 74), (-50, 50)], t=0.9)
        else:
            smooth(ctx, [(-22, 72), (0, 98), (22, 72), (0, 80)], t=0.8)
        paint(ctx, sh(hc, 1.0 if "beard" in ex else 1.0)[:3] + (0.9,))
    face(ctx, spec, expr, mouth, blink, look)
    if "glasses" in ex:
        for s in (-1, 1):
            ctx.new_path()
            ctx.rectangle(s * 29 - 24, -18, 48, 34)
            stroke(ctx, hx(spec.get("glasses_color", "#1f1f24")), 4)
        ctx.new_path(); ctx.move_to(-5, -4); ctx.line_to(5, -4); stroke(ctx, hx("#1f1f24"), 4)
    hair_front(ctx, spec)


# ------------------------------------------------------------------ outfits
def torso(ctx, spec, b):
    o = spec.get("outfit", "casual")
    skin = hx(spec["skin"])
    top = hx(spec.get("top", "#3d6fa8"))
    T = torso_pts(b)
    ctx.rectangle(-b["neck"], 150, 2 * b["neck"], 80)
    paint(ctx, sh(skin, 0.82))
    if o in ("dress", "date_dress"):
        hem = 760 if o == "dress" else 720
        half = [(b["neck"] + 6, 214), (b["sh"] - 6, 232), (b["chest"] - 4, 285), (b["chest"], 330), (b["waist"] + 10, 388),
                (b["waist"], 432), (b["hip"] - 8, 500), (b["hip"] + 2, 570), (b["hip"] - 10, hem)]
        pts = half + [(-x, y) for x, y in reversed(half)]
        smooth(ctx, pts, t=0.7)
        paint(ctx, lin(-140, 0, 140, 0, [(0, sh(top, 1.12)), (0.6, top), (1, sh(top, 0.78))]), INK, 5)
        if o == "date_dress":   # neckline + shoulder straps
            smooth(ctx, [(-50, 236), (0, 262), (50, 236), (60, 214), (0, 228), (-60, 214)], t=0.6)
            paint(ctx, sh(skin, 0.9))
        else:
            poly(ctx, [(-34, 212), (0, 250), (34, 212)]); paint(ctx, sh(skin, 0.82), INK, 3)
        ctx.new_path(); ctx.move_to(-b["waist"], 432); ctx.curve_to(-20, 440, 20, 440, b["waist"], 432)
        stroke(ctx, sh(top, 0.6), 6)
        return
    if o == "suit" or o == "coat":
        shirt = hx(spec.get("shirt", "#dfe8f2" if o == "suit" else "#8fb3d9"))
        smooth(ctx, T, t=0.6); paint(ctx, shirt, INK, 5)
        if not b["female"]:
            poly(ctx, [(0, 212), (-13, 236), (-8, 430), (0, 450), (8, 430), (13, 236)])
            paint(ctx, hx(spec.get("tie", "#2d4a7a")), INK, 3)
        jacket = hx("#f5f7f9") if o == "coat" else top
        long_ = 700 if o == "coat" else b["hem"] + 10
        for s in (-1, 1):
            pts = [(s * (b["neck"] + 10), 210), (s * b["sh"], 236), (s * (b["chest"] + 6), 310), (s * (b["waist"] + 14), 450),
                   (s * (b["hip"] + 10), long_), (s * 22, long_), (s * 20, 470), (s * 54, 320), (s * 16, 220)]
            poly(ctx, pts)
            paint(ctx, lin(-150, 0, 150, 0, [(0, sh(jacket, 1.05)), (1, sh(jacket, 0.84))]), INK, 5)
            poly(ctx, [(s * 18, 222), (s * 54, 320), (s * 40, 330), (s * (b["neck"] + 12), 214)])
            paint(ctx, sh(jacket, 0.9), INK, 3)
        if o == "coat":
            ctx.rectangle(-b["waist"] - 6, 520, 56, 48); paint(ctx, hx("#000", 0), hx("#9aa6ae"), 3)
            ctx.rectangle(b["chest"] - 52, 300, 40, 9); paint(ctx, hx("#2f6fb3"))
        return
    # scrubs / casual / hoodie: one-piece top
    smooth(ctx, T, t=0.6)
    paint(ctx, lin(-140, 0, 140, 0, [(0, sh(top, 1.14)), (0.6, top), (1, sh(top, 0.76))]), INK, 5)
    if o == "scrubs":
        poly(ctx, [(-36, 212), (0, 272), (36, 212)]); paint(ctx, sh(skin, 0.82), INK, 4)
        poly(ctx, [(-44, 210), (0, 282), (44, 210), (36, 212), (0, 272), (-36, 212)]); paint(ctx, sh(top, 0.68))
        ctx.new_path()
        ctx.move_to(-60, 310); ctx.curve_to(-54, 370, -60, 440, -70, b["hem"] - 30)
        ctx.move_to(60, 310); ctx.curve_to(54, 370, 60, 440, 70, b["hem"] - 30)
        stroke(ctx, sh(top, 0.62), 3)
        ctx.rectangle(-b["waist"] - 22, 470, 58, 48); paint(ctx, hx("#000", 0), sh(top, 0.62), 3)
    elif o == "hoodie":
        smooth(ctx, [(-70, 210), (0, 250), (70, 210), (60, 196), (0, 226), (-60, 196)], t=0.6); paint(ctx, sh(top, 0.8), INK, 3)
        ctx.rectangle(-60, 450, 120, 70); paint(ctx, sh(top, 0.88), INK, 3)
        ctx.new_path(); ctx.move_to(-18, 230); ctx.line_to(-20, 320); ctx.move_to(18, 230); ctx.line_to(20, 320)
        stroke(ctx, hx("#f2f2f2"), 4)
    else:  # casual tee / blouse
        smooth(ctx, [(-40, 212), (0, 240), (40, 212), (0, 228)], t=0.6); paint(ctx, sh(skin, 0.82), INK, 3)


def arm_paths(pose, b):
    sh_x, sh_y = b["sh"] - 6, 244
    L, R = (-sh_x, sh_y), (sh_x, sh_y)
    w = b["waist"]
    P = {
        "stand":     ([L, (-sh_x - 26, 360), (-sh_x - 22, 470), (-sh_x - 14, 560)], [R, (sh_x + 26, 360), (sh_x + 22, 470), (sh_x + 14, 560)]),
        "hip":       ([L, (-sh_x - 70, 340), (-sh_x - 92, 410), (-w - 30, 470)], [R, (sh_x + 26, 360), (sh_x + 22, 470), (sh_x + 14, 560)]),
        "crossed":   ([L, (-sh_x - 18, 350), (-20, 400), (sh_x - 26, 370)], [R, (sh_x + 18, 350), (20, 412), (-sh_x + 34, 384)]),
        "point":     ([L, (-sh_x - 26, 360), (-sh_x - 22, 470), (-sh_x - 14, 560)], [R, (sh_x + 90, 250), (sh_x + 190, 214), (sh_x + 250, 196)]),
        "shrug":     ([L, (-sh_x - 60, 330), (-sh_x - 130, 300), (-sh_x - 150, 236)], [R, (sh_x + 60, 330), (sh_x + 130, 300), (sh_x + 150, 236)]),
        "phone":     ([L, (-sh_x - 26, 360), (-sh_x - 22, 470), (-sh_x - 14, 560)], [R, (sh_x + 40, 340), (sh_x + 16, 250), (70, 110)]),
        "hands_up":  ([L, (-sh_x - 50, 190), (-sh_x - 60, 110), (-sh_x - 40, 30)], [R, (sh_x + 50, 190), (sh_x + 60, 110), (sh_x + 40, 30)]),
        "wave":      ([L, (-sh_x - 26, 360), (-sh_x - 22, 470), (-sh_x - 14, 560)], [R, (sh_x + 70, 210), (sh_x + 96, 120), (sh_x + 90, 40)]),
        "clipboard": ([L, (-sh_x - 70, 340), (-sh_x - 92, 410), (-w - 30, 470)], [R, (sh_x + 36, 350), (sh_x + 50, 440), (sh_x - 10, 470)]),
        "pockets":   ([L, (-sh_x - 22, 360), (-sh_x - 30, 470), (-w - 8, 540)], [R, (sh_x + 22, 360), (sh_x + 30, 470), (w + 8, 540)]),
    }
    return P.get(pose, P["stand"])


def arms(ctx, spec, b, pose, front: bool):
    """front=False draws arms that sit behind the torso (crossed: none)."""
    o = spec.get("outfit", "casual")
    skin = hx(spec["skin"])
    top = hx(spec.get("top", "#3d6fa8"))
    left, right = arm_paths(pose, b)
    sleeve_col = {"coat": hx("#f5f7f9"), "suit": top, "hoodie": top}.get(o, top)
    full_sleeve = o in ("coat", "suit", "hoodie")
    for arm in (left, right):
        if full_sleeve:
            limb(ctx, arm, b["arm"] + 10, sleeve_col)
            cuff = arm[-1]
            if pose != "pockets":
                ctx.arc(*cuff, b["arm"] * 0.55, 0, 6.3); paint(ctx, skin, INK, 4)
        else:
            limb(ctx, arm, b["arm"], skin)
            if o not in ("date_dress",):
                limb(ctx, arm[:2], b["arm"] + 18, sleeve_col)
            if pose != "pockets":
                ctx.arc(*arm[-1], b["arm"] * 0.58, 0, 6.3); paint(ctx, skin, INK, 4)
    if "watch" in spec.get("extras", []) and pose != "pockets":
        x, y = left[-1]
        ctx.rectangle(x - 16, y - 34, 32, 14); paint(ctx, hx("#2b2b2b"), INK, 2)
    if pose == "phone":
        x, y = right[-1]
        ctx.save(); ctx.translate(x - 6, y - 6); ctx.rotate(-0.35)
        ctx.rectangle(-14, -40, 28, 64); paint(ctx, hx("#1d1d22"), INK, 3)
        ctx.restore()
    if pose == "point":
        x, y = right[-1]
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + 30, y - 6); stroke(ctx, INK, b["arm"] * 0.3 + 6)
        ctx.new_path(); ctx.move_to(x, y); ctx.line_to(x + 30, y - 6); stroke(ctx, skin, b["arm"] * 0.3)


def clipboard(ctx):
    ctx.save(); ctx.translate(160, 420); ctx.rotate(-0.16)
    ctx.rectangle(-14, -110, 124, 168); paint(ctx, hx("#a9783f"), INK, 4)
    ctx.rectangle(-2, -96, 100, 142); paint(ctx, hx("#ffffff"))
    for i in range(6):
        ctx.rectangle(10, -74 + i * 19, 72 - (i % 3) * 12, 5); paint(ctx, hx("#9fb6cc"))
    ctx.rectangle(26, -120, 46, 20); paint(ctx, hx("#c7ccd1"), INK, 3)
    ctx.restore()


def accessories(ctx, spec, b):
    ex = spec.get("extras", [])
    if "necklace" in ex:
        ctx.new_path(); ctx.move_to(-30, 214); ctx.curve_to(-20, 250, 20, 250, 30, 214); stroke(ctx, hx("#e8b83a"), 3)
        ctx.arc(0, 248, 6, 0, 6.3); paint(ctx, hx("#e8b83a"))
    if "steth" in ex:
        ctx.new_path()
        ctx.move_to(-48, 206); ctx.curve_to(-74, 320, -20, 350, 12, 348)
        ctx.move_to(48, 206); ctx.curve_to(76, 280, 44, 320, 34, 378)
        stroke(ctx, hx("#1d2733"), 9)
        ctx.arc(34, 392, 17, 0, 6.3); paint(ctx, hx("#d3dae0"), hx("#4a5560"), 4)
        ctx.arc(34, 392, 8, 0, 6.3); paint(ctx, hx("#9aa4ad"))
    if "badge" in ex:
        ctx.new_path(); ctx.move_to(-40, 210); ctx.line_to(-54, 300); stroke(ctx, hx(spec.get("lanyard", "#2b6cb0")), 4)
        ctx.rectangle(-82, 298, 54, 72); paint(ctx, hx("#ffffff"), hx("#6b7680"), 3)
        ctx.rectangle(-76, 306, 22, 26); paint(ctx, hx("#8fb3d9"))
        for yy in (340, 352):
            ctx.rectangle(-76, yy, 42, 5); paint(ctx, hx("#9aa3ab"))


# ------------------------------------------------------------------ public
def _draw(ctx, spec, pose, expr, mouth, blink, look):
    b = BODY[spec.get("build", "slim")]
    o = spec.get("outfit", "casual")
    # shadow
    ellipse(ctx, 0, 1000, 175, 24)
    paint(ctx, hx("#000000", 0.22))
    hair_back(ctx, spec, b)
    if pose == "crossed":
        pass
    # legs
    if o in ("dress", "date_dress"):
        bare_legs(ctx, b, hx(spec["skin"]))
    else:
        legs(ctx, b, hx(spec.get("bottom", "#2b3a55")))
        if o == "scrubs" and b["female"]:
            ctx.rectangle(-b["hip"] + 6, 650, 44, 70); paint(ctx, hx("#000", 0), sh(hx(spec.get("bottom", "#2b3a55")), 0.6), 3)
    shoes(ctx, b, "heels" if o in ("date_dress", "dress") else spec.get("shoe_kind", "sneakers"), hx(spec.get("shoes", "#333a44")))
    torso(ctx, spec, b)
    accessories(ctx, spec, b)
    arms(ctx, spec, b, pose, True)
    if pose == "clipboard":
        clipboard(ctx)
        x, y = arm_paths(pose, b)[1][-1]
        ctx.arc(x, y, b["arm"] * 0.58, 0, 6.3); paint(ctx, hx(spec["skin"]), INK, 4)
    ctx.save(); ctx.translate(0, 100)
    head(ctx, spec, expr, mouth, blink, look)
    ctx.restore()


def _key(spec):
    return tuple(sorted((k, tuple(v) if isinstance(v, list) else v) for k, v in spec.items()))


@lru_cache(maxsize=300)
def _render_cached(key, pose, expr, mouth, blink, look, height):
    spec = {k: (list(v) if isinstance(v, tuple) else v) for k, v in key}
    s = height / 1000.0
    w, h = int(UW * s) + 2, int(UH * s) + 2
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    ctx = cairo.Context(surf)
    ctx.scale(s, s)
    ctx.translate(OX, OY)
    _draw(ctx, spec, pose, expr, mouth, blink, look)
    surf.flush()
    a = np.ndarray((h, w, 4), np.uint8, surf.get_data(), strides=(surf.get_stride(), 4, 1)).copy()
    # cairo gives premultiplied BGRA -> straight RGBA
    alpha = a[..., 3:4].astype(np.float32)
    rgb = a[..., [2, 1, 0]].astype(np.float32)
    rgb = np.where(alpha > 0, rgb * 255.0 / np.maximum(alpha, 1), 0)
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), a[..., 3]])
    out.setflags(write=False)
    return out


def render(spec: dict, pose="stand", expr="neutral", mouth=0, blink=False, look=0.0, height=800, flip=False):
    """RGBA image of the character + anchors (feet, mouth) in image pixels."""
    look = round(max(-1.0, min(1.0, look)) * 2) / 2
    img = _render_cached(_key(spec), pose, expr, int(mouth), bool(blink), (-look if flip else look), int(height))
    s = height / 1000.0
    feet = ((OX) * s, (OY + 1000) * s)
    mouth_xy = ((OX) * s, (OY + 100 + 54) * s)
    if flip:
        img = img[:, ::-1]
        feet = (img.shape[1] - feet[0], feet[1])
        mouth_xy = (img.shape[1] - mouth_xy[0], mouth_xy[1])
    return img, {"feet": feet, "mouth": mouth_xy, "top": (OX * s, (OY - 20) * s)}


MARIE = {
    "name": "Marie Pierre", "build": "curvy", "skin": "#7a4a2e", "hair": "braids", "hair_color": "#1c120f",
    "outfit": "scrubs", "top": "#1f2b4d", "bottom": "#1f2b4d", "shoes": "#2d3b5c", "lips": "#7d2f38",
    "extras": ["steth", "badge", "hoops"],
}
