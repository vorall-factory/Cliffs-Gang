"""Turns an episode script into the finished video.

Timeline: show bumper -> "Previously on..." recap -> tonight's intro -> scenes -> lesson ->
"to be continued" -> "Next time..." -> end screen.
Each line is voiced (each character's own voice), the speaker's mouth follows the audio, everyone
blinks and breathes, listeners look at the speaker, the camera drifts and pushes in on big moments.
Dialogue shows in comic speech bubbles (shout / whisper / thought variants), the narrator in a
yellow caption box. Every scene has its own ambience and the script's sound effects.
"""
from __future__ import annotations

import math
import random
import os
import re
import subprocess
import wave
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import moments, puppet, sets, sound, voices
from .story import NARRATOR, parse_clock

W, H = 1920, 1080
SR = voices.SR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
CHAR_H = 700
GAP, NGAP = 0.28, 0.4


def font(name: str, size: int):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def paste(frame, rgba, x, y):
    h, w = rgba.shape[:2]
    x, y = int(x), int(y)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, frame.shape[1]), min(y + h, frame.shape[0])
    if x0 >= x1 or y0 >= y1:
        return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = src[..., 3:4].astype(np.uint16)
    dst = frame[y0:y1, x0:x1]
    dst[:] = ((src[..., :3].astype(np.uint16) * a + dst.astype(np.uint16) * (255 - a) + 127) // 255).astype(np.uint8)


def wrap(text, f, maxw, draw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ bubbles & cards
@lru_cache(maxsize=256)
def bubble(text: str, shown: int, style: str, name: str, color: str, tail_dx: int, tail_up: bool):
    """Speech bubble image (RGBA) with only the first `shown` words visible. Returns (array, tail tip)."""
    words = text.split()
    size = 36 if len(words) < 30 else 31
    f = font("Inter-Bold.otf", size)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    lines = wrap(text, f, 640, d0)
    tw = int(max(d0.textlength(l, font=f) for l in lines))
    lh = int(size * 1.28)
    pad = 34 if style != "shout" else 70
    bw, bh = tw + 2 * pad, len(lines) * lh + 2 * pad - (8 if style != "shout" else -30)
    tail = 70
    img = Image.new("RGBA", (bw + 40, bh + tail + 60), (0, 0, 0, 0))
    ty0 = pad - 6 + (24 if style == "shout" else 0)
    d = ImageDraw.Draw(img)
    ox, oy = 20, 46
    fill = (255, 255, 255, 250) if style != "thought" else (245, 248, 255, 245)
    edge = (20, 20, 24, 255)
    box = (ox, oy, ox + bw, oy + bh)
    cx = ox + bw / 2 + tail_dx
    cx = min(max(cx, ox + 40), ox + bw - 40)
    tip = (cx + (24 if tail_dx >= 0 else -24), oy + bh + tail)
    if style == "shout":
        pts = []
        n = 26
        for i in range(n):
            a = 2 * math.pi * i / n
            r = 1.0 if i % 2 == 0 else 0.88
            pts.append((ox + bw / 2 + math.cos(a) * (bw / 2 + 4) * r * 1.0, oy + bh / 2 + math.sin(a) * (bh / 2 + 4) * r * 1.0))
        d.polygon(pts, fill=fill, outline=edge, width=5)
        d.polygon([(cx - 20, oy + bh - 6), (cx + 20, oy + bh - 6), tip], fill=fill, outline=edge, width=5)
        d.polygon([(cx - 15, oy + bh - 12), (cx + 15, oy + bh - 12), (tip[0], tip[1] - 10)], fill=fill)
    elif style == "thought":
        d.rounded_rectangle(box, radius=min(bh // 2, 60), fill=fill, outline=edge, width=4)
        for k, r in enumerate((16, 11, 7)):
            px = cx + (tip[0] - cx) * (k + 1) / 3.2
            py = oy + bh + 10 + k * 22
            d.ellipse((px - r, py - r, px + r, py + r), fill=fill, outline=edge, width=3)
    else:
        d.rounded_rectangle(box, radius=min(bh // 2, 44), fill=fill, outline=edge,
                            width=4 if style == "say" else 3)
        d.polygon([(cx - 22, oy + bh - 4), (cx + 22, oy + bh - 4), tip], fill=fill, outline=edge, width=4)
        d.polygon([(cx - 17, oy + bh - 10), (cx + 17, oy + bh - 10), (tip[0], tip[1] - 9)], fill=fill)
        if style == "whisper":     # dashed look: punch gaps into the outline
            for x in range(ox + 20, ox + bw - 20, 26):
                d.line((x, oy, x + 10, oy), fill=fill, width=6)
                d.line((x, oy + bh, x + 10, oy + bh), fill=fill, width=6)
    # name tag in the character's color
    nf = font("Inter-ExtraBold.otf", 24)
    nw = int(d.textlength(name.upper(), font=nf)) + 28
    d.rounded_rectangle((ox + 18, oy - 34, ox + 18 + nw, oy + 4), radius=10, fill=hexrgb(color) + (255,))
    d.text((ox + 32, oy - 31), name.upper(), font=nf, fill=(255, 255, 255, 255))
    # text, word by word
    k = 0
    col = (25, 25, 30, 255) if style != "whisper" else (70, 70, 80, 255)
    for i, l in enumerate(lines):
        x = ox + pad
        for w in l.split():
            if k < shown:
                d.text((x, oy + ty0 + i * lh), w, font=f, fill=col)
            x += d.textlength(w + " ", font=f)
            k += 1
    arr = np.asarray(img)
    if not tail_up:
        return arr, tip
    return arr[::-1].copy(), (tip[0], img.height - tip[1])


@lru_cache(maxsize=128)
def narrator_box(text: str, shown: int):
    f = font("Inter-Bold.otf", 36)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    lines = wrap(text, f, 1300, d0)
    lh = 46
    bw = int(max(d0.textlength(l, font=f) for l in lines)) + 70
    bh = len(lines) * lh + 44
    img = Image.new("RGBA", (bw + 16, bh + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((12, 12, bw + 12, bh + 12), fill=(0, 0, 0, 110))
    d.rectangle((0, 0, bw, bh), fill=(255, 214, 77, 250), outline=(20, 20, 24, 255), width=5)
    k = 0
    for i, l in enumerate(lines):
        x = 35
        for w in l.split():
            if k < shown:
                d.text((x, 20 + i * lh), w, font=f, fill=(25, 22, 18, 255))
            x += d.textlength(w + " ", font=f)
            k += 1
    return np.asarray(img)


@lru_cache(maxsize=64)
def big_card(text: str, sub: str = "", color: str = "#b3202b", size: int = 120):
    f = font("Bangers-Regular.ttf", size)
    fs = font("Inter-ExtraBold.otf", 40)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    lines = wrap(text.upper(), f, 1600, d0)
    w = int(max([d0.textlength(l, font=f) for l in lines] + [d0.textlength(sub.upper(), font=fs) if sub else 0])) + 120
    h = len(lines) * int(size * 1.05) + (80 if sub else 0) + 60
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 20
    for l in lines:
        lw = d.textlength(l, font=f)
        d.text(((w - lw) / 2, y), l, font=f, fill=(255, 255, 255, 255), stroke_width=9, stroke_fill=(15, 15, 18, 255))
        y += int(size * 1.05)
    if sub:
        sw = d.textlength(sub.upper(), font=fs)
        d.rounded_rectangle(((w - sw) / 2 - 24, y + 4, (w + sw) / 2 + 24, y + 64), radius=12, fill=hexrgb(color) + (255,))
        d.text(((w - sw) / 2, y + 10), sub.upper(), font=fs, fill=(255, 255, 255, 255))
    return np.asarray(img)


@lru_cache(maxsize=64)
def lower_third(title: str, sub: str):
    f, fs = font("Inter-ExtraBold.otf", 40), font("Inter-Bold.otf", 26)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    w = int(max(d0.textlength(title.upper(), font=f), d0.textlength(sub.upper(), font=fs))) + 80
    img = Image.new("RGBA", (w, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 120), fill=(12, 16, 30, 215))
    d.rectangle((0, 0, 12, 120), fill=(179, 32, 43, 255))
    d.text((34, 14), title.upper(), font=f, fill=(255, 255, 255, 255))
    d.text((36, 70), sub.upper(), font=fs, fill=(255, 214, 77, 255))
    return np.asarray(img)


@lru_cache(maxsize=4)
def show_bug(ep_n: int):
    f = font("Inter-ExtraBold.otf", 26)
    img = Image.new("RGBA", (520, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 8, 8, 52), fill=(179, 32, 43, 230))
    d.text((20, 14), f"NURSE MARIE PIERRE · EP. {ep_n}", font=f, fill=(255, 255, 255, 200),
           stroke_width=3, stroke_fill=(0, 0, 0, 160))
    return np.asarray(img)


def pages(words: list[str], limit: int) -> list[tuple[int, int]]:
    """Split a long line into short pages (bubble-sized), preferring to break after punctuation."""
    out, a, n = [], 0, len(words)
    while a < n:
        b = min(n, a + limit)
        if b < n:
            for k in range(b, a + max(4, limit // 2), -1):     # break after , . ! ? if possible
                if words[k - 1][-1:] in ",.!?;:":
                    b = k
                    break
        out.append((a, b))
        a = b
    return out


_HALO: dict = {}


def halo(img: np.ndarray, color: str) -> np.ndarray:
    """Soft glow in the character's color around their outline (cached per sprite)."""
    key = (id(img), color)
    if key not in _HALO:
        if len(_HALO) > 200:
            _HALO.clear()
        a = img[..., 3]
        small = cv2.resize(a, (a.shape[1] // 4, a.shape[0] // 4), interpolation=cv2.INTER_AREA)
        small = cv2.dilate(small, np.ones((5, 5), np.uint8))
        small = cv2.GaussianBlur(small, (0, 0), 4)
        glow = cv2.resize(small, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        glow = np.clip(glow * 1.6, 0, 235).astype(np.uint8)
        out = np.zeros_like(img)
        out[..., :3] = hexrgb(color)
        out[..., 3] = glow
        _HALO[key] = (img, out)              # keep img alive so its id stays unique
    return _HALO[key][1]


@lru_cache(maxsize=32)
def floor_glow(color: str):
    g = np.zeros((120, 380, 4), np.uint8)
    cv2.ellipse(g, (190, 60), (170, 42), 0, 0, 360, hexrgb(color) + (235,), -1, cv2.LINE_AA)
    cv2.ellipse(g, (190, 60), (170, 42), 0, 0, 360, (255, 255, 255, 255), 4, cv2.LINE_AA)
    g = cv2.GaussianBlur(g, (0, 0), 5)
    return g


def vignette_dim(frame, amount):
    if amount > 0:
        frame[:] = (frame.astype(np.uint16) * int(256 * (1 - amount)) >> 8).astype(np.uint8)


# ------------------------------------------------------------------ timeline
class Episode:
    def __init__(self, script: dict, bible: dict, fps: int = 24):
        self.s, self.b, self.fps = script, bible, fps
        self.chars = {c["id"]: c for c in bible["characters"]}
        self.sets = {st["id"]: st for st in bible["sets"]}
        self.hospital = bible.get("hospital", {}).get("name", "")
        self.events: list[dict] = []        # lines and cards in time order
        self.scenes: list[dict] = []        # visual blocks with start/end
        self.audio_parts: list[tuple] = []  # (t, array, gain)
        self.t = 0.0

    # -- building
    def _voice_of(self, who):
        if who == NARRATOR:
            return self.b.get("narrator_voice", "bm_george"), 1.0
        c = self.chars[who]
        return c.get("voice", "af_bella"), c.get("speed", 1.0)

    # -- "show what is narrated": pick a set / characters for a narrator line
    _PLACE_WORDS = {"hospital": ("hospital", "station", "unit", "floor", "celestine", "4 west", "ward", "shift"),
                    "apartment": ("apartment", "home", "flat", "bedroom", "kitchen", "couch"),
                    "break": ("break room", "breakroom", "lounge", "locker"), "office": ("office", "manager"),
                    "parking": ("parking", "garage", "car"), "restaurant": ("restaurant", "dinner", "date"),
                    "bar": ("bar", "drinks", "club"), "street": ("street", "brooklyn", "subway", "outside", "city"),
                    "park": ("park",), "patient": ("patient room", "room 2", "room 3", "room 4", "bedside")}

    def _show_for(self, ln: dict, block: dict):
        """(set id, [character ids]) the picture should show while the narrator speaks, or (None, None)."""
        show = ln.get("show") if isinstance(ln.get("show"), dict) else {}
        sid = show.get("set") if show.get("set") in self.sets else None
        chars = [c for c in (show.get("characters") or []) if c in self.chars]
        text = " " + ln["text"].lower() + " "
        if not chars:                         # characters named in the narration
            for c in self.chars.values():
                parts = [p.strip(".,").lower() for p in c["name"].split() if p.strip(".,").lower() not in ("dr", "nurse", "mr", "mrs", "ms")]
                if any(len(p) > 2 and re.search(rf"\b{re.escape(p)}\b", text) for p in parts):
                    chars.append(c["id"])
            chars = chars[:3]
        if not sid:                           # a place named in the narration
            best, score = None, 0
            for st in self.sets.values():
                name = (st.get("name", "") + " " + st["id"].replace("_", " ")).lower()
                sc = 0
                for key, words in self._PLACE_WORDS.items():
                    if any(w in text for w in words) and (key in name or any(w in name for w in words)):
                        sc += 2 if key != "hospital" else 1
                if sc > score:
                    best, score = st["id"], sc
            if best and best != block.get("set"):
                sid = best
        on_stage = set(block.get("chars") or [])
        if block.get("kind") == "scene" and not sid and set(chars) <= on_stage:
            return None, None                 # already on screen: no cut
        if not sid and not chars:
            return None, None
        return sid or block.get("set"), chars or [c for c in block.get("chars", []) if c in self.chars][:3]

    def _line(self, ln: dict, block: dict):
        v, sp = self._voice_of(ln["who"])
        ln["text"] = voices.real_sites(ln["text"])          # bubbles and captions show the real address, never "dot com"
        a, words = voices.speak(ln["text"], v, sp, ln.get("style", "say"))
        start = self.t + 0.05
        if ln.get("sfx"):
            fx = sound.sfx(ln["sfx"], len(self.events))
            self.audio_parts.append((max(0.0, start - 0.15), fx, 0.75))
            if ln["sfx"] in ("dramatic_sting", "monitor_alarm", "slam", "phone_ring", "heartbeat"):
                start += min(1.0, len(fx) / SR * 0.5)
        self.audio_parts.append((start, a, 1.0))
        end = start + len(a) / SR
        ev = dict(ln, kind="line", start=start, end=end, words=[(w, start + s, start + e) for w, s, e in words],
                  mouth=voices.mouth_track(a, self.fps), block=block)
        # OWNER RULE: show what is narrated - the writer's "moment", or one found from the words
        mom = ln.get("moment") if ln.get("moment") in moments.MOMENTS else None
        if str(ln.get("moment") or "").startswith("pic:") and ln["moment"][4:] in (self.b.get("pictures") or {}):
            mom = ln["moment"]                     # a picture the bot designed itself
        if ln["who"] == NARRATOR:
            if not mom and not (isinstance(ln.get("show"), dict) and ln["show"].get("set") in self.sets):
                mom = moments.pick_moment(ln["text"])
            if not mom:
                ev["show_set"], ev["show_chars"] = self._show_for(ln, block)
        if mom:
            ev["moment"] = mom
            snd = (self.b["pictures"][mom[4:]]["spec"].get("sound") if mom.startswith("pic:") else moments.sound_for(mom))
            if not ln.get("sfx") and snd:
                self.audio_parts.append((max(0.0, start - 0.1), sound.sfx(snd, len(self.events)), 0.55))
        self.events.append(ev)
        self.t = end + (NGAP if ln["who"] == NARRATOR else GAP)
        return ev

    def _block(self, kind, set_id=None, time="day", chars=(), clock=None, **kw):
        hm = parse_clock(clock) or {"night": (2, 40), "evening": (19, 0)}.get(time, (10, 0))
        b = dict(kind=kind, set=set_id, time=time, chars=list(chars), start=self.t, hour=hm[0], minute=hm[1], **kw)
        self.scenes.append(b)
        return b

    def _close(self, b):
        b["end"] = self.t

    def build(self, prev_set: str | None = None, prev_chars: list | None = None):
        s = self.s
        first_set = s["scenes"][0]["set"] if s["scenes"] else list(self.sets)[0]
        first_chars = [c for c in (s["scenes"][0].get("characters", []) if s["scenes"] else []) if c in self.chars][:3]
        last = s["scenes"][-1] if s["scenes"] else {}
        last_chars = [c for c in last.get("characters", []) if c in self.chars][:3]
        # 1. show bumper
        b = self._block("bumper", first_set, "night")
        self.audio_parts.append((0.0, sound.theme(6.0), 0.9))
        self.t = 5.0
        self._close(b)
        # 2. recap
        if s.get("recap"):
            rset = prev_set if prev_set in self.sets else first_set
            rchars = [c for c in (prev_chars or []) if c in self.chars][:3] or first_chars
            b = self._block("recap", rset, "day", rchars, card=("PREVIOUSLY ON", "Nurse Marie Pierre"), live=True,
                            ambience=self.sets.get(rset, {}).get("ambience", "hospital"))
            self.audio_parts.append((self.t, sound.sfx("whoosh"), 0.5))
            self.t += 1.6
            for line in s["recap"]:
                item = line if isinstance(line, dict) else {"text": str(line)}
                self._line({"who": NARRATOR, "text": item["text"], "show": item.get("show"), "moment": item.get("moment")}, b)
            self._close(b)
        # 3. tonight's intro
        b = self._block("intro", first_set, s["scenes"][0].get("time", "day") if s["scenes"] else "day", first_chars,
                        clock=s["scenes"][0].get("clock") if s["scenes"] else None,
                        card=(s["title"], f"Episode {s['n']}"), live=True,
                        ambience=self.sets.get(first_set, {}).get("ambience", "hospital"))
        self.audio_parts.append((self.t, sound.sfx("dramatic_sting"), 0.45))
        self.t += 2.2
        for line in s.get("intro", []):
            item = line if isinstance(line, dict) else {"text": str(line)}
            self._line({"who": NARRATOR, "text": item["text"], "show": item.get("show"), "moment": item.get("moment")}, b)
        self._close(b)
        # 4. scenes
        for i, sc in enumerate(s["scenes"]):
            st = self.sets.get(sc["set"]) or next(iter(self.sets.values()))
            b = self._block("scene", st["id"], sc.get("time", "day"), [c for c in sc.get("characters", []) if c in self.chars],
                            clock=sc.get("clock"),
                            title=st.get("name", ""), card_text=sc.get("card", ""), ambience=st.get("ambience", "hospital"),
                            live=True)
            self.audio_parts.append((self.t, sound.sfx("whoosh", i), 0.45))
            self.t += 1.2 + (1.4 if sc.get("card") else 0)
            state = {c: ("neutral", "stand") for c in b["chars"]}
            if "marie" in state and st["spec"].get("kind") == "hospital":
                state["marie"] = ("neutral", "clipboard")
            for ln in sc["lines"]:
                if not str(ln.get("text", "")).strip():
                    continue
                if ln.get("who") not in self.chars:
                    ln = dict(ln, who=NARRATOR)          # unknown speaker: the narrator says it
                if ln["who"] != NARRATOR and ln["who"] not in b["chars"]:
                    b["chars"].append(ln["who"])
                    state[ln["who"]] = ("neutral", "stand")
                if ln["who"] != NARRATOR:
                    state[ln["who"]] = (ln.get("expr", "neutral"), ln.get("pose", "stand"))
                ev = self._line(ln, b)
                ev["state"] = dict(state)
            b["chars"] = b["chars"][:4]
            self.t += 0.6
            self._close(b)
        # 5. lesson card, to be continued, next time
        if s.get("lesson"):
            lset = last.get("set", first_set)
            b = self._block("lesson", lset, last.get("time", "night"), last_chars, card=("Tonight's lesson", ""), live=True,
                            clock=last.get("clock"),
                            ambience=self.sets.get(lset, {}).get("ambience", "hospital"))
            self.t += 1.0
            said = " ".join(l["text"].lower() for l in s["scenes"][-1]["lines"][-6:]) if s["scenes"] else ""
            if "lesson" not in said:
                self._line({"who": NARRATOR, "text": f"Tonight's lesson: {s['lesson']}"}, b)
            else:
                self.t += 3.0
            self._close(b)
        b = self._block("tbc", None, "night", card=("To be continued...", ""))
        self.audio_parts.append((self.t, sound.sfx("dramatic_sting", 9), 0.8))
        self.t += 3.2
        self._close(b)
        if s.get("next_time"):
            b = self._block("next", None, "night", card=("Next time on", "Nurse Marie Pierre"))
            self.t += 1.4
            self._line({"who": NARRATOR, "text": s["next_time"]}, b)
            self._close(b)
        b = self._block("end", None, "night", card=("Subscribe", "New episode every day · 5 AM"))
        self.audio_parts.append((self.t, sound.theme(6.0), 0.8))
        self.t += 9.0
        self._close(b)
        self.total = self.t
        print(f"[episode] timeline {self.total / 60:.1f} min, {sum(1 for e in self.events if e['kind'] == 'line')} lines")
        return self

    # -- audio
    def write_audio(self, path: str):
        n = int(self.total * SR) + SR
        mix = np.zeros(n, np.float32)
        for b in self.scenes:
            if b.get("live"):
                amb = sound.ambience(b.get("ambience", "hospital"), b["end"] - b["start"] + 1.0, hash(b["set"]) % 1000)
                fade = np.ones(len(amb), np.float32)
                k = min(len(amb) // 3, SR)
                fade[:k] = np.linspace(0, 1, k); fade[-k:] = np.linspace(1, 0, k)
                sound.place(mix, amb * fade * 1.4, b["start"])
        dlg = np.zeros(n, np.float32)
        for t, a, g in self.audio_parts:
            sound.place(dlg, a * g, t)
        mix += dlg
        peak = float(np.abs(mix).max()) or 1.0
        mix = mix / peak * 0.92
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

    # -- video
    def _bg(self, set_id, time, hour=None, minute=None):
        if set_id is None or set_id not in self.sets:
            return np.full((H, W, 3), (14, 16, 28), np.uint8), None
        st = self.sets[set_id]
        spec = dict(st["spec"], time=time)
        if hour is not None:                       # the wall clock shows the story time
            spec.update(hour=int(hour), minute=int(minute or 0) // 5 * 5)
        spec.setdefault("id", set_id)
        return sets.render(spec, self.hospital)

    def _positions(self, chars, kind):
        n = len(chars)
        xs = {1: [0.5], 2: [0.33, 0.67], 3: [0.22, 0.5, 0.78], 4: [0.16, 0.39, 0.61, 0.84]}.get(n, [])
        feet = 1060 if kind != "car" else 1240
        return {c: (int(W * x), feet) for c, x in zip(chars, xs)}

    def render(self, out_mp4: str, wav: str, seconds: float | None = None):
        dur = min(self.total, seconds) if seconds else self.total
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(self.fps), "-i", "-", "-i", wav, "-t", f"{dur:.2f}",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
               "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-movflags", "+faststart", out_mp4]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        nframes = int(dur * self.fps)
        bi = li = 0
        lines = [e for e in self.events if e["kind"] == "line"]
        for fi in range(nframes):
            t = fi / self.fps
            while bi + 1 < len(self.scenes) and t >= self.scenes[bi + 1]["start"]:
                bi += 1
            while li + 1 < len(lines) and t >= lines[li + 1]["start"]:
                li += 1
            ln = lines[li] if lines and lines[li]["start"] <= t <= lines[li]["end"] + 0.6 and lines[li]["block"] is self.scenes[bi] else None
            p.stdin.write(self.frame(t, self.scenes[bi], ln).tobytes())
            if fi % (self.fps * 60) == 0:
                print(f"[render] {t / 60:.1f}/{dur / 60:.1f} min")
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError("ffmpeg failed")

    def _moment_frame(self, t: float, b: dict, ln: dict) -> np.ndarray:
        """Full-screen moment (engine/moments.py) while the narrator describes it, with a slow push-in."""
        marie = self.chars.get("marie", {}).get("spec", {})
        k = abs(hash(ln["text"])) % 997
        opts = {"time": b.get("time", "day"), "hour": b.get("hour", 10), "minute": b.get("minute", 0),
                "skin": moments.SKINS[k % len(moments.SKINS)] if ln["moment"] in ("patient_bed", "iv_drip", "stretcher") else marie.get("skin", "#7a4a2e"),
                "scrubs": marie.get("top", "#1f2b4d"), "text": ln["text"] if ln.get("who") != NARRATOR else "",
                "caller": ln.get("caller"), "seed": k, "cast": {c: v for c, v in self.chars.items() if v.get("spec")},
                "here": [c for c in (b.get("chars") or []) if isinstance(c, str)], "hospital": (self.hospital or "").upper()}
        lt = max(0.0, t - ln["start"] + 0.2)
        if ln["moment"].startswith("pic:"):
            pic = self.b["pictures"][ln["moment"][4:]]
            f = moments.render_custom(pic["spec"], lt, dict(opts, desc=pic.get("desc", "") + " " + ln["moment"][4:].replace("_", " ")))
        else:
            f = moments.render(ln["moment"], lt, opts)
        # OWNER RULE: the same picture never looks the same twice - each line gets its own camera:
        # a different starting zoom, focus point and direction (push in or pull back)
        cr = random.Random(k * 31 + 7)
        z0, cx, cy = cr.uniform(1.0, 1.1), W / 2 + cr.uniform(-110, 110), H / 2 + cr.uniform(-60, 60)
        z = z0 + (0.05 if cr.random() < 0.7 else -0.04) * min(1.0, lt / 6.0)
        z = max(1.0, z)
        M = np.float32([[z, 0, cx - cx * z], [0, z, cy - cy * z]])
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if b["kind"] == "scene":
            paste(f, show_bug(self.s["n"]), 30, 26)
        return f

    def frame(self, t: float, b: dict, ln: dict | None) -> np.ndarray:
        if ln and ln.get("show_set") and ln["start"] - 0.2 <= t <= ln["end"] + 0.3 and ln["show_set"] in self.sets:
            b = dict(b, set=ln["show_set"], chars=ln.get("show_chars") or [], live=True, title=self.sets[ln["show_set"]].get("name", ""),
                     start=ln["start"] - 3.3, card_text="")      # start offset: no lower-third, no entry slide
        kind = b["kind"]
        if ln and ln.get("moment") and ln["start"] - 0.2 <= t <= ln["end"] + 0.3:
            try:
                return self._moment_frame(t, b, ln)
            except Exception as e:               # a picture that fails to draw never stops the episode
                print(f"[moments] '{ln['moment']}' could not be drawn ({e}) - showing the scene instead")
                ln["moment"] = None                  # don't try this picture again for the rest of the line
        bg, fg = self._bg(b["set"], b["time"], b.get("hour"), b.get("minute"))
        f = bg.copy()
        lt = t - b["start"]
        speaker = ln["who"] if ln else None
        cam_target = None
        live = bool(b.get("live")) and b["set"] in self.sets
        if live:
            pos = self._positions(b["chars"], self.sets[b["set"]]["spec"].get("kind"))
            state = (ln or {}).get("state") or {c: ("neutral", "stand") for c in b["chars"]}
            for idx, c in enumerate(b["chars"]):
                if c not in self.chars or c not in pos:
                    continue
                x, feet = pos[c]
                expr, pose = state.get(c, ("neutral", "stand"))
                talking = speaker == c and ln["start"] <= t <= ln["end"]
                mouth = 0
                if talking:
                    k = int((t - ln["start"]) * self.fps)
                    mouth = int(ln["mouth"][min(k, len(ln["mouth"]) - 1)])
                if ln and ln.get("style") == "thought" and speaker == c:
                    mouth = 0
                blink = ((t + idx * 1.3) % 3.7) < 0.13
                tx = pos.get(speaker, (W / 2, 0))[0] if speaker and speaker != c and speaker in pos else W / 2
                look = max(-1.0, min(1.0, (tx - x) / 500))
                img, an = puppet.render(self.chars[c]["spec"], pose, expr, mouth, blink, look, CHAR_H)
                bob = math.sin(t * (7 if talking else 1.6) + idx) * (5 if talking else 2.5)
                enter = max(0.0, 1 - lt / 0.35) if lt < 0.35 else 0
                someone_else = speaker and speaker != NARRATOR and speaker != c and speaker in pos
                if speaker == c:                       # who is talking: a soft halo in their color
                    paste(f, halo(img, self.chars[c].get("color", "#b3202b")),
                          x - an["feet"][0] + (enter * (-300 if x < W / 2 else 300)), feet - an["feet"][1] + bob)
                elif someone_else:                     # everyone else steps back a little
                    img = img.copy()
                    img[..., :3] = (img[..., :3].astype(np.uint16) * 190 >> 8).astype(np.uint8)
                paste(f, img, x - an["feet"][0] + (enter * (-300 if x < W / 2 else 300)), feet - an["feet"][1] + bob)
                if talking or (speaker == c):
                    cam_target = (x, feet - CHAR_H * 0.85)
        elif kind == "bumper":
            f = cv2.GaussianBlur(f, (0, 0), 9)
            vignette_dim(f, 0.55)
        if fg is not None and live:
            paste(f, fg, 0, 0)
        # camera: slow drift, push in on big moments
        z = 1.0 + 0.035 * (0.5 - 0.5 * math.cos(min(1.0, lt / 12.0) * math.pi))
        cx, cy = W / 2, H / 2
        if ln and live and (ln.get("style") == "shout" or ln.get("expr") in ("shocked", "angry", "crying")) and cam_target:
            k = min(1.0, (t - ln["start"]) / 0.5)
            z += 0.12 * k
            cx += (cam_target[0] - cx) * 0.5 * k
            cy += (cam_target[1] - cy) * 0.3 * k
        if z > 1.001:
            M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
            f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        else:
            M = np.float32([[1, 0, 0], [0, 1, 0]])
        # overlays
        if kind == "scene":
            paste(f, show_bug(self.s["n"]), 30, 26)
            if lt < 3.2:
                hh = b.get("hour", 10)
                clock_txt = f"{(hh % 12) or 12}:{b.get('minute', 0):02d} {'AM' if hh < 12 else 'PM'} · "
                lt3 = lower_third(b.get("title", ""), clock_txt + {"night": "Night", "evening": "Evening"}.get(b["time"], "Day") +
                                  (" · " + self.hospital if self.sets[b["set"]]["spec"].get("kind") == "hospital" else ""))
                paste(f, lt3, 0 if lt > 0.3 else -lt3.shape[1] * (1 - lt / 0.3), 860)
            if b.get("card_text") and 0.2 < lt < 2.6:
                c = big_card(b["card_text"], "", size=110)
                paste(f, c, (W - c.shape[1]) / 2, (H - c.shape[0]) / 2 - 80)
        if kind == "bumper":
            c = big_card("Nurse Marie Pierre", "St. Celestine Memorial · Brooklyn", size=150)
            img, an = puppet.render(self.chars["marie"]["spec"], "hip", "smug" if lt > 2 else "happy", 0,
                                    ((t % 3.1) < 0.12), -0.5, 820)
            paste(f, img, 1480 - an["feet"][0], 1110 - an["feet"][1])
            paste(f, c, 80, (H - c.shape[0]) / 2 - 40 + max(0, 1 - lt / 0.5) * 60)
        if "card" in b and kind not in ("scene", "bumper"):
            title, sub = b["card"]
            show = kind in ("tbc", "end", "next", "bumper") or lt < {"intro": 4.0, "lesson": 3.0}.get(kind, 2.0)
            if show:
                c = big_card(title, sub, size=130 if kind != "intro" else 110)
                y = (H - c.shape[0]) / 2 - (160 if kind in ("intro", "lesson", "next") and ln else 0)
                paste(f, c, (W - c.shape[1]) / 2, y)
        # dialogue / narration
        if ln and t <= ln["end"] + 0.6:
            shown = sum(1 for _, s, _ in ln["words"] if s <= t + 0.05)
            shown = max(shown, 1)
            words = ln["text"].split()
            limit = 24 if ln["who"] == NARRATOR else 14
            pg = pages(words, limit)
            a, bnd = next(((a, b_) for a, b_ in pg if shown <= b_), pg[-1])
            more = bnd < len(words)
            text = " ".join(words[a:bnd]) + (" …" if more else "")
            shown = min(shown - a, bnd - a) + (1 if more and shown >= bnd else 0)
            if ln["who"] == NARRATOR:
                pass                                   # the narrator is voice only (no caption box)
            elif live:
                c = self.chars[ln["who"]]
                pos = self._positions(b["chars"], self.sets[b["set"]]["spec"].get("kind"))
                x, feet = pos.get(ln["who"], (W // 2, 1060))
                head_top = feet - CHAR_H * 0.98
                mx = M[0, 0] * x + M[0, 2]
                my = M[1, 1] * (head_top + CHAR_H * 0.05) + M[1, 2]
                img, tip = bubble(text, shown, ln.get("style", "say"), c["name"].split()[0], c.get("color", "#b3202b"),
                                  0, False)
                bx = min(max(mx - tip[0], 20), W - img.shape[1] - 20)
                by = max(my - tip[1] - 30, 70)
                paste(f, img, bx, by)
        return f


# ------------------------------------------------------------------ thumbnail
def thumbnail(script: dict, bible: dict, out_jpg: str):
    chars = {c["id"]: c for c in bible["characters"]}
    th = script.get("thumbnail", {}) or {}
    sc = script["scenes"][len(script["scenes"]) // 2] if script["scenes"] else None
    st = next((s for s in bible["sets"] if sc and s["id"] == sc.get("set")), bible["sets"][0] if bible["sets"] else None)
    if st:
        bg, _ = sets.render(dict(st["spec"], time=sc.get("time", "night") if sc else "night"), bible.get("hospital", {}).get("name", ""))
    else:
        bg = np.full((1080, 1920, 3), (40, 30, 50), np.uint8)
    img = Image.fromarray(bg).filter(ImageFilter.GaussianBlur(4)).resize((1280, 720))
    arr = np.asarray(img).copy()
    vignette_dim(arr, 0.25)
    main = th.get("character") if th.get("character") in chars else "marie"
    other = th.get("other") if th.get("other") in chars and th.get("other") != main else None
    expr = th.get("expr") if th.get("expr") in puppet.EXPRS else "shocked"
    a, an = puppet.render(chars[main]["spec"], "hip" if expr != "shocked" else "hands_up", expr, 2 if expr == "shocked" else 0,
                          False, -0.5, 1300)
    paste(arr, a, 1000 - an["feet"][0], 720 + 560 - an["feet"][1])
    if other:
        o, on = puppet.render(chars[other]["spec"], "crossed", "smug", 0, False, 0.5, 1100)
        paste(arr, o, 1230 - on["feet"][0], 720 + 520 - on["feet"][1])
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    text = (th.get("text") or script["title"]).upper()
    f = font("Bangers-Regular.ttf", 120)
    lines = wrap(text, f, 640, d)[:3]
    y = 90
    for i, l in enumerate(lines):
        d.text((50, y), l, font=f, fill=(255, 214, 77) if i == len(lines) - 1 else (255, 255, 255), stroke_width=10,
               stroke_fill=(10, 10, 12))
        y += 122
    ef = font("Inter-ExtraBold.otf", 40)
    lab = f"EP. {script['n']}"
    w = d.textlength(lab, font=ef)
    d.rectangle((50, 630 - 6, 50 + w + 40, 630 + 56), fill=(179, 32, 43))
    d.text((70, 630), lab, font=ef, fill=(255, 255, 255))
    d.rectangle((0, 708, 1280, 720), fill=(179, 32, 43))
    im.convert("RGB").save(out_jpg, quality=90)
    return out_jpg


# ------------------------------------------------------------------ vertical Short
def short(mp4: str, start: float, length: float, title: str, out: str) -> str:
    def esc(s):
        return s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")
    fbold = os.path.join(FONTS, "Bangers-Regular.ttf")
    fint = os.path.join(FONTS, "Inter-ExtraBold.otf")
    vf = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2,eq=brightness=-0.15[bg];"
          "[b]scale=-2:1080,crop=1080:1080:(iw-1080)/2:0[fg];[bg][fg]overlay=0:420,"
          f"drawtext=fontfile='{fbold}':text='{esc(title.upper()[:40])}':fontsize=78:fontcolor=white:borderw=6:bordercolor=black:x=(w-tw)/2:y=210,"
          f"drawtext=fontfile='{fint}':text='FULL EPISODE ON THE CHANNEL':fontsize=46:fontcolor=white:box=1:boxcolor=0xb3202b@1:boxborderw=18:x=(w-tw)/2:y=1600[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(0, start):.2f}", "-t", f"{length:.2f}", "-i", mp4,
                    "-filter_complex", vf, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-c:a", "aac", "-b:a", "160k", "-af", f"afade=t=in:d=0.5,afade=t=out:st={length - 1.2:.2f}:d=1.2",
                    "-movflags", "+faststart", out], check=True)
    return out


def cliffhanger_time(ep: Episode) -> float:
    """Start of the last scene's final 50 seconds: the cliffhanger moment for the Short."""
    scenes = [b for b in ep.scenes if b["kind"] == "scene"]
    if not scenes:
        return 0.0
    return max(scenes[-1]["start"], scenes[-1]["end"] - 50)
