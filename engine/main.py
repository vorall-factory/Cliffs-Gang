"""Nurse Marie Pierre engine: one run = the next episode written, voiced, animated and scheduled.

python -m engine.main                      # normal run: makes the episode for the next open slot
python -m engine.main --dry-run --seconds 90   # test: render the first 90 s, no upload (files in out/)
python -m engine.main --publish-now        # schedule this episode ~20 min after upload instead of the next slot
python -m engine.main --check              # check every login
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import tempfile
import time
import traceback
from zoneinfo import ZoneInfo

import yaml

from . import episode, google_io, story

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
YT_SECRET = "YT_REFRESH_TOKEN"



# OWNER RULE (all channels): a new video EVERY DAY, 7 days a week, at 5:00 AM New York time.
# Enforced here every time the settings are loaded, so an edited, missing or blank setting
# can never change the posting days or time.
OWNER_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
OWNER_TIME = "05:00"
OWNER_TZ = "America/New_York"


def load_cfg() -> dict:
    cfg = yaml.safe_load(open(os.path.join(ROOT, "config.yaml")))
    s = cfg.setdefault("schedule", {})
    if (s.get("days"), s.get("publish_time"), s.get("timezone")) != (OWNER_DAYS, OWNER_TIME, OWNER_TZ):
        print("[schedule] config.yaml differs from the owner rule - using every day at 5:00 AM New York")
    s.update(days=list(OWNER_DAYS), publish_time=OWNER_TIME, timezone=OWNER_TZ)
    return cfg


def next_slot(cfg: dict, taken: set[str], now: dt.datetime) -> dt.datetime:
    s = cfg["schedule"]
    tz = ZoneInfo(s["timezone"])
    hh, mm = map(int, s["publish_time"].split(":"))
    earliest = now.astimezone(tz) + dt.timedelta(hours=s.get("min_review_hours", 0.5)) + dt.timedelta(minutes=75)
    day = earliest.date()
    for _ in range(21):
        if DAYS[day.weekday()] in s["days"]:
            t = dt.datetime(day.year, day.month, day.day, hh, mm, tzinfo=tz)
            if t >= earliest and t.date().isoformat() not in taken:
                return t
        day += dt.timedelta(days=1)
    raise RuntimeError("no publish slot found")


def description(script: dict, cfg: dict) -> str:
    yt = script.get("youtube", {})
    parts = [yt.get("description", script.get("logline", "")).strip(),
             f"📍 {cfg['show']['hospital']} · {cfg['show']['city']}",
             f"💡 Tonight's lesson: {script.get('lesson', '')}" if script.get("lesson") else "",
             "🎬 A new episode every day at 5 AM (New York time). Subscribe so you never miss what happens next.",
             "This is a fictional animated drama. All characters, the hospital and events are fictional; nothing here is medical advice.",
             " ".join((yt.get("hashtags") or ["#NurseMariePierre"])[:3])]
    return "\n\n".join(p for p in parts if p)[:4900]


def yt_tags(raw: list, fill: list | None = None) -> list[str]:
    """The episode's own tags, then the show's tag_fill list; google_io.fit_tags keeps 400-450 characters."""
    out = []
    for t in list(raw) + ["Nurse Marie Pierre"] + list(fill or []):
        t = str(t).replace("<", "").replace(">", "").replace("#", "").strip()
        if t and t.lower() not in {x.lower() for x in out}:
            out.append(t)
    return out


REMAKE_MIN = 20                    # a scheduled episode is only swapped if it is still this many minutes from going public


def remake(args, cfg: dict, read, write_state) -> int:
    """Make a scheduled episode again from its saved script with today's code, then swap it in: the new video takes the same
    slot, and the old one is set to private (never deleted). An episode that is public, or about to be, is left alone."""
    n = args.remake
    state, bible, script = read("state.json", {"history": []}), read("bible.json", None), read(f"draft_ep_{n}.json", None)
    entry = next((h for h in state["history"] if h.get("n") == n), None)
    if not entry or not isinstance(bible, dict) or not isinstance(script, dict) or not script.get("scenes"):
        raise SystemExit(f"[remake] episode {n} has no saved script or was never uploaded")
    slot = dt.datetime.fromisoformat(entry["publish_at"])
    yt = google_io.YouTube(YT_SECRET)

    def can_swap(minutes: int) -> bool:
        left = slot - dt.datetime.now(dt.timezone.utc)
        return left > dt.timedelta(minutes=minutes) and yt.status(entry["video_id"]).get("privacyStatus") == "private"

    if not can_swap(REMAKE_MIN + 75):
        raise SystemExit(f"[remake] episode {n} is public or airs too soon to make again - left as it is")
    print(f"[remake] episode {n}: \"{script.get('title', '')}\"")
    script["n"] = n
    story.remove_haiti(bible, script)
    before = next((h for h in state["history"] if h.get("n") == n - 1), {})
    work = tempfile.mkdtemp(prefix="remake_")
    try:
        ep = episode.Episode(script, bible, cfg.get("fps", 24)).build(before.get("last_set"), before.get("last_chars", []))
        wav, mp4, jpg = (os.path.join(work, x) for x in ("ep.wav", "ep.mp4", "thumb.jpg"))
        ep.write_audio(wav)
        ep.render(mp4, wav)
        episode.thumbnail(script, bible, jpg)
        if not can_swap(REMAKE_MIN):
            raise SystemExit(f"[remake] episode {n} is about to air - the new video was not uploaded")
        tags = yt_tags(script.get("youtube", {}).get("tags", []), cfg.get("tag_fill"))
        old, old_short = entry["video_id"], entry.get("short_id")
        vid = yt.upload(mp4, {"title": entry["title"], "description": description(script, cfg), "tags": tags},
                        slot.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), category_id="24")
        entry.update(video_id=vid, replaced=entry.get("replaced", []) + [old])
        write_state(state)                      # saved first: a later error can never cause a double upload

        def playlist():
            pl, _ = yt.channel_playlist([state["playlist"]] if state.get("playlist") else [])
            state["playlist"] = pl
            yt.add_to_playlist(vid, pl)
            yt.remove_from_playlist(old, pl)

        def short():
            sm = os.path.join(work, "short.mp4")
            episode.short(mp4, episode.cliffhanger_time(ep), 52, script["title"], sm)
            spub = (slot + dt.timedelta(hours=cfg["schedule"].get("short_delay_hours", 2))).astimezone(dt.timezone.utc)
            entry["short_id"] = yt.upload(sm, {
                "title": f"{script['title']} 😳 Nurse Marie Pierre #shorts"[:100],
                "description": f"▶️ Watch the FULL episode: https://youtu.be/{vid}\n\n#shorts #NurseMariePierre #hospitaldrama",
                "tags": tags}, spub.strftime("%Y-%m-%dT%H:%M:%SZ"), category_id="24", notify=False)
            if old_short:
                entry["replaced"].append(old_short)
                yt.retire(old_short)

        report = [f"<p>🔁 <b>Ep. {n} was made again: {entry['title']}</b> - "
                  f"<a href='https://studio.youtube.com/video/{vid}/edit'>open in Studio</a></p>"]
        for label, step in (("old video set to private", lambda: yt.retire(old)), ("thumbnail", lambda: yt.set_thumbnail(vid, jpg)),
                            ("playlist", playlist), ("Short", short)):
            try:
                step()
                print(f"[remake] {label}: done")
                report.append(f"<p>✅ {label}</p>")
            except Exception as e:
                print(f"[remake] {label} FAILED: {e}")
                report.append(f"<p>⚠️ {label} did not work ({e}).</p>")
        write_state(state)
        try:
            google_io.send_email(cfg["alert_email"], f"Nurse Marie Pierre: Ep. {n} replaced", "".join(report))
        except Exception as e:
            print("[remake] email failed:", e)
        print(f"[remake] episode {n} is now {vid} (was {old}), public at {slot:%a %b %d %I:%M %p}")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run(args) -> int:
    cfg = load_cfg()
    model = cfg.get("gemini_model", "gemini-flash-latest")
    now = dt.datetime.now(dt.timezone.utc)
    if args.check:
        cid = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
        print(f"[check] client id starts {' '.join(cid[:14])} ... ends {cid[-27:].replace('.', ' . ')} (length {len(cid)})")
        sec = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
        print(f"[check] client secret: length {len(sec)}, starts with GOCSPX: {sec.startswith('GOCSPX')}")
        for env in ("DRIVE_REFRESH_TOKEN", YT_SECRET):
            tok = os.environ.get(env, "").strip()
            print(f"[check] {env}: length {len(tok)}, starts with 1//: {tok.startswith('1//')}")
        ok = True
        try:
            name = google_io.YouTube(YT_SECRET).channel()["snippet"]["title"]
            print(f"[check] YouTube login OK -> channel: {name}")
        except Exception as e:
            ok = False
            print(f"[check] YouTube login FAILED: {e}")
        try:
            d = google_io.Drive()
            d.find_folder("root-check-nothing")
            print("[check] Drive login OK")
        except Exception as e:
            ok = False
            print(f"[check] Drive login FAILED: {e}")
        print(f"[check] Gemini key: {'present' if os.environ.get('GEMINI_API_KEY') else 'MISSING'}")
        return 0 if ok else 1

    drive = google_io.Drive() if os.environ.get("DRIVE_REFRESH_TOKEN") else None
    folder = drive.ensure_folder(cfg["drive_folder"], "root") if drive else None

    local = os.path.join(ROOT, "out")
    os.makedirs(local, exist_ok=True)
    read = (lambda n, d: drive.read_json(folder, n, d)) if drive else (
        lambda n, d: json.load(open(os.path.join(local, n))) if os.path.exists(os.path.join(local, n)) else d)
    write = (lambda n, o: drive.write_json(folder, n, o)) if drive else (
        lambda n, o: json.dump(o, open(os.path.join(local, n), "w"), indent=1))
    # state (episode log) only changes on real runs; the bible and drafts are always saved,
    # so the pilot you approve in a test run is exactly the one that airs
    write_state = (lambda o: None) if args.dry_run else (lambda o: write("state.json", o))

    if args.remake:
        return remake(args, cfg, read, write_state)

    state = read("state.json", {"history": []})
    if drive and not args.dry_run:            # comment replies once a day, from the daily episode run
        try:
            from . import comments
            cs = drive.read_json(folder, "comments.json", {"handled": [], "recent_replies": []})
            if not isinstance(cs, dict):
                cs = {}
            cres = comments.run(google_io.YouTube(YT_SECRET), cfg, cs,
                                comments._context(cfg, read("bible.json", {}) or {}, state))
            drive.write_json(folder, "comments.json", cs)
            html = comments.email_html(cres)
            if html:
                google_io.send_email(cfg["alert_email"], "Nurse Marie Pierre: comments need you", html)
        except Exception as e:
            print(f"[comments] skipped this run: {e}")   # never allowed to stop the episode
    bible = read("bible.json", None)
    if not bible:
        print("[story] writing the show bible...")
        bible = story.create_bible(model, cfg["show"])
        write("bible.json", bible)
    story.remove_haiti(bible)
    n = len(bible.get("episodes", [])) + 1
    season = bible.get("season") or {}
    if not any(e.get("n") == n for e in season.get("episodes", [])):
        print("[story] planning the next block of episodes...")
        bible["season"] = story.plan_season(bible, model, 10)
        write("bible.json", bible)

    taken = {h["slot_day"] for h in state["history"]}
    if args.publish_now:
        slot = now + dt.timedelta(minutes=20)
    else:
        slot = next_slot(cfg, taken, now)
    tz = ZoneInfo(cfg["schedule"]["timezone"])
    weekday = DAYS[slot.astimezone(tz).weekday()]
    print(f"[engine] episode {n} for {slot.astimezone(tz):%a %b %d %I:%M %p}")

    # WORK 2 DAYS AHEAD: episodes are uploaded scheduled up to 2 days before their 5 AM slot, so one bad day never
    # means a missed episode - the next one is already waiting on YouTube.
    if not args.publish_now and not args.dry_run and slot - now > dt.timedelta(hours=44):
        print(f"[engine] next slot is {slot.astimezone(tz):%a %b %d} - too early to make it, nothing to do")
        return 0
    script = None if args.rewrite else read(f"draft_ep_{n}.json", None)
    if not isinstance(script, dict) or not script.get("scenes"):
        script = None                          # missing or damaged draft: write it again
    if script:
        script.setdefault("title", f"Episode {n}")
        script["n"] = n
        print(f"[story] using the saved draft of episode {n}: \"{script['title']}\"")
        story.remove_haiti(bible, script)
    else:
        # OWNER RULE: don't lean on the same pictures episode after episode
        bible["_recent_moments"] = sorted({m for h in state["history"][-2:] for m in (h.get("moments") or [])})
        script = story.write_episode(bible, n, cfg["schedule"]["minutes"], model, weekday)
        bible.pop("_recent_moments", None)
        write(f"draft_ep_{n}.json", script)
        write("bible.json", bible)             # new characters/sets the episode introduced
    if not script.get("plain_checked"):          # OWNER RULE: easy to understand for everyone (engine/plain.py)
        story.make_plain(script, model)
        script["plain_checked"] = True
        write(f"draft_ep_{n}.json", script)
    work = tempfile.mkdtemp(prefix="ep_")
    try:
        prev_set, prev_chars = None, []
        if state["history"]:
            prev_set = state["history"][-1].get("last_set")
            prev_chars = state["history"][-1].get("last_chars", [])
        ep = episode.Episode(script, bible, cfg.get("fps", 24)).build(prev_set, prev_chars)
        wav, mp4, jpg = (os.path.join(work, x) for x in ("ep.wav", "ep.mp4", "thumb.jpg"))
        ep.write_audio(wav)
        ep.render(mp4, wav, seconds=args.seconds)
        episode.thumbnail(script, bible, jpg)
        if args.dry_run:
            for src, name in ((mp4, f"episode_{n}.mp4"), (jpg, f"thumbnail_{n}.jpg")):
                shutil.copy(src, os.path.join(local, name))
            json.dump(script, open(os.path.join(local, f"script_{n}.json"), "w"), indent=1, ensure_ascii=False)
            json.dump(bible, open(os.path.join(local, "bible.json"), "w"), indent=1, ensure_ascii=False)
            print(f"[engine] dry run done: out/episode_{n}.mp4 ({ep.total / 60:.1f} min)")
            return 0

        yt = google_io.YouTube(YT_SECRET)
        title = (script.get("youtube", {}).get("title") or f"{script['title']} | Nurse Marie Pierre Ep. {n}")[:100]
        meta = {"title": title, "description": description(script, cfg), "tags": yt_tags(script.get("youtube", {}).get("tags", []), cfg.get("tag_fill"))}
        ready = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=20)
        if args.publish_now or slot < ready:        # rendering took long: never schedule in the past
            slot = ready
        pub = slot.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        vid = yt.upload(mp4, meta, pub, category_id="24")          # 24 = Entertainment
        entry = {"n": n, "slot_day": slot.astimezone(tz).date().isoformat(), "video_id": vid, "title": title,
                 "publish_at": slot.isoformat(), "made": now.isoformat(), "last_set": script["scenes"][-1]["set"],
                 "last_chars": script["scenes"][-1].get("characters", [])[:3],
                 "logline": script.get("logline", ""), "cliffhanger": script.get("cliffhanger", ""),
                 "moments": sorted({ln.get("moment") for sc in script.get("scenes", []) for ln in sc.get("lines", [])
                                    if isinstance(ln, dict) and ln.get("moment") and not str(ln.get("moment")).startswith("pic:")})}
        state["history"].append(entry)
        write_state(state)                      # saved first: a later error can never cause a double upload
        try:
            story.update_bible(bible, script, model)
        except Exception as e:
            print("[story] continuity update failed:", e)
            if not any(x.get("n") == n for x in bible.get("episodes", [])):
                bible.setdefault("episodes", []).append({"n": n, "title": script.get("title", ""),
                                                         "logline": script.get("logline", ""), "summary": script.get("logline", "")})
        write("bible.json", bible)
        report = [f"<p>✅ <b>Ep. {n}: {title}</b> scheduled for {slot.astimezone(tz):%A %b %d, %I:%M %p} — "
                  f"<a href='https://studio.youtube.com/video/{vid}/edit'>review in Studio</a></p>",
                  f"<p>Lesson: {script.get('lesson', '')}<br>Cliffhanger: {script.get('cliffhanger', '')}</p>"]
        try:
            yt.set_thumbnail(vid, jpg)
        except Exception as e:
            report.append(f"<p>⚠️ Thumbnail not set ({e}). Phone-verify the channel in YouTube Studio to allow custom thumbnails.</p>")
        try:
            pl, _ = yt.channel_playlist([state["playlist"]] if state.get("playlist") else [])
            state["playlist"] = pl
            yt.add_to_playlist(vid, pl)
            write_state(state)
        except Exception as e:
            report.append(f"<p>⚠️ Playlist step skipped ({e}).</p>")
        try:
            sm = os.path.join(work, "short.mp4")
            episode.short(mp4, episode.cliffhanger_time(ep), 52, script["title"], sm)
            spub = (slot + dt.timedelta(hours=cfg["schedule"].get("short_delay_hours", 2))).astimezone(dt.timezone.utc)
            smeta = {"title": f"{script['title']} 😳 Nurse Marie Pierre #shorts"[:100],
                     "description": f"▶️ Watch the FULL episode: https://youtu.be/{vid}\n\n#shorts #NurseMariePierre #hospitaldrama",
                     "tags": meta["tags"]}
            sid = yt.upload(sm, smeta, spub.strftime("%Y-%m-%dT%H:%M:%SZ"), category_id="24", notify=False)
            state["history"][-1]["short_id"] = sid
            write_state(state)
            report.append(f"<p>📱 Short scheduled for {spub.astimezone(tz):%a %I:%M %p}.</p>")
        except Exception as e:
            report.append(f"<p>⚠️ Short not posted ({e}).</p>")
        try:
            google_io.send_email(cfg["alert_email"], f"Nurse Marie Pierre: Ep. {n} scheduled", "".join(report))
        except Exception as e:
            print("[engine] email failed:", e)
        print(f"[engine] uploaded {vid}, public at {slot.astimezone(tz):%a %b %d %I:%M %p}")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--publish-now", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--seconds", type=float)
    p.add_argument("--rewrite", action="store_true", help="ignore the saved draft and write the episode again")
    p.add_argument("--remake", type=int, help="make this scheduled episode again and swap it in (same slot)")
    args = p.parse_args()
    # Safety: if the run crashes before the video is uploaded, try again (up to 3 times; the last
    # time with a freshly written script). Never retried once the video is on YouTube - no double posts.
    uploaded = {"main": False}
    real_upload = google_io.YouTube.upload

    def guarded_upload(self, *a, **k):
        vid = real_upload(self, *a, **k)
        uploaded["main"] = True
        return vid
    google_io.YouTube.upload = guarded_upload
    err = ""
    for attempt in range(1, 4):
        try:
            raise SystemExit(run(args))
        except SystemExit:
            raise
        except Exception:
            err = traceback.format_exc()
            print(err)
            if uploaded["main"] or args.dry_run or attempt == 3:
                break
            print(f"[safety] attempt {attempt} crashed before upload - trying again"
                  + (" with a fresh script" if attempt == 2 else ""))
            if attempt == 2:
                args.rewrite = True
            time.sleep(60)
    if err:
        try:
            cfg = load_cfg()
            if os.environ.get("DRIVE_REFRESH_TOKEN") and not args.dry_run:
                google_io.send_email(cfg["alert_email"], "Nurse Marie Pierre: today's run FAILED",
                                     f"<p>No episode was scheduled.</p><pre>{err[-3000:]}</pre>")
        except Exception:
            pass
        raise SystemExit(1)


if __name__ == "__main__":
    main()
