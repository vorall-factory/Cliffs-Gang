"""The whole bot, with pretend Drive, YouTube, GitHub and Gemini: it plans, never posts twice and survives failures."""
import datetime as dt
import json

import pytest

from engine import bot, writer
from engine.show import CONFIG, out

FILES, STARTED, POSTED, MAIL = {}, [], [], []


class Drive:
    def delete(self, i): FILES.pop(i)
    def ensure_folder(self, name, parent): return name
    def list_files(self, f): return [{"name": n, "id": n} for n in ([f"Story 1 - Short {i}.mp4" for i in (1, 2, 3)] if "to watch" in f else FILES)]
    def download(self, i, p): open(p, "w").close()
    def read_json(self, f, n, d): return json.loads(FILES[n]) if n in FILES else d
    def write_json(self, f, n, o): FILES[n] = json.dumps(o)


class YouTube:
    def __init__(self, env): pass
    def video_at(self, when, minutes=5): return next((v for v in POSTED if v["at"] == when), None)
    def upload(self, file, meta, when, **k):
        POSTED.append({"id": f"v{len(POSTED)}", "title": meta["title"], "at": dt.datetime.fromisoformat(when.replace("Z", "+00:00"))})
        return POSTED[-1]["id"]
    def rename(self, vid, title): next(v for v in POSTED if v["id"] == vid)["title"] = title
    def move(self, vid, when): next(v for v in POSTED if v["id"] == vid)["at"] = dt.datetime.fromisoformat(when.replace("Z", "+00:00"))


def story(n, seconds):
    words = round((seconds - 4) * writer.WORDS_A_SECOND)
    beats = [{"who": ("narrator", "cliff", "tank")[i % 3], "say": f"word{n} " + "pickle " * 6, "shots": [{"place": "street", "people": ["tank:shock:run"]}]} for i in range(words // 7)]
    return {"title": "Pickle Runs My TOWN 🥒😱", "idea": f"idea {n}", "star": "pickle", "beats": beats}


@pytest.fixture(autouse=True)
def pretend(monkeypatch):
    for x in (FILES, STARTED, POSTED, MAIL):
        x.clear()
    monkeypatch.setitem(CONFIG, "posting", CONFIG["posting"] | {"active": True, "from": dt.date(2026, 12, 25)})
    monkeypatch.setattr(bot, "now", lambda: dt.datetime(2026, 12, 24, 20, 0, tzinfo=bot.NY))
    monkeypatch.setattr(bot.google_io, "Drive", Drive)
    monkeypatch.setattr(bot.google_io, "YouTube", YouTube)
    monkeypatch.setattr(bot.google_io, "send_email", lambda *a: MAIL.append(a))
    monkeypatch.setattr(bot, "working", lambda: [])
    monkeypatch.setattr(bot, "github", lambda m, w, b=None: STARTED.append((b["inputs"]["day"], int(b["inputs"]["place"]))) or {})
    calls = []
    monkeypatch.setattr(writer, "write", lambda lengths, done, what, tries=3: calls.append((lengths, what)) or [story(len(calls) * 10 + i, s) for i, s in enumerate(lengths)])
    return calls


def test_a_day_is_written_and_started(pretend):
    bot.plan()
    assert STARTED == [("261225", p) for p in range(1, 4)], "3 at a time"
    assert [(len(n), w["n"]) for n, w in pretend] == [(3, 1), (3, 2), (3, 3), (1, bot.stories.COUNT)], "three stories of the list, then one of the 500 ideas"
    assert json.loads(FILES["next.json"]) == 3
    FILES.update({f"done_261225_{p:02d}.json": "{}" for p in range(1, 8)})
    STARTED.clear()
    bot.plan()
    assert STARTED == [("261225", p) for p in (8, 9, 10)] and len(pretend) == 4, "nothing is written twice"


def test_after_the_24_come_the_ideas(pretend):
    FILES["next.json"] = "48"
    bot.plan()
    assert [w["n"] for _, w in pretend] == [49, 50, 51, bot.stories.COUNT] and pretend[0][1]["title"] == bot.stories.IDEAS[24]["title"]


def test_nothing_happens_while_posting_is_off(monkeypatch):
    monkeypatch.setitem(CONFIG, "posting", CONFIG["posting"] | {"active": False})
    bot.plan()
    assert not STARTED and not FILES


def test_gemini_is_out_of_room(monkeypatch):
    def no(*a, **k): raise RuntimeError("Gemini did not answer")
    monkeypatch.setattr(writer, "write", no)
    assert bot.plan() == 0 and not STARTED, "it stops quietly and the next run tries again"


def test_posts_once_and_on_time(monkeypatch):
    bot.plan()
    POSTED.clear()
    bot.fetch("261225", 5)
    json.dump([{"end": 160.0}], open(out("261225_short_5_lines.json"), "w"))
    monkeypatch.setattr(bot.review, "problems", lambda *a: [])
    bot.finish("261225", 5)
    bot.finish("261225", 5)
    assert len(POSTED) == 1 and POSTED[0]["at"].astimezone(bot.NY) == dt.datetime(2026, 12, 25, 16, 0, tzinfo=bot.NY)
    assert "done_261225_05.json" in FILES
    monkeypatch.setattr(bot.review, "problems", lambda *a: ["black picture at 3.0 s"])
    with pytest.raises(SystemExit):
        bot.finish("261225", 5)


def test_owner_hears_when_it_is_late(monkeypatch):
    monkeypatch.setattr(bot, "now", lambda: dt.datetime(2026, 12, 25, 14, 0, tzinfo=bot.NY))
    bot.watch()
    bot.watch()
    assert len(MAIL) == 1


def test_two_shorts_at_the_same_minute():
    """A late Short must not think that the one next to it is itself."""
    memory = bot.Memory()
    at = dt.datetime(2026, 12, 25, 15, 0, tzinfo=bot.NY)
    bot.upload(memory, "261225", 4, at, {"title": "Library ATE Our Teacher 📖😱", "idea": "x"}, "a.mp4", 95)
    bot.upload(memory, "261225", 5, at, {"title": "Library WANTS More 📖😱", "idea": "x"}, "b.mp4", 95)
    assert len(POSTED) == 2


def test_a_broken_story_never_blocks_the_others():
    for _ in range(12):
        bot.plan()
    assert STARTED.count(("261225", 4)) == 3 and ("261225", 9) in STARTED


def test_an_apostrophe_in_a_drive_name():
    from engine import google_io
    assert google_io._q("Cliff's Gang - to watch") == "Cliff\\'s Gang - to watch"


def test_a_short_that_is_being_made_is_not_started_again(monkeypatch):
    monkeypatch.setattr(bot, "working", lambda: ["Short 261225 1", "Short 261225 3"])
    bot.plan()
    assert STARTED == [("261225", 2)], "3 at a time"


def test_youtube_takes_no_more_today(monkeypatch):
    """The finished Short is kept, never drawn again, and goes up by itself when there is room."""
    from engine import google_io
    room, uploaded, gone = [False], [], []
    monkeypatch.setattr(Drive, "upload_file", lambda s, f, p, n, m: FILES.update({n: "video"}), raising=False)
    monkeypatch.setattr(Drive, "delete", lambda s, i: gone.append(FILES.pop(i)), raising=False)
    post = YouTube.upload

    def upload(self, *a, **k):
        uploaded.append(1)
        if not room[0]:
            raise google_io.NoRoom("full")
        return post(self, *a, **k)
    bot.plan()
    POSTED.clear()
    monkeypatch.setattr(YouTube, "upload", upload)
    monkeypatch.setattr(bot.review, "problems", lambda *a: [])
    bot.fetch("261225", 5)
    json.dump([{"end": 160.0}], open(out("261225_short_5_lines.json"), "w"))
    bot.finish("261225", 5)
    assert "waiting_261225_05.mp4" in FILES and "done_261225_05.json" not in FILES
    STARTED.clear()
    bot.plan()
    assert len(uploaded) == 1 and ("261225", 5) not in STARTED, "YouTube is not asked again right away, the video is not drawn again"
    room[0] = True
    monkeypatch.setattr(bot, "now", lambda: dt.datetime(2026, 12, 24, 21, 0, tzinfo=bot.NY))
    bot.plan()
    done = json.loads(FILES["done_261225_05.json"])
    assert done["seconds"] == 163 and len(POSTED) == 1 and gone == ["video"]
    bot.plan()
    assert len(POSTED) == 1


def test_titles_are_his_topics():
    """A Short that waits on YouTube with an invented title gets the title of its topic."""
    memory = bot.Memory()
    n = next(i for i in range(9) if bot.stories.number(i).get("titles") and not bot.stories.number(i).get("made")) if any(bot.stories.number(i).get("titles") and not bot.stories.number(i).get("made") for i in range(9)) else None
    if n is None:
        return
    at = dt.datetime(2026, 12, 25, 11, 30, tzinfo=bot.NY)
    bot.upload(memory, "261225", 2, at, {"title": "SOFA Stole My Lunch 🛋️😱", "idea": "x"}, "a.mp4", 95)
    bot.name_it(memory, "261225", 2, at, [{"day": "261225", "place": 2, "story": n}])
    assert POSTED[0]["title"] == bot.stories.number(n)["titles"][1]


def test_old_stories_are_written_again(pretend):
    """Written the old way and not made yet: written again, the same story, and the next one is not skipped."""
    FILES["next.json"] = "5"
    FILES["told.json"] = json.dumps([{"title": "x", "idea": "y", "day": "261225", "place": p, "story": 4} for p in (1, 2, 3)])
    FILES.update({f"story_261225_{p:02d}.json": json.dumps({"title": "x", "beats": []}) for p in (1, 2, 3)})
    bot.plan()
    assert pretend[0][1]["title"] == bot.stories.number(4)["title"] and pretend[1][1]["title"] == bot.stories.number(5)["title"]
    assert json.loads(FILES["next.json"]) == 7
    before = len(pretend)
    bot.plan()
    assert len(pretend) == before


def test_the_thumbnail_is_scary_and_not_the_hero():
    from engine import director, thumb
    hero, other = director.PEOPLE[0], next(p for p in director.PEOPLE[1:] if p not in thumb.MONSTERS)
    place = next(iter(director.PLACES))
    calm = director.shot({"place": place, "people": [{"name": hero, "face": "scream"}]}, hero, 0, place)
    scary = director.shot({"place": place, "people": [{"name": hero, "face": "calm"}, {"name": other, "face": "scream"}], "things": [{"thing": "monster", "size": "giant"}]}, hero, 1, place)
    best = thumb.scariest([calm, scary], {"title": "x", "beats": []})
    assert hero not in best["who"] and other in best["who"] and best["props"][0]["face"] == "evil"


def test_the_thumbnail_waits_for_youtube(monkeypatch):
    ready = [False]
    monkeypatch.setattr(YouTube, "thumbnail", lambda s, v, f: ready[0], raising=False)
    memory = bot.Memory()
    memory.write("done_261225_04.json", {"title": "x", "video": "v1"})
    memory.write("thumb_261225_04.jpg", {})
    bot.thumbnail(memory, "261225", 4)
    assert "thumb" not in json.loads(FILES["done_261225_04.json"])
    ready[0] = True
    bot.thumbnail(memory, "261225", 4)
    assert json.loads(FILES["done_261225_04.json"])["thumb"] == "set"


def test_the_thumbnail_style_fits_the_story():
    from engine import director, thumb, writer
    assert [s["thumb"] for s in writer._mix([{"thumb": "scary"}] * 3)] == ["scary", "scary", "silly"]
    who = next(p for p in director.PEOPLE[1:] if p not in thumb.MONSTERS)
    story = {"title": "x", "star": "duck", "thumb": "silly", "thumb_who": who, "thumb_face": "dizzy", "thing_face": "star", "beats": []}
    s = thumb.best([director.shot({}, who, 0, next(iter(director.PLACES)))], story)
    assert list(s["who"]) == [who] and s["who"][who]["face"] == "dizzy" and s["props"][0]["face"] == "star" and "scary" not in s
    assert thumb.best([director.shot({}, who, 0, next(iter(director.PLACES)))], story | {"thumb": "scary"})["scary"]


def test_the_first_day_can_begin_in_the_afternoon(pretend, monkeypatch):
    """Posting begins at 3 PM: the first story starts there, from its first chapter."""
    monkeypatch.setitem(CONFIG, "posting", CONFIG["posting"] | {"from": dt.datetime(2026, 12, 24, 15, 0)})
    monkeypatch.setattr(bot, "now", lambda: dt.datetime(2026, 12, 24, 9, 0, tzinfo=bot.NY))
    bot.plan()
    assert STARTED[0] == ("261224", 4) and pretend[0][1]["n"] == 1
    assert not any(n.startswith(("story_261224_01", "story_261224_02", "story_261224_03")) for n in FILES)


def test_nobody_says_the_same_line_twice():
    beats = [{"who": "narrator", "say": "A slime!"}, {"who": "narrator", "say": "It ate the bus."}, {"who": "narrator", "say": "A slime."}, {"action": "It burps."}]
    assert len(writer._once(beats)) == 3


def test_drive_stays_small_and_nothing_is_forgotten():
    FILES["thumb_261201_01.jpg"] = FILES["thumb_261225_01.jpg"] = FILES["waiting_261224_09.mp4"] = '"file"'
    FILES["story_261224_09.json"] = json.dumps({"title": "Late One 😱", "idea": "x", "made": "waiting_261224_09.mp4", "waiting": True, "lasts": 95, "fixed": True})
    bot.tidy(bot.Memory())
    assert "thumb_261201_01.jpg" not in FILES and "thumb_261225_01.jpg" in FILES
    assert [p["title"] for p in POSTED] == ["Late One 😱"] and "waiting_261224_09.mp4" not in FILES and "done_261224_09.json" in FILES
    bot.tidy(bot.Memory())
    assert len(POSTED) == 1
