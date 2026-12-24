"""Makes a Short or a long video from its script and its shot list.

python -m engine.story 1 short_1                    # the whole thing, on this computer
python -m engine.story 1 short_1 --voices           # voices and music only
python -m engine.story 1 short_1 --sheet            # one small picture of every shot, to check them
python -m engine.story 1 short_1 --piece 3 --of 8   # one piece of the picture (each GitHub machine does one)
python -m engine.story 1 short_1 --join --of 8      # put the pieces and the sound together
"""
import argparse
import io
import json
import os

import soundfile as sf
import yaml

from . import director, film, script, story_score, voices
from .show import CONFIG, out, path

LONGEST = 175          # YouTube takes Shorts up to 180 seconds
AFTER = 2.6            # the last picture stays this long after the last word


def read_shots(number: int, name: str) -> list[dict]:
    """The shot list. (YAML reads the word "on" as yes, so it is turned back into a word.)"""
    def words(x):
        if isinstance(x, dict):
            return {"on" if k is True else k: words(v) for k, v in x.items()}
        return [words(v) for v in x] if isinstance(x, list) else x
    return words(yaml.safe_load(open(path("episodes", f"{number:03d}", f"{name}.shots.yaml"), encoding="utf-8")))


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("number", type=int)
    p.add_argument("name", nargs="?", default="script")
    for flag in ("voices", "sheet", "join", "sound"):
        p.add_argument(f"--{flag}", action="store_true")
    p.add_argument("--piece", type=int)
    p.add_argument("--of", type=int, default=1)
    a = p.parse_args()
    tag = f"{a.number:03d}_{a.name}"
    fmt = "short" if a.name.startswith("short") else "long"
    fps = CONFIG[fmt]["fps"]
    shots = read_shots(a.number, a.name)
    by_bot = any("cue" in s for s in shots)                 # a story the bot wrote: its pictures get their moments after the voices
    saved, timed = out(f"{tag}_lines.json"), out(f"{tag}_shots.json")
    if a.voices or not os.path.exists(saved):
        said = script.read(a.number, a.name)["lines"]
        sound, lines = voices.record(said)
        if by_bot and fmt == "short" and lines[-1]["end"] + AFTER > LONGEST:
            voices.FASTER = min(1.15, (lines[-1]["end"] + AFTER) / LONGEST * 1.03)
            print(f"[story] too long for a Short: everybody talks {voices.FASTER:.2f} times faster", flush=True)
            sound, lines = voices.record(said)
        story = json.load(open(out(f"{tag}_story.json"), encoding="utf-8")) if by_bot and os.path.exists(out(f"{tag}_story.json")) else {}
        short_by = story.get("seconds", 0) - lines[-1]["end"] - AFTER
        if story.get("hand") and short_by > 1:                   # the pauses between the lines fill up what is missing, a little each
            more = min(.35, short_by / len(said))
            sound, lines = voices.record([l | {"gap": l.get("gap", .2) + more} for l in said])
        sf.write(out(f"{tag}_voice.wav"), sound, voices.RATE)
        json.dump(lines, open(saved, "w"))
        if by_bot:
            json.dump(director.time_shots(shots, lines, lines[-1]["end"] + AFTER), open(timed, "w"))
    lines = json.load(open(saved))
    if by_bot:
        shots = json.load(open(timed))
    seconds = round(lines[-1]["end"] + AFTER, 2)
    frames = int(seconds * fps)
    give = {"SHOTS": shots, "LENGTH": seconds, **({"DRAW": 2 / 3} if a.sheet else {})}
    piece = lambda i: out(f"{tag}_{i:02d}.mp4")
    print(f"[story] {tag}: {seconds} s, {len(shots)} shots, {frames} pictures", flush=True)
    if a.sheet or a.voices or a.sound:
        with film.camera("story", lines, fmt, give) as shoot:
            cuts = shoot.page.evaluate("window.CUTS")
            if a.sheet:
                sheet(shoot, cuts, tag)
        voice, _ = sf.read(out(f"{tag}_voice.wav"), dtype="float32")
        sf.write(out(f"{tag}.wav"), story_score.score(voice, lines, shots, cuts, seconds), story_score.SR)
    elif a.join:
        print("[story]", film.join([piece(i + 1) for i in range(a.of)], out(f"{tag}.wav"), out(f"{tag}.mp4")))
    elif a.piece:
        film.film("story", lines, *film.share(frames, a.piece, a.of), piece(a.piece), fmt, fps, give)
    else:
        film.film("story", lines, 0, frames, piece(1), fmt, fps, give)
        print("[story]", film.join([piece(1)], out(f"{tag}.wav"), out(f"{tag}.mp4")))


def sheet(shoot, cuts, tag, across=8) -> None:
    """A small picture of every shot, near its end, with its number."""
    from PIL import Image, ImageDraw
    small = []
    for i, (start, end) in enumerate(cuts):
        im = Image.open(io.BytesIO(shoot(start + (end - start) * .72)))
        im = im.resize((240, 240 * im.height // im.width))
        ImageDraw.Draw(im).text((6, 4), f"{i}  {start:.1f}s", fill="white", stroke_width=2, stroke_fill="black")
        small.append(im)
    w, h = small[0].size
    for n in range(0, len(small), across * 3):
        part = small[n:n + across * 3]
        page = Image.new("RGB", (across * w, (len(part) + across - 1) // across * h))
        for i, im in enumerate(part):
            page.paste(im, (i % across * w, i // across * h))
        page.save(out(f"{tag}_sheet_{n // (across * 3)}.jpg"), quality=88)


if __name__ == "__main__":
    main()
