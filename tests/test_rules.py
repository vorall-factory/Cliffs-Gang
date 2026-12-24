"""The owner's rules, checked after every change. Fast: nothing is drawn or spoken."""
import datetime
import json
import pathlib
import re

from engine import director, film, stories, titles, voices, writer
from engine.show import CONFIG, SIZE, path, short_lengths


def test_voices():
    voices.check_rules()
    assert CONFIG["voices"]["narrator"] == ["am_echo", 1.28, 1.33], "the narrator Jimmy chose"
    assert {"af_nicole", "am_michael", "bm_george"} <= set(CONFIG["banned_voices"])
    assert set(CONFIG["voices"]) == {"narrator", *director.PEOPLE}
    assert len({v[0] for v in CONFIG["voices"].values()}) == len(CONFIG["voices"]), "two people share a voice"


def test_how_much_we_post():
    long, short = CONFIG["long"], CONFIG["short"]
    assert (len(long["days"]), long["minutes"]) == (3, [8, 10])
    assert (short["a_day"], short["seconds"]) == (10, {95: 5, 170: 5})
    today, tomorrow = (short_lengths(datetime.date(2026, 12, d)) for d in (24, 25))
    assert today.count(95) == today.count(170) == 5 and all(a != b for a, b in zip(today, tomorrow)), "both lengths get every hour"
    assert CONFIG["stories_a_day"] * 3 + 1 == short["a_day"]
    times = CONFIG["post_times"]["short"]
    assert len(times) == short["a_day"] and times == sorted(set(times))
    assert CONFIG["post_to"] == ["youtube"]
    assert SIZE["short"] == (1080, 1920) and SIZE["long"] == (1920, 1080)


def test_nothing_says_the_other_brand():
    for file in [*pathlib.Path(path("studio")).glob("*.js"), *pathlib.Path(path("episodes")).rglob("*.json")]:
        assert not re.search(r"ro?blox|\bblox\b", file.read_text(encoding="utf-8"), re.I), file


def test_pieces_cover_every_picture_once():
    for frames in (1, 7, 1188, 20160):
        shares = [film.share(frames, i, 8) for i in range(1, 9)]
        assert shares[0][0] == 0 and shares[-1][1] == frames and all(a[1] == b[0] for a, b in zip(shares, shares[1:]))


def test_titles_are_short_and_punchy():
    for t in ("Tank Can't Stop GROWING 📏", "a story about a cloud", "EVERYTHING IS LOUD NOW 😱", "Our SLIME Part 2 🐉"):
        assert titles.problems(t), t


def test_a_story_from_the_bot_becomes_pictures():
    """Even a messy answer from Gemini must turn into pictures the studio can film."""
    story = {"title": "Pickle Runs the TOWN 🥒😱", "idea": "x", "star": "pickle", "beats": [
        {"who": "narrator", "say": "This pickle is the principal now.", "shots": [{"place": "moon", "people": [{"name": "Tank the Baker", "face": "??", "do": "sit"}, {"name": "nobody"}]}]},
        {"action": "The pickle bounces."},
        {"who": "Granny Pearl", "say": "I see it, honey.", "shots": [{"place": "bakery", "people": ["pearl:shock:cheer", "pip", "tank", "cliff", "mayor"], "size": "face", "focus": "pearl",
          "things": [{"thing": "duck", "count": "900", "size": "giant", "where": "beside"}, "junk"], "sound": ["nothing", "boing"], "text": "WHY <b>"}]}]}
    text, shots = director.build(story)
    assert text.startswith("TITLE:") and "PEARL: I see it, honey." in text and shots[0]["on"] == 0
    lines = [{"who": "narrator", "start": .3, "end": 2.5, "words": [["This", .3]]}, {"who": "pearl", "start": 4.0, "end": 5.5, "words": [["I", 4.0]]}]
    timed = director.time_shots(shots, lines, 8.0)
    starts = [s["at"] for s in timed]
    assert starts[0] == 0 and all(b - a >= .5 for a, b in zip(starts, starts[1:])) and starts[-1] < 8
    for s in timed:
        assert s["place"] in ("street", "newtown", "castle", "bakery", "townhall", "stage")
        assert all(q["face"] in director.FACES and q["do"] in director.MOVES for q in s.get("who", {}).values())
        assert all(o["thing"] in director.THINGS and o.get("count", 1) <= 45 for o in s.get("props", []))
    assert timed[0]["props"][0]["thing"] == "pickle", "the first picture shows what the story is about"


def test_the_bot_tells_the_agreed_stories():
    """OWNER RULE: the 24 stories in order, then the 500 ideas, and only then its own."""
    assert [s["n"] for s in stories.AGREED] == list(range(1, 25)) and len(stories.IDEAS) == 500
    for s in stories.AGREED:
        assert not titles.problems(s["title"]), s["title"]
        assert len(s["chapters"]) == 3 and s["star"] in director.THINGS, s["n"]
        assert all(w in director.PEOPLE for w in s["who"]) and all(p in director.PLACES for p in s["places"]), s["n"]
        assert not writer.BANNED.search(" ".join(s["chapters"])), s["n"]
    for s in stories.IDEAS:
        assert not titles.problems(s["title"]), s
        assert not writer.BANNED.search(s["title"] + " " + s["idea"]), s
    assert len({s["title"] for s in stories.IDEAS}) == 500
    assert [stories.number(k)["title"] for k in (0, 1, 2, 47, 48)] == [stories.AGREED[0]["title"], stories.IDEAS[0]["title"], stories.AGREED[1]["title"], stories.IDEAS[23]["title"], stories.IDEAS[24]["title"]]
    assert len({stories.number(k)["title"] for k in range(524)}) == 524
    assert not any("oddly" in s["idea"].lower() for s in stories.IDEAS[:12]), "not before he moves there"
    assert stories.number(524)["own"] and len(stories.number(524)["like"]) == 14
    assert "THE STORY IS DECIDED" in writer._plan(stories.number(2), True)


def test_every_video_starts_in_this_town():
    """OWNER RULE (Dec 23, 2026)."""
    for say, now in (("A slime ate the bank.", "In this town, a slime ate the bank."), ("In this town, nobody blinks.", "In this town, nobody blinks."), ("Officer Doyle is stuck.", "In this town, Officer Doyle is stuck.")):
        assert writer.in_this_town({"beats": [{"action": "A door."}, {"who": "narrator", "say": say}]})["beats"][0]["say"] == now
    assert writer.in_this_town({"beats": [{"who": "tank", "say": "Help!"}]})["beats"][0]["say"].startswith("In this town")


def test_every_picture_only_films_what_is_in_it():
    """A few hundred random wishes: the camera must never look for something that is not there."""
    import random
    r = random.Random(7)
    for i in range(600):
        raw = {"place": r.choice(list(director.PLACES)), "people": [{"name": n, "effect": r.choice(list(director.EFFECTS))} for n in r.sample(director.PEOPLE + director.EXTRA, r.randint(0, 5))],
               "things": [{"thing": r.choice(director.THINGS), "count": r.choice([1, 3, 40]), "size": r.choice(["tiny", "giant"]), "where": r.choice(director.WHERE)} for _ in range(r.randint(0, 2))],
               "size": r.choice(director.SIZES), "focus": r.choice(director.PEOPLE)}
        s = director.shot(raw, "cliff", i, "street")
        there = {*s.get("who", {}), *(k for k in ("gerald", "honk", "kevin", "tall") if k in s), *(f"prop{k}" for k in range(len(s.get("props", []))))}
        assert s["cam"]["on"] and set(s["cam"]["on"]) <= there, (raw, s["cam"])


def test_the_star_is_found_as_a_whole_word():
    beat = lambda say: director._show_star({"star": "key"}, {"say": say}, [{"place": "street"}], False)
    assert len(beat("He lost the key again")) == 2 and len(beat("The monkey keeps running")) == 1


def test_pictures_never_stop_a_story(monkeypatch):
    """Gemini sometimes leaves out the brackets, counts in words, or answers nothing at all."""
    story = {"title": "x", "star": "book", "beats": [{"who": "narrator", "say": f"Officer Doyle lost the book and Tank is running again, number {i}!"} for i in range(20)]}
    full = lambda n: {"n": n, "shots": [{"place": "street", "people": ["tank:shock:run"]}]}
    for answer in ([full(i) for i in range(20)], {"beats": [full(str(i)) for i in range(20)]}, {"beats": []}, [], {"nothing": 1}):
        monkeypatch.setattr(writer.gemini, "ask", lambda *a, **k: answer)
        text, shots = director.build(writer.picture(json.loads(json.dumps(story))))
        assert len(shots) >= 20 and all(s.get("who") or s.get("props") or s.get("honk") for s in shots)


def test_nobody_walks_into_the_wrong_story():
    who = writer.cast(stories.number(0))
    assert who == ["narrator", "cliff", "mayor", "pearl", "rosa", "pip"]
    assert "howard" not in writer.world(who) and "greg:" not in writer.world(who)
    beats = [{"who": "pearl", "say": "Officer Doyle, sit down."}, {"who": "greg", "say": "Hello."}, {"who": "pip", "say": "The werewolf is late."}, {"who": "rosa", "say": "The mayor is a book now!"}]
    assert writer.only(beats, who) == beats[3:]
    assert "nettle" in writer.cast({"title": "x", "idea": "In Oddly it rains soup"}) and "doug" in writer.cast({"title": "x", "idea": "A zombie opens a gym"})


def test_the_room_changes_during_a_story():
    beats = [{"who": ("narrator", "tank", "pearl")[i % 3], "say": f"Line {i} about the book.", "shots": [{"place": "street", "people": ["pearl"]}]} for i in range(30)]
    _, shots = director.build({"title": "x", "star": "book", "places": ["street", "bakery"], "beats": beats})
    assert {"street", "bakery"} <= {s["place"] for s in shots}


def test_titles_do_not_sound_the_same():
    assert writer._same("LIBRARY Ate My LUNCH 🥪", "The ELEVATOR Ate My LUNCH 🌀") and writer._same("NEVER Press THIRTEEN 🛗", "NEVER Press Floor THIRTEEN 😱")
    assert not writer._same("DICTIONARY Stole My LUNCH 🥪", "Library ATE Our Teacher 📖")


def test_running_jokes_come_once():
    say = lambda who, text: {"who": who, "say": text}
    beats = [say("narrator", "In this town, soup rains."), say("pip", "He is a vampire!"), say("pearl", "That is my nephew."), say("pip", "Look at his cape!"), say("pearl", "My nephew again."), say("tank", "Help!"), say("cliff", "Goodbye.")]
    assert [b["say"] for b in writer.tired(beats)] == [beats[i]["say"] for i in (0, 1, 2, 5, 6)]
    assert writer.star({"star": "turkey"}) == "chicken" and writer.star({"star": "slime"}) == "slime" and writer.star({"star": "x", "title": "A Whale", "idea": "a duck"}) == "duck"
