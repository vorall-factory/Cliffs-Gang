"""Music and silly sounds for any story, all made from numbers (nothing to license).

score(voice, lines, shots, cuts, seconds) -> the final mix. A shot asks for sounds by name: sfx: [boing, [honk, 0.4]]  (0.4 s into the shot).
"""
from __future__ import annotations

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

from .voices import RATE as VOICE_RATE

SR = 48000
R = np.random.default_rng(11)
time = lambda d: np.arange(int(d * SR)) / SR
note = lambda n: 440 * 2 ** ((n - 69) / 12)
band = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
noise = lambda d: R.normal(size=int(d * SR))
fade = lambda x, a=.004, b=.02: x * np.minimum(1, time(len(x) / SR + 1e-3)[:len(x)] / a) * np.minimum(1, time(len(x) / SR + 1e-3)[:len(x)][::-1] / b)


def glide(f0, f1, d, power=1.0, shape=np.sin):
    q = time(d)
    return shape(2 * np.pi * np.cumsum(f0 + (f1 - f0) * (q / d) ** power) / SR)


def pluck(n, d=.45, decay=8, h=(1, .35, .16, .06)):
    q = time(d)
    return sum(a * np.sin(2 * np.pi * note(n) * (k + 1) * q) * np.exp(-q * decay * (1 + .5 * k)) for k, a in enumerate(h)) * np.minimum(1, q * 400)


def brass(n, d, vib=0.0):
    q = time(d)
    ph = 2 * np.pi * np.cumsum(note(n) * (1 + vib * np.sin(2 * np.pi * 6 * q))) / SR
    return fade(sum(np.sin(ph * k) / k ** 1.1 for k in range(1, 9)), .025, .06) * .5


def chain(*parts):
    """[(start, sound)] -> one sound."""
    n = max(int(s * SR) + len(a) for s, a in parts)
    x = np.zeros(n)
    for s, a in parts:
        i = int(s * SR)
        x[i:i + len(a)] += a
    return x


def honk():
    q = time(.36)
    f = 300 * (1 + .16 * np.sin(np.pi * q / .36)) * (1 + .03 * np.sin(2 * np.pi * 34 * q))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(ph * k) * w for k, w in ((1, .5), (2, .9), (3, 1), (4, .7), (5, .5), (7, .3)))
    return fade(np.tanh(1.4 * band(x, 380, 2600)), .02, .07) * .55


def thunder():
    q = time(1.5)
    return (band(noise(1.5), 40, 260) * 3 * np.exp(-q * 2.6) * (1 + .5 * np.sin(2 * np.pi * 7 * q)) + band(noise(1.5), 800, 5000) * np.exp(-q * 16)) * .5


SOUND = {
    "pop": lambda: fade(glide(420, 980, .1), .002, .04) * .5,
    "ding": lambda: chain((0, pluck(88, 1.0, 5, (1, 0, .3))), (.07, pluck(95, 1.0, 5, (1, 0, .3)))) * .32,
    "boing": lambda: fade(glide(150, 420, .5, .5) * (1 + .7 * np.sin(2 * np.pi * 21 * time(.5))) * np.exp(-time(.5) * 5)) * .5,
    "whoosh": lambda: band(noise(.45), 400, 4500) * np.sin(np.pi * time(.45) / .45) ** 2 * .5,
    "honk": honk,
    "thunder": thunder,
    "rain": lambda: fade(band(noise(2.6), 1500, 9000), .25, .9) * .10,
    "drum": lambda: chain((0, fade(glide(150, 48, .35, .4)) * np.exp(-time(.35) * 8)), (0, band(noise(.2), 900, 7000) * np.exp(-time(.2) * 22) * .5)) * .8,
    "airhorn": lambda: chain(*((i * .17, fade(np.tanh(sum(np.sign(np.sin(2 * np.pi * f * time(.13 if i < 2 else .45))) for f in (466, 554, 622)) * .5), .004, .03)) for i in range(3))) * .17,
    "waddle": lambda: chain(*((i * .24, fade(glide(300 - 60 * (i % 2), 180, .07)) * .6) for i in range(6)), *((i * .24, pluck(55 + 5 * (i % 2), .25, 14)) for i in range(6))) * .55,
    "magic": lambda: chain(*((i * .055, pluck(n, .8, 6, (1, 0, .25))) for i, n in enumerate((74, 78, 81, 86, 90, 93)))) * .17,
    "snore": lambda: chain((0, band(noise(.55), 90, 420) * np.sin(np.pi * time(.55) / .55) * (1 + np.sign(np.sin(2 * np.pi * 31 * time(.55)))) * .9), (.62, fade(glide(700, 1100, .4)) * .16)),
    "cricket": lambda: chain(*((j * .5 + i * .045, fade(np.sin(2 * np.pi * 4300 * time(.028)), .004, .01)) for j in range(3) for i in range(4))) * .16,
    "choir": lambda: fade(sum(np.sin(2 * np.pi * note(n) * time(1.5) + .5 * np.sin(2 * np.pi * 5 * time(1.5))) for n in (65, 69, 72, 77, 81)), .3, .5) * .09,
    "inflate": lambda: chain((0, fade(glide(180, 620, .75, .8, lambda p: np.tanh(3 * np.sin(p)))) * .22), (.78, fade(glide(420, 980, .1), .002, .04) * .5)),
    "fanfare": lambda: chain(*((s, brass(n, d)) for s, n, d in ((0, 67, .1), (.12, 67, .1), (.24, 72, .12), (.38, 76, .42)))) * .16,
    "tumble": lambda: chain(*((i * .145, fade(glide(230 - 14 * i, 80, .12, .5)) * .8) for i in range(9)), *((i * .145, pluck(84 - i * 3, .2, 16)) for i in range(9))) * .55,
    "wrong": lambda: chain((0, fade(np.sign(np.sin(2 * np.pi * 155 * time(.16))))), (.2, fade(np.sign(np.sin(2 * np.pi * 116 * time(.4)))))) * .14,
    "powerdown": lambda: fade(glide(620, 45, .8, .6, lambda p: np.tanh(2 * np.sin(p)))) * .32,
    "owl": lambda: chain((0, fade(glide(390, 350, .2), .04, .08)), (.3, fade(glide(400, 330, .42), .05, .2))) * .32,
    "slam": lambda: chain((0, band(noise(.3), 80, 1800) * np.exp(-time(.3) * 16) * 1.6), (0, fade(glide(120, 40, .4)) * np.exp(-time(.4) * 7))) * .8,
    "clank": lambda: chain(*((i * .13, sum(np.sin(2 * np.pi * f * (1 + .06 * i) * time(.3)) for f in (523, 1217, 2093, 3331)) * np.exp(-time(.3) * 17)) for i in range(3))) * .09,
    "bonk": lambda: chain((0, sum(np.sin(2 * np.pi * f * time(1.2)) * np.exp(-time(1.2) * d) for f, d in ((196, 4), (411, 5), (733, 7), (1290, 9)))), (0, band(noise(.08), 300, 3000) * 1.5)) * .28,
    "creak": lambda: fade(glide(240, 640, .7, 1.4, lambda p: np.tanh(4 * np.sin(p))) * (1 + np.sin(2 * np.pi * 27 * time(.7))), .05, .1) * .09,
    "splash": lambda: chain((0, band(noise(.5), 500, 5000) * np.exp(-time(.5) * 9) * .8), *((.1 + i * .08, fade(glide(300 + 90 * i, 700 + 120 * i, .06)) * .4) for i in range(4))) * .5,
    "bubbles": lambda: chain(*((i * .13 + .03 * (i % 3), fade(glide(260 + 70 * (i * 3 % 5), 560 + 90 * (i * 2 % 5), .07)) * .4) for i in range(9))) * .5,
    "cheers": lambda: fade(sum(band(noise(1.4), f, f * 1.35) for f in (500, 820, 1300, 2100)), .12, .6) * .16,
    "gallop": lambda: chain(*((j * .34 + s, fade(glide(210, 90, .05)) * v) for j in range(5) for s, v in ((0, .7), (.09, .5), (.18, .9)))) * .7,
    "beep": lambda: chain((0, fade(np.sin(2 * np.pi * 1760 * time(.11)), .003, .01)), (.15, fade(np.sin(2 * np.pi * 2349 * time(.17)), .003, .02))) * .28,
    "sparkle": lambda: chain(*((i * .06, pluck(n, .5, 8, (1, 0, .3))) for i, n in enumerate((91, 95, 98, 103, 98, 103)))) * .15,
    "run": lambda: chain(*((i * .125, band(noise(.05), 200, 2400) * np.exp(-time(.05) * 60)) for i in range(16))) * .7,
    "tick": lambda: chain(*((i * .25, pluck(96 - 5 * (i % 2), .08, 60)) for i in range(4))) * .5,
    "rumble": lambda: fade(band(noise(1.9), 28, 110), .3, .5) * 2.4,
    "roll": lambda: fade(band(noise(.9), 300, 900) * (1 + np.sin(2 * np.pi * 13 * time(.9))), .05, .15) * .3,
    "wave": lambda: chain((0, fade(band(noise(2.4), 60, 900), .5, .5) * 1.3), *((i * .17, fade(glide(180 + 40 * (i % 4), 420, .09)) * .3) for i in range(12))) * .7,
    "stomp": lambda: chain((0, fade(glide(85, 26, .7, .5)) * np.exp(-time(.7) * 4) * 1.5), (0, band(noise(.4), 50, 700) * np.exp(-time(.4) * 11) * 1.3), (.12, chain(*((i * .05, pluck(80 + 3 * (i % 4), .12, 25)) for i in range(6))) * .25)),
    "sneeze": lambda: chain((0, band(noise(.42), 900, 3800) * np.linspace(0, 1, int(.42 * SR)) ** 2 * .35), (.46, band(noise(.35), 500, 6500) * np.exp(-time(.35) * 9) * 1.1)),
    "chew": lambda: chain(*((i * .27, band(noise(.16), 200, 2800) * np.exp(-time(.16) * 22) * (1 if i % 2 else 1.4)) for i in range(4))) * .9,
    "squeak": lambda: fade(glide(520, 900, .5, .5, lambda p: np.tanh(2 * np.sin(p))) * (1 + .5 * np.sin(2 * np.pi * 24 * time(.5))), .03, .12) * .16,
    "mouse": lambda: chain((0, fade(glide(1900, 3300, .3, .6)) * .25), (.3, fade(glide(3300, 1500, .4)) * .25), (0, fade(band(noise(.7), 100, 1200) * (1 + np.sin(2 * np.pi * 40 * time(.7))), .05, .2) * .7)),
    "roar": lambda: fade(np.tanh(2 * (band(noise(1.5), 60, 700) * 2.2 + glide(130, 62, 1.5, 1, np.sign) * .5)) * (1 + .4 * np.sin(2 * np.pi * 27 * time(1.5))), .08, .4) * .5,
    "gulp": lambda: chain(*((i * .19, fade(glide(420, 130, .13)) * .6) for i in range(7))) * .8,
    "burp": lambda: fade(glide(135, 95, .32, 1, lambda p: np.tanh(4 * np.sin(p))) * (1 + .6 * np.sin(2 * np.pi * 38 * time(.32))), .02, .08) * .3,
    "elevator": lambda: chain(*((i * .19, pluck(n, .5, 6, (1, .1, .2))) for i, n in enumerate((76, 79, 83, 81, 79, 76, 74, 76, 79, 76)))) * .22,
    "crash": lambda: chain((0, band(noise(1.1), 150, 7000) * np.exp(-time(1.1) * 4.5) * 1.1), *((.07 * i, sum(np.sin(2 * np.pi * f * (1 + .05 * i) * time(.35)) for f in (830, 1470, 2650)) * np.exp(-time(.35) * 12) * .12) for i in range(8))),
    "wake": lambda: chain(*((i * .07, fade(np.sin(2 * np.pi * note(n) * time(1.6)) * np.minimum(1, time(1.6) / .6), .01, .7) * .09) for i, n in enumerate((62, 69, 74, 78, 81, 86, 90)))),
    "shutter": lambda: chain(*((i * .09, band(noise(.03), 2000, 9000) * np.exp(-time(.03) * 120)) for i in range(9))) * .5,
    "dawn": lambda: chain(*((i * .1, brass(n, .9 - .06 * i)) for i, n in enumerate((60, 64, 67, 72)))) * .12,
    "stretch": lambda: fade(glide(170, 330, 1.1, 1.3, lambda p: np.tanh(3 * np.sin(p))) * (1 + .3 * np.sin(2 * np.pi * 11 * time(1.1))), .05, .1) * .16,
    "splat": lambda: chain((0, band(noise(.35), 150, 2400) * np.exp(-time(.35) * 13) * 1.6), (0, fade(glide(240, 60, .22)))) * .8,
}


def mood(shot: dict) -> str:
    if shot.get("mood"):
        return shot["mood"]
    if shot.get("flood") or shot.get("cherry") or shot.get("river"):
        return "doom"
    return "chase" if shot.get("place") == "hall" else "night" if shot.get("light") in ("night", "off") or shot.get("place") in ("yard", "window") else "stage" if shot.get("place") == "stage" else "day"


def score(voice, lines, shots, cuts, seconds):
    n = int(seconds * SR)
    v = np.interp(np.arange(len(voice) * SR // VOICE_RATE) * VOICE_RATE / SR, np.arange(len(voice)), voice)
    speech = np.zeros(n)
    speech[:min(n, len(v))] = v[:n]
    music, fx = np.zeros(n), np.zeros(n)

    def put(bus, a, at, g=1.0):
        i = int(at * SR)
        k = min(len(a), n - i)
        if i >= 0 and k > 0:
            bus[i:i + k] += a[:k] * g

    # one bed for each stretch with the same mood; a joke on the stage keeps the mood it interrupts
    parts = []
    for shot, (a, b) in zip(shots, cuts):
        m = mood(shot)
        if m == "stage":
            m = parts[-1][0] if parts else "day"
        if parts and parts[-1][0] == m:
            parts[-1][2] = b
        else:
            parts.append([m, a, b])
    hat = lambda: band(noise(.04), 6000, 14000) * np.exp(-time(.04) * 90)
    clap = lambda: band(noise(.12), 900, 4200) * np.exp(-time(.12) * 30)
    tuba = lambda p: pluck(p, .3, 7, (1, .8, .45, .25, .1))
    for m, a, b in parts:
        beat = {"day": .46, "night": .5, "chase": .34, "doom": .3, "quiet": 1.1}[m]
        chords = {"day": [(60, 64, 67), (57, 60, 64), (62, 65, 69), (55, 59, 62)], "night": [(57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 56, 59)],
                  "chase": [(57, 60, 64), (57, 60, 64), (53, 57, 60), (52, 56, 59)], "doom": [(50, 53, 57), (51, 54, 58)], "quiet": [(62, 66, 69), (59, 62, 66), (67, 71, 74), (69, 73, 76)]}[m]
        t, k = a, 0
        while t < b - .05:
            c = chords[(k // 8) % len(chords)]
            if m == "day":
                put(music, tuba(c[0] - 24 if k % 4 == 0 else c[0] - 17) if k % 2 == 0 else sum(pluck(p + 12, .16, 20) for p in c) * .4, t, .16 if k % 2 == 0 else .13)
                if k % 8 in (0, 3, 6, 7):
                    put(music, pluck((c[2], c[1], c[0] + 12, c[2])[k % 4] + 24, .3, 11, (1, 0, .3)), t + beat / 4 * (k % 3 == 0), .06)
                put(music, hat() if k % 2 else clap() * (k % 4 == 2), t, .07)
            elif m == "quiet":
                put(music, pluck((c[0], c[1], c[2], c[1] + 12)[k % 4] + 12, 1.6, 2.4, (1, 0, .2)), t, .06)
            elif m == "night":
                put(music, tuba(c[0] - 24), t, .15 if k % 4 in (0, 3) else 0)
                put(music, pluck((c[0], c[2], c[1], c[2] + 1)[k % 4] + 12, .3, 12), t + (beat / 6 if k % 2 else 0), .085)
                if k % 8 == 5:
                    put(music, pluck(c[1] + 29, .9, 5, (1, 0, .35)), t, .05)
                put(music, hat(), t + beat / 2, .035)
            else:
                put(music, tuba(c[0] - 24 + 12 * (k % 2)), t, .17)
                put(music, tuba(c[0] - 24 + 12 * (k % 2)), t + beat / 2, .10)
                put(music, pluck((c[0], c[1], c[2], c[1])[k % 4] + 12, .2, 14), t, .08)
                put(music, clap() if k % 2 else hat(), t, .10)
                put(music, hat(), t + beat / 2, .06)
            t += beat / (1 if m in ("chase", "doom") else 2) if m != "night" else beat / 2
            k += 1
    # the story takes a breath: no music in the half second before the lights go out or the pudding comes
    env = np.ones(n)
    for m, a, _ in parts[1:]:
        if m in ("night", "doom"):
            i, j = int(max(0, a - .35) * SR), int((a + .5) * SR)
            env[i:j] = np.minimum(env[i:j], .05)
    music *= np.convolve(env, np.ones(960) / 960, "same")

    for shot, (a, b) in zip(shots, cuts):
        for s in shot.get("sfx") or []:
            name, later = (s, 0.0) if isinstance(s, str) else s
            if name not in SOUND:
                raise ValueError(f"no sound called {name}")
            if name in SOUND:                                       # the writer sometimes invents a sound: then there is none
                put(fx, SOUND[name](), a + later, .62)

    room = R.normal(size=int(.5 * SR)) * np.exp(-time(.5) * 9)
    room = band(room, 300, 6000)
    room /= np.sqrt((room ** 2).sum())
    wet = lambda x: fftconvolve(x, room)[:n]
    loud = np.sqrt(sosfilt(butter(1, 6, fs=SR, output="sos"), speech ** 2).clip(0))
    under = 1 - np.clip(loud * 8, 0, 1)
    x = speech + .03 * wet(speech) + (music + .15 * wet(music)) * (.42 + .4 * under) + (fx + .1 * wet(fx)) * (.55 + .35 * under)
    x *= np.interp(np.arange(n) / SR, [0, .01, seconds - .25, seconds], [0, 1, 1, 0])
    x = np.tanh(x * 1.25)
    return np.stack([x, x], 1) * .95 / np.abs(x).max()
