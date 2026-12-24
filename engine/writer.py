"""Writes a new silly story with Gemini: first the idea and the words, then the pictures, then a strict check.

OWNER RULES: silly first, viewers are teens, no crushes for the kids, no other companies' characters, nothing dangerous to copy.
"""
from __future__ import annotations

import json
import os
import random
import re

from . import director, gemini, titles
from .show import CONFIG, path

BEST = "gemini-flash-latest"
WORDS_A_SECOND = 3.4                     # measured on the bot's own stories, pauses included

TOWNS = {"quietville": "Quietville, a small clean town that is attacked by something every night. Its sign says 0 monsters.",
         "oddly": "Oddly, the town one bus ride away, where nothing is the right way up and nobody minds."}
SHOW = """THE SHOW: "Cliff's Gang", fast silly 3D cartoon stories for TEENS on YouTube Shorts. Blocky toy people. Our own characters only.
WHAT IS ALWAYS TRUE:
- Cliff is a vampire, and nobody in town knows. He has a cape, fangs and pointed ears, and people only say things like "nice coat". It must never come out: the only one who suspects him is Pip, and nobody listens to Pip.
- The town is completely crazy, and that is normal here. Many stories have NO monster at all: food, animals, machines, weather, laws, objects and people go wrong in the silliest way, and everybody has an opinion.
- Cliff is always in the middle of it: he causes it by accident, gets stuck in it, or fixes it in secret. Never the same plot twice.
- Cliff is a GOOD vampire. When a monster comes, he sneaks away, stops it in a silly way (tricks, good manners, paperwork, turning into a very small bat, never real violence), and runs back.
- When he saves the day somebody else gets the thanks: the mayor, a pigeon, a broom. Cliff has to clap for them.
- He drinks tomato juice, faints when he sees ketchup, is 300 years old and scared of garlic bread, mornings and small talk.
- Aura: when Cliff does something embarrassing he loses aura points, when he does something cool nobody sees it."""
CHARACTERS = {
    "narrator": "fast, dry, very funny. Says ridiculous things as if they were normal news. Carries the story (about half of the lines)",
    "cliff": "the hero, a grown man, 300 years old, deep dramatic voice, terrible liar, very polite. Always has a bad excuse for where he was",
    "tank": "Tank the baker, Cliff's best friend, enormous and scared of everything, brings bread to every disaster",
    "mayor": "Mayor Biggs, big hat, takes the credit for everything and has never been near any of it",
    "pearl": "Granny Pearl, sees every monster perfectly and thinks they are all her nephew",
    "doyle": "Officer Doyle, always arrests the wrong one, very sure about it",
    "mei": "Mei, an inventor. Her machines always work, never the way she wanted",
    "rosa": "Rosa, the news reporter. The whole disaster is always happening right behind her",
    "pip": "Pip, 10, the only one who knows Cliff is a vampire. His photos never come out and nobody believes him",
    "nettle": "Mayor Nettle, runs Oddly, so calm that nothing at all surprises her",
    "gus": "Gus, drives bus 13 between the two towns, has seen everything twice, never asks",
    "howard": "Howard, a werewolf with an office job. Attacks towns politely, on schedule",
    "linda": "Linda, a mummy, very busy, keeps unrolling, complains about service",
    "greg": "Greg, an enormous yeti who is always too warm and only wants a friend with air conditioning",
    "doug": "Doug, a very slow, very polite zombie who only eats vegetables"}
NAMES = {"tank": "tank|baker", "mayor": "biggs", "pearl": "pearl|granny", "doyle": "doyle|officer", "mei": "mei", "rosa": "rosa|reporter", "pip": "pip", "nettle": "nettle", "gus": "gus|bus driver",
         "howard": "howard|werewolf", "linda": "linda|mummy", "greg": "greg|yeti", "doug": "doug|zombie"}


def world(who: list[str]) -> str:
    """Only the people of this story: whoever is not on the list cannot walk into it."""
    return SHOW + "\nWHO IS IN THIS STORY (use these names in \"who\"), and NOBODY else, not even mentioned:\n" + "\n".join(f"- {n}: {CHARACTERS[n]}." for n in who if n in CHARACTERS)


def only(beats: list[dict], who: list[str], idea: str = "") -> list[dict]:
    """Takes out lines by, or about, somebody who is not in this story."""
    away = [p for n, p in NAMES.items() if n not in who and not re.search(p, idea, re.I)]
    gone = re.compile(r"\b(" + "|".join(away) + r")\b", re.I) if away else None
    return [b for b in beats if (not b.get("who") or b["who"] in who) and not (gone and gone.search(b.get("say") or b.get("action") or ""))]


FUNNY = """WHAT MAKES IT FUNNY (this matters more than anything):
- One crazy thing is true, and everybody treats it with the WRONG amount of seriousness. The stupider it is, the calmer they are.
- Very short lines, 3 to 14 words. A setup, then a turn nobody saw coming. Let one character answer the wrong question.
- Exact, weird details: "$14.99", "six minutes", "chicken, my lady". Never "something crazy happened".
- Things come back: a small joke from the start returns bigger at the end.
- It gets worse in steps, each one sillier, never the same joke twice.
- No explaining the joke, no "haha", no slang that will be old next month, no lesson, no moral, no "remember, kids".
- Everybody misses the obvious: he is wearing a cape. The viewer knows, the town does not.
- The running jokes (Pip saying vampire, Granny's nephew, Cliff clapping, the small bat, "I was only...") may each come ONCE in a story at most, and not in every story. This story needs its OWN jokes, made from its own crazy idea.
- Cause and effect: each crazy thing happens BECAUSE of the one before. Never a list of random things that fall from the sky.
THIS IS THE LEVEL WE WANT (do not reuse its jokes):
narrator: In this town, a slime the size of a house just ate the bank. Politely.
rosa: I am standing where the bank was. It is quieter now.
mayor: Nobody panic! I have a plan. It is somebody else.
cliff: I have to go. I left my... soup. Alone.
pip: He's a vampire! Look at his teeth!
pearl: He flosses, dear. You should try it.
narrator: Four seconds later, a very small bat flew into the slime. By accident.
cliff: Sir. This is a no-eating zone.
narrator: The slime apologised, gave back the bank, and kept one pen.
mayor: You're welcome, everybody!
narrator: The statue of the mayor cost nine thousand dollars. Cliff paid for the hat.
cliff: It is a very good hat."""

NEVER = """NEVER: crushes, kissing or dating; drinking or wanting blood; blood, weapons, death, drugs, alcohol, swearing, body shaming, jokes about race,
religion, disability or politics; real people, brands, games, films or songs; anything dangerous a kid could copy (fire, plugs, medicine, heights, traffic,
running away, talking to strangers online). Never the words Roblox or Blox. Never "hey kids" or anything that sounds made for little children."""

def _outline(seconds: int) -> str:
    if seconds < 120:
        return """0-2 s: the crazy thing is ALREADY happening, said in one sentence that nobody could scroll past.
2-12 s: why, in one short sentence. 12-65 s: it gets worse twice, each time sillier. 65-85 s: the fix, in the silliest way possible.
85-95 s: one last turn that is the biggest laugh. One problem, one or two places, 3 or 4 people."""
    return """0-3 s: the crazy thing is ALREADY happening, said in one sentence that nobody could scroll past.
3-20 s: how it started and what they want. 20-110 s: it gets worse three times, with a new silly person or thing in the middle.
110-150 s: somebody works it out in a clever and silly way that viewers can follow. 150-170 s: it pays off, then one last disaster."""


def _ask(prompt: str, light: bool = False, temperature: float = 1.0, key: str = "stories") -> dict:
    out = gemini.ask(prompt, BEST, temperature, light=light)
    if isinstance(out, list):                                   # sometimes it leaves out the outer brackets
        inner = out[0] if len(out) == 1 and isinstance(out[0], dict) else {}
        out = inner if key in inner else {key: out}
    if not isinstance(out, dict):
        raise RuntimeError("Gemini did not answer")
    return out


def _words(beats: list) -> int:
    return sum(len(str(b.get("say") or "").split()) for b in beats)


BRANDS = {r"\ban uber\b": "a taxi", r"\bubers?\b": "taxi", r"\bgoogled?\b": "looked up", r"\biphone\b": "phone", r"\blego\b": "toy brick", r"\bnetflix\b": "television", r"\bamazon\b": "the store",
          r"\btiktok\b": "the internet", r"\binstagram\b": "the internet", r"\bmcdonald'?s\b": "the burger place", r"\bdoritos\b": "chips", r"\bdisney\b": "the movies", r"\btesla\b": "car", r"\bwalmart\b": "the store",
          r"\bminecraft\b": "a game", r"\bfortnite\b": "a game", r"\bstarbucks\b": "the coffee place", r"\bcoca[- ]cola\b": "soda", r"\bikea\b": "the furniture store"}


def _clean(beats) -> list[dict]:
    out, checked = [], 0
    for b in beats if isinstance(beats, list) else []:
        if not isinstance(b, dict):
            continue
        who, say, action = director._name(b.get("who")), str(b.get("say") or "").strip(), str(b.get("action") or "").strip()
        say = re.sub(r"\([^)]*\)|\[[^\]]*\]|[*_\"“”]", "", say).strip()
        for brand, ours in BRANDS.items():
            say = re.sub(brand, ours, say, flags=re.I)
        if "already checked" in say.lower():               # her catchphrase is funny once
            checked += 1
            if checked > 1:
                say = re.sub(r"^I already checked[^.!?]*[.!?]\s*", "", say, flags=re.I).strip()
        if say and who in CONFIG["voices"]:
            out.append({"who": who, "say": say})
        elif action:
            out.append({"action": action})
    return out


GUESTS = {"howard": 2, "linda": 2, "greg": 2, "doug": 2, "gus": 1}
FAMILY = ("tank", "mayor", "pearl", "doyle", "mei", "rosa", "pip")            # Pip not too often: his joke is always the same
ODDLY = ("nettle", "gus", "pearl", "mei", "tank")


def cast(story: dict) -> list[str]:
    """Who is in it. The agreed stories say so; for the others: not everybody every time, and whoever the idea names."""
    if story.get("who"):
        return ["narrator", "cliff", *story["who"]]
    idea = str(story.get("title")) + " " + str(story.get("idea"))
    named = [n for n, p in NAMES.items() if re.search(rf"\b({p})\b", idea, re.I)] if not story.get("own") else []
    away = "oddly" in idea.lower()
    who = (["nettle"] if away else []) + named + random.sample([f for f in (ODDLY[1:] if away else FAMILY) if f not in named and (f != "pip" or random.random() < 0.35)], max(1, 4 - len(named) - away))
    if len(named) < 3 and random.random() < 0.25:
        who += random.choices(list(GUESTS), GUESTS.values())
    return list(dict.fromkeys(["narrator", "cliff", *who]))


def _plan(story: dict, many: bool) -> str:
    """OWNER RULE: the bot tells the stories the owner agreed to, not random ones."""
    if story.get("own"):
        return "Invent the idea yourself, but it must feel like it belongs in this list (same kind of idea, none of the same ideas):\n- " + "\n- ".join(story["like"])
    text = f"""THE STORY IS DECIDED. Tell THIS one, do not change the idea and do not replace it: "{story['title']}"."""
    if story.get("chapters"):
        text += "\n" + "\n".join(f"STORY {i + 1} tells: {c}" for i, c in enumerate(story["chapters"]))
    else:
        text += f"\nWhat goes wrong: {story['idea']}" + ("\nSTORY 1 is how it starts, STORY 2 is how it gets out of hand, STORY 3 is how it ends." if many else "")
    return text + "\nAdd your own jokes and details, but every one of them comes from this idea."


def think(lengths: list[int], done: list[str], story: dict, who: list[str], used: tuple = ()) -> list[dict]:
    """The ideas and every word that is said. Several stories = one adventure told in a row, all in ONE request, because
    the best model's free limit is only a few requests a day."""
    goals = [round((s - 4) * WORDS_A_SECOND) for s in lengths]
    many = len(lengths) > 1
    outlines = "\n".join(f"STORY {i + 1}: {s} seconds, {g - 10} to {g + 15} spoken words. Count them, most drafts are too short.\n{_outline(s)}" for i, (s, g) in enumerate(zip(lengths, goals)))
    chain = """These stories are ONE adventure told in a row. Each one must also be fun for somebody who saw only that one: the narrator says what happened before in ONE funny sentence.
NEVER say "part" or "last time". Story 1 and 2 end on a cliffhanger in the last line: the worst possible new thing. The last story really solves it with the biggest payoff.
Each has its own title, new jokes, and something new and sillier in it.""" if many else ""
    prompt = f"""{world(who)}

{FUNNY}

{NEVER}

WRITE {len(lengths)} NEW {"STORIES" if many else "STORY"}.
{outlines}
{chain}
{_plan(story, many)}
IT MUST MAKE SENSE: every line answers or causes the next one. One problem, and all of it comes from that problem. A new viewer follows it with the sound off or on.
THE FIRST LINE of every story is the narrator, it starts with exactly the words "In this town," and it says the crazy thing in the title.
The narrator says "Tank the baker", "Officer Doyle", "a kid called Pip", so a new viewer knows who is who, and early on that Cliff is a vampire and nobody knows.
The ending is a surprise and comes from this story, not from a formula. If Cliff saved the day, somebody else gets the thanks. Nobody finds out what he is.
Jokes from these were already told, do not repeat them: {json.dumps(done[-60:], ensure_ascii=False)}
THINGS THE STUDIO CAN SHOW, so build the story on them: {', '.join(director.THINGS)}. Each can be tiny or giant, one or 45, with a face, falling, chasing, dancing.
People can turn: giant_head, fat, tall, flat, tiny, giant, floating, spinning, upside_down (on the ceiling), chocolate, baby, ten_of_them (clones). PLACES: street (the square of Quietville), newtown (the square of Oddly, the other town), castle (where Cliff lives: a coffin, a fridge of tomato juice), bakery (Tank's), townhall (town meetings), a joke stage. Monsters come at night.
If something in the idea cannot be shown, say it in words or use the nearest thing from the list, but keep the idea.
{"The thing we see the most (star) is: " + story["star"] + "." if story.get("star") else ""}
{"These titles are taken, yours says what is new in THIS one: " + ", ".join(used) if used else ""}
TITLE: 2 to 6 words, 3 or 4 is best. One or two of the words in CAPITALS (the craziest ones). One or two emojis at the end. No character names, no "the". It must be true.
Examples of the shape: "Teacher Has a Pet CLOUD 🌧️😂", "$1 SUPERPOWERS 🥤⚡", "HOMEWORK is Chasing Me 📝😱".
Return JSON: {{"stories": [{{"title": "...", "idea": "the story in one sentence, for somebody who has not seen it", "star": "the ONE thing from the studio list that the story is about (if it is not on the list, the nearest one that is)",
"star_many": true if there are lots of them, false if it is one, "beats": [
 {{"who": "narrator", "say": "one or two short sentences"}},
 {{"action": "a silent picture gag, one sentence"}} (3 to 6 of these in a story, never first, never two in a row),
 ...]}}]}}"""
    out = _ask(prompt)
    if gemini.last_was_lite():                                  # the light model loses the thread in a long answer: scene by scene
        return _one_by_one(lengths, done, story, who)
    return _stories(out, len(lengths))


def _one_by_one(lengths: list[int], done: list[str], story: dict, who: list[str]) -> list[dict]:
    """OWNER RULE (Dec 23, 2026): when the best model's free room is used up, the light one goes on. It gets one Short at a
    time, with exactly what happens in it and how the one before ended, so it stays on the story."""
    parts = [story.get("idea", "")] if len(lengths) == 1 and not story.get("chapters") else story.get("chapters") or [f"How it starts: {story.get('idea', story.get('title', ''))}", "It gets completely out of hand, in two steps.", "How it is solved, in the silliest clever way, and one last joke."]
    told: list[dict] = []
    for i, seconds in enumerate(lengths):
        before = f""" Before this, in the Short called "{told[-1]['title']}": {told[-1].get('idea', '')} It ended with: "{' '.join(b['say'] for b in told[-1]['beats'] if b.get('say'))[-260:]}" Say what happened in ONE funny sentence near the start, then go on.""" if told else ""
        end = " It ends on a cliffhanger." if i + 1 < len(lengths) else " It really ends here."
        if i + 1 < len(lengths):
            end += " THIS COMES LATER, in another Short, so it does not happen yet and nobody mentions it: " + " ".join(parts[i + 1:len(lengths)])
        used = [b["say"] for t in told for b in t["beats"][-4:] if b.get("say")]
        told.append(_scenes(seconds, story, parts[i], before + end, who, used))
    return told


# OWNER RULE (Dec 24, 2026): how he and Claude chose the first ones
THUMBNAIL = """THE THUMBNAIL is SCARY or SILLY. Ask what makes somebody click on THIS title, the danger or the joke:
- SCARY when something bad is about to happen: it eats, chases, grows, traps them, counts down, or nobody knows what it is. "Town Eaten By SLIME", "NEVER Open This Coffin".
- SILLY when the title is a joke: the thing is a pet, polite, sick, has a job, or is in the wrong place. "Turkey Is MAYOR Now", "Our Werewolf Works in an OFFICE".
- SILLY when this Short is the happy ending and they win. "The Slime Said SORRY".
Who is in it: if the title is about a person (the uncle, the teacher, Dad), it is that person. Otherwise whoever has the funniest reason to be there, not the main character unless it happens to that person. The faces tell the joke: a sick thing is dizzy, somebody who won has star eyes, somebody who does not understand anything has dot eyes."""


def thumbnail(story: dict, who: list[str]) -> dict:
    """Asked for every Short, after it is written: scary or silly, who is in it, and which faces."""
    if story.get("thumb") in ("scary", "silly"):
        return story
    said = " ".join(str(b.get("say") or b.get("action")) for b in story["beats"])
    try:
        out = _ask(f"""{THUMBNAIL}

TITLE: {story['title']}
WHAT HAPPENS: {story.get('tells') or story.get('idea')}
THE WORDS: {said[:3500]}
PEOPLE: {', '.join(w for w in who if w in director.PEOPLE)}
Return JSON: {{"thumb": "scary or silly", "thumb_who": "one of the people", "thumb_face": "his face, one of: {', '.join(director.FACES)}", "thing_face": "the face of the {story.get('star') or 'thing'}, one of: happy, star, dizzy, flat, huge, dot"}}""", light=True, temperature=0.4, key="thumb")
    except RuntimeError:
        return story                                               # then engine/thumb.py decides from the pictures
    return story | {k: str(out.get(k) or "").strip().lower() for k in ("thumb", "thumb_who", "thumb_face", "thing_face")}


def _mix(stories: list[dict]) -> list[dict]:
    """Three Shorts of one story are next to each other on the channel: never three dark thumbnails of the same thing in a row."""
    if len(stories) == 3 and all(s.get("thumb") == "scary" for s in stories):
        stories[2] = stories[2] | {"thumb": "silly"}
    return stories


def _scenes(seconds: int, story: dict, chapter: str, around: str, who: list[str], used: list[str]) -> dict:
    """OWNER RULE (Dec 24, 2026): every Short stays on the topic he chose, from the first line to the last. So first the steps of
    the story are planned, all of them from the topic, and then it is written two steps at a time."""
    goal = round((seconds - 4) * WORDS_A_SECOND)
    n = 2 if seconds < 120 else 4
    plan = _ask(f"""{world(who)}

{NEVER}

Plan ONE short cartoon. TOPIC: "{story.get('title', '')}". IT TELLS EXACTLY THIS: {chapter}{around}
Give {2 * n} steps. Everything above is in them, in that order, nothing left out. Every step is one clear thing we SEE happen, and it happens BECAUSE of the step before.
Do not bring in any new creature, machine, food or place that is not in the topic. Never say what color the main thing is. Make it bigger and sillier with what is already there: more of it, the wrong size, the wrong job, somebody taking it too seriously.
The first step shows the crazy thing of THIS Short already happening (its beginning, not its end). If something grows or counts up, we see it go up step by step. The last step is the ending described above, with a last laugh that comes from an earlier step.
{THUMBNAIL}
Return JSON: {{"idea": "this Short in one sentence, for somebody who has not seen it", "star": "the ONE thing we see the most, from: {', '.join(director.THINGS)}", "star_many": true or false, "thumb": "scary or silly", "thumb_who": "who is in the thumbnail", "thumb_face": "his face, from: {', '.join(director.FACES)}", "thing_face": "the face of the star, from: happy, star, dizzy, flat, huge, dot", "steps": ["...", ...]}}""", temperature=0.8, key="steps")
    steps = [str(x) for x in plan.get("steps") or [] if x][:2 * n]
    if len(steps) < n:
        raise RuntimeError("the plan is not complete")
    per, beats = len(steps) / n, []
    for i in range(n):
        now = steps[round(i * per):round((i + 1) * per)]
        so_far = "\n".join(f"{b.get('who', '*')}: {b.get('say') or b.get('action')}" for b in beats)
        out = _ask(f"""{world(who)}

{FUNNY}

{NEVER}

One short cartoon about "{story.get('title', '')}", in {len(steps)} steps:
{chr(10).join(f'{j + 1}. {x}' for j, x in enumerate(steps))}
{'ALREADY WRITTEN:' + chr(10) + so_far if beats else 'The first line of all is the narrator, starts with exactly "In this town," and says the crazy thing. Early on we hear that Cliff is a vampire and nobody knows.'}
WRITE NOW ONLY THIS{', it goes on right after the last line' if beats else ''}: {' THEN: '.join(now)}
{goal // n - 5} to {goal // n + 12} spoken words. Everybody talks about what is happening right now, and every line answers the line before.
All jokes come from THIS topic. No new creatures, machines or food, no lists of random things. A viewer must be able to say in one sentence what is going on.
No joke or sentence from above again{', and none of these endings, they were used: ' + ' / '.join(used) if used else ''}. Nobody says "blocky", "toy", "cartoon" or "Short". {'This is the end: the last line is the best one.' if i == n - 1 else 'It is not the end yet.'}
Return JSON: {{"beats": [{{"who": "narrator", "say": "one or two short sentences"}}, {{"action": "a silent picture gag, one sentence"}} (one at most), ...]}}""", temperature=0.9, key="beats")
        new = _clean(out.get("beats"))
        if len(new) < 3:
            raise RuntimeError("a scene is missing")
        beats = _once(beats + new)
    return {"title": str(story.get("title") or ""), "idea": str(plan.get("idea") or chapter), "star": str(plan.get("star") or ""), "star_many": plan.get("star_many") is True, **{k: str(plan.get(k) or "").strip().lower() for k in ("thumb", "thumb_who", "thumb_face", "thing_face")}, "tells": chapter, "beats": beats}


def _stories(out: dict, n: int) -> list[dict]:
    found = out.get("stories") if isinstance(out.get("stories"), list) else [out]
    found = [{**s, "beats": _clean(s.get("beats"))} for s in found if isinstance(s, dict)]
    if len(found) < n or any(len(s["beats"]) < 8 for s in found[:n]):
        raise RuntimeError("the stories are not complete")
    return found[:n]


RUNNING = {"pip": r"vampire|fangs|cape|pointy|pointed|\bbat\b", "pearl": r"nephew|posture|\bgrand-", "cliff": r"clap|tomato juice|permit|i was (only|just|merely|simply)", "doyle": r"under arrest|arrest|license|illegal|permit",
           "mayor": r"nobody panic|you're welcome", "narrator": r"very small bat|tiny bat|clap|aura"}


def tired(beats: list[dict]) -> list[dict]:
    """A running joke is funny once in a video. The second time it goes (Officer Doyle may arrest two things)."""
    seen: dict = {}
    out = []
    for i, b in enumerate(beats):
        for hit in re.findall(RUNNING.get(b.get("who"), r"(?!)"), str(b.get("say") or ""), re.I)[:1]:
            hit = "bat" if "bat" in str(hit).lower() else hit
            key = b["who"] if b["who"] in ("pip", "pearl") else (b["who"], str(hit).lower()[:6])
            seen[key] = seen.get(key, 0) + 1
            if seen[key] > (2 if b["who"] == "doyle" else 1) and 0 < i < len(beats) - 1:
                break
        else:
            out.append(b)
    return out


STAR = {"goose": "duck", "bird": "pigeon", "owl": "pigeon", "parrot": "pigeon", "seagull": "pigeon", "penguin": "pigeon", "goat": "dog", "sheep": "dog", "horse": "dog", "bear": "dog", "wolf": "dog",
        "squirrel": "hamster", "rat": "hamster", "mouse": "hamster", "raccoon": "hamster", "rabbit": "hamster", "fridge": "vending", "refrigerator": "vending", "oven": "vending", "toaster": "robot", "machine": "robot", "bread": "sandwich", "toast": "sandwich",
        "octopus": "squid", "alien": "ufo", "rock": "statue", "bubble": "gum", "soup": "cauldron", "potion": "cauldron", "dragon": "monster", "giant": "monster", "troll": "monster", "candle": "cake", "cookie": "donut", "letter": "homework", "paper": "homework",
        "ticket": "homework", "sun": "moon", "star": "moon", "car": "bus", "truck": "bus", "rainbow": "cloud", "rain": "cloud", "wind": "cloud", "fog": "cloud", "weather": "cloud", "tree": "cactus", "camera": "tv", "house": "elevator", "door": "elevator", "lemonade": "vending", "spaghetti": "squid", "garlic bread": "garlic"}


def star(story: dict) -> str:
    """The thing we see the most must be something the studio can show: the nearest one."""
    want = str(story.get("star") or "").lower().strip()
    if want in director.THINGS:
        return want
    said = " ".join([want, str(story.get("title")), str(story.get("idea"))]).lower()
    near = [t for t in director.THINGS if re.search(rf"\b{t}(s|es)?\b", said)] or [v for k, v in STAR.items() if re.search(rf"\b{k}(s|es)?\b", said)]
    return near[0] if near else want


def in_this_town(story: dict) -> dict:
    """OWNER RULE (Dec 23, 2026): every video starts with "In this town"."""
    beats = [dict(b) for b in story["beats"]]
    first = next((i for i, b in enumerate(beats) if b.get("say")), 0)
    beats = beats[first:]
    if not beats[0]["say"].lower().startswith("in this town"):
        if beats[0]["who"] == "narrator":
            say = beats[0]["say"]
            beats[0]["say"] = "In this town, " + (say if re.match(r"(I|I'm|Mayor|Officer|Granny|Cliff|Tank|Mei|Rosa|Pip|Gus|Howard|Linda|Greg|Doug|Quietville|Oddly)\b", say) else say[0].lower() + say[1:])
        else:
            beats.insert(0, {"who": "narrator", "say": "In this town, nobody looks up. That is the whole problem."})
    return story | {"beats": beats}


def fix(stories: list[dict], lengths: list[int], who: list[str]) -> list[dict]:
    """A strict, funny editor: safety first, then sharper jokes, then the length. All in one request."""
    goals = [round((s - 4) * WORDS_A_SECOND) for s in lengths]
    notes = "\n".join(f"Story {i + 1} has {_words(s['beats'])} spoken words and needs {g - 10} to {g + 15}." +
                      (f" Its title is wrong: {'; '.join(p)}." if (p := titles.problems(str(s.get("title")))) else "") for i, (s, g) in enumerate(zip(stories, goals)))
    prompt = f"""{world(who)}

{FUNNY}

{NEVER}

You are the head writer. Here are the drafts: {json.dumps(stories, ensure_ascii=False)}
{notes}
1. If anything breaks the NEVER list, write that bit again so it does not.
2. Keep the idea of the story exactly. Cut anything that does not come from the one problem of the story. The thing it is about (star) is mentioned often.
3. Rewrite every line that is only information or a cliche into something funnier and shorter. Keep the good ones exactly.
4. The first line is the narrator, starts with "In this town," and must make people stop scrolling. The last line must be the best one. Something from the start must come back at the end.
5. Somebody who has never seen the show must understand it.
6. Titles: 2 to 6 words, one or two in CAPITALS, one or two emojis at the end, no character names.
Return JSON in exactly the same shape: {{"stories": [{{"title": "...", "idea": "...", "star": "...", "star_many": true or false, "beats": [...]}}]}}"""
    try:
        better = _stories(_ask(prompt, temperature=0.8), len(stories))
        if gemini.last_was_lite():                              # the first draft is better than a light rewrite
            return stories
    except RuntimeError:
        return stories
    return [{**old, **{k: new[k] for k in ("title", "idea", "star", "star_many", "beats") if new.get(k)}} if _words(new["beats"]) >= 0.6 * g else old
            for old, new, g in zip(stories, better, goals)]


def _once(beats: list[dict]) -> list[dict]:
    """Nobody says the same sentence twice in one Short."""
    seen, out = set(), []
    for b in beats:
        key = _bare(b.get("say") or b.get("action") or "")
        if key not in seen:
            out.append(b)
        seen.add(key)
    return out


def resize(story: dict, seconds: int, who: list[str], idea: str, used: list[str]) -> dict:
    """The light model is good at this: a few more jokes, or a few lines less, until the length is right."""
    goal = round((seconds - 4) * WORDS_A_SECOND)
    for _ in range(4):
        words = _words(story["beats"])
        name = [] if story.get("fixed") else titles.problems(str(story.get("title") or "")) or (["it is already used, say what is new in this one"] if not story.get("fixed") and any(_same(story["title"], u) for u in used) else [])
        if 0.86 * goal <= words <= 1.08 * goal and not name:
            break
        need = goal - words if words < 0.86 * goal else min(0, round(1.02 * goal) - words)
        numbered = [{"n": i, **b} for i, b in enumerate(story["beats"])]
        ask = ""
        if need > 0:
            ask = f"""It is {need} words too short. Write ONE new little scene of {max(3, min(14, need // 8))} beats that happen one right after the other: something sillier goes wrong because of
the same problem, and everybody answers each other. It must be about "{story.get('tells') or story.get('idea') or story['title']}": only what is already in the story, no new creature, machine, food or place. It goes in the middle, between two beats where the talk changes anyway. Say after which beat (1 to {len(numbered) - 3}). No repeated jokes."""
        elif need < 0:
            ask = f"It is {-need} words too long. Say which beats to cut: the least funny ones, never the first or the last, and what is left must still make sense."
        if name:
            ask += f"\nThe title is wrong: {'; '.join(name)}. Write a new one: 2 to 6 words, one or two in CAPITALS, one or two emojis at the end, no character names. Taken, and nothing that sounds like them: {', '.join(used)}."
        prompt = f"""{world(who)}

{FUNNY}

{NEVER}

The story: {json.dumps({"title": story["title"], "beats": numbered}, ensure_ascii=False)}
{ask}
Return JSON: {{"title": "...", "after": 9, "scene": [{{"who": "pearl", "say": "..."}}, {{"who": "narrator", "say": "..."}}], "cut": []}}"""
        out = _ask(prompt, light=True, temperature=0.9, key="scene")
        beats = story["beats"]
        if need > 0:
            spot = out.get("after") if isinstance(out.get("after"), int) else len(beats) // 2
            spot = max(1, min(len(beats) - 3, spot))
            beats = tired(beats[:spot + 1] + only(_clean(out.get("scene")), who, idea) + beats[spot + 1:])
        elif need < 0:
            cut = {c for c in out.get("cut") or [] if isinstance(c, int) and 0 < c < len(beats) - 1}
            beats = [b for i, b in enumerate(beats) if i not in cut]
        title = str(out.get("title") or "")
        ok = name and not titles.problems(title) and not any(_same(title, u) for u in used)
        story = {**story, "beats": _once(_clean(beats)), "title": title if ok else story["title"]}
    return story


def _bare(title: str) -> str:
    return re.sub(r"[^a-z0-9$]", "", str(title).lower())


def _same(a: str, b: str) -> bool:
    """Two titles a viewer would mix up: "Library Ate My LUNCH" and "The ELEVATOR Ate My LUNCH"."""
    x, y = ({w for w in re.findall(r"[a-z0-9$]+", t.lower()) if w not in ("the", "a", "an", "my", "our", "is", "of", "in", "on", "to")} for t in (a, b))
    return _bare(a) == _bare(b) or (len(x) > 1 and len(y) > 1 and len(x & y) / min(len(x), len(y)) >= 0.6)


def picture(story: dict) -> dict:
    """Who and what we see, two or three pictures for every line. Asked in halves: a long answer gets cut off."""
    numbered = [{"n": i, **b} for i, b in enumerate(story["beats"])]
    by: dict = {}
    for a in range(0, len(numbered), 18):
        for _ in range(2):
            try:
                found = _pictures(story, numbered, a, min(len(numbered), a + 18) - 1)
            except RuntimeError:
                continue
            by |= {k: v for k, v in found.items() if v}
            if len(found) >= min(12, 0.7 * (min(len(numbered), a + 18) - a)):
                break
    if len(by) < len(numbered):
        print(f"[writer] pictures: Gemini chose {len(by)} of {len(numbered)}, the director chooses the others", flush=True)
    return {**story, "beats": [{**b, "shots": by.get(i) or []} for i, b in enumerate(story["beats"])]}


def _pictures(story: dict, numbered: list[dict], first: int, last: int) -> dict:
    prompt = f"""You direct a very fast silly cartoon for teens. For every beat, choose what we see. A new picture every 2 seconds:
beats of up to 6 words get 1 picture, 7 to 11 words get 2, longer ones 3. Show the joke, not just the person talking: when the narrator says something, show THAT.
STORY: {json.dumps(numbered, ensure_ascii=False)}
DO ONLY beats {first} to {last}, every one of them.
WORDS YOU CAN USE (nothing else exists):
place: {', '.join(director.PLACES)} (stage = a colorful empty background for a quick joke picture)
people (0 to 5 in one picture, the most important first): {', '.join(director.PEOPLE)}
face: {', '.join(director.FACES)}
do: {', '.join(director.MOVES)}
effect (only when the story says so): {', '.join(director.EFFECTS)}
things (0 to 2 kinds): thing: {', '.join(director.THINGS)} | count 1 to 45 | size: tiny, small, normal, big, giant | where: {', '.join(director.WHERE)} | move: {', '.join(director.MOVE_THINGS)} | face: none, calm, happy, star, flat, huge, dizzy | as: crowd, pile
size of the picture: {', '.join(director.SIZES)} (mostly close and face: big silly faces are the show)
sound: {', '.join(director.SOUNDS)}
special: lines (shock), shake, flash, storm. text: a big funny word on the screen, 12 letters at most, only 4 or 5 times in the whole story. When Cliff embarrasses himself it is "-500 AURA", when he is secretly cool "+100 AURA" (another number every time).
The story is about: {story.get("star")}. Show it in almost every picture of a place where it is, but only from the moment the story says it is there: never before. Things that the line does not talk about are not in the picture.
RULES: whoever is talking is in the first picture of their line. The same people stay in the same place until the story moves. Change the face with every picture.
Reactions are funny: after a crazy line, cut to somebody's face: flat, blank, huge.
Return JSON: {{"beats": [{{"n": 0, "shots": [{{"place": "street", "people": [{{"name": "mayor", "face": "scream", "do": "run"}}],
 "things": [{{"thing": "slime", "count": 1, "size": "giant", "where": "behind", "move": "chase", "face": "calm"}}], "size": "full", "focus": "mayor",
 "at_word": "the word in the line where this picture starts (not for the first one)", "sound": ["boing"], "special": "", "text": "", "night": false}}]}}, ...]}}"""
    out = _ask(prompt, light=True, temperature=0.7, key="beats")
    beats = [b for b in out.get("beats") or [] if isinstance(b, dict)]
    found = {}
    for i, b in enumerate(beats):
        n = int(b["n"]) if str(b.get("n")).isdigit() else first + i
        shots = b.get("shots") or b.get("pictures") or ([b] if b.get("people") or b.get("things") else [])
        if first <= n <= last and isinstance(shots, list) and shots:
            found[n] = [x for x in shots if isinstance(x, dict)]
    return found


BANNED = re.compile(r"roblox|\bblox\b|\bsex|\bkill|\bdie\b|\bdead\b|suicid|\bblood|\bgun\b|\bdrug|\bbeer|\bwine\b|\bdamn|\bhell\b|\bcrap|\bstupid\b|girlfriend|boyfriend|\bcrush\b|\bkiss", re.I)


def problems(story: dict, seconds: int) -> list[str]:
    words = _words(story["beats"])
    goal = (seconds - 4) * WORDS_A_SECOND
    said = " ".join([story.get("title", "")] + [b.get("say") or b.get("action") or "" for b in story["beats"]])
    bad = [] if story.get("fixed") else titles.problems(str(story.get("title") or ""))
    if not 0.72 * goal <= words <= 1.1 * goal:
        bad.append(f"{words} words, it needs about {goal:.0f}")
    if m := BANNED.search(said):
        bad.append(f'the word "{m[0]}" is not for this show')
    if len({b["who"] for b in story["beats"] if b.get("say")}) < 3:
        bad.append("fewer than 3 people talk")
    if not story["beats"] or not str(story["beats"][0].get("say")).lower().startswith("in this town"):
        bad.append('it must start with "In this town"')
    return bad


def by_hand(n: int, chapter: int) -> dict | None:
    """A Short whose words are already written (scripts/001_3.txt = story 1, Short 3). Google only chooses its pictures."""
    file = path("scripts", f"{n:03d}_{chapter}.txt")
    if not os.path.exists(file):
        return None
    rows = [r.strip().split(": ", 1) for r in open(file, encoding="utf-8") if r.strip()]
    top = dict(rows[:4])
    kind, who, face, thing = top["thumb"].split()
    return {"title": top["title"], "idea": top["idea"], "tells": top["idea"], "star": top["star"], "star_many": False, "fixed": True, "hand": True, "thumb": kind, "thumb_who": who,
            "thumb_face": face, "thing_face": thing, "beats": [{"who": a, "say": b} for a, b in rows[4:]]}


def write(lengths: list[int], done: list[str], story: dict, tries: int = 3) -> list[dict]:
    """Finished stories that passed every check: {"title", "idea", "star", "beats" with their pictures}."""
    why = []
    hand = [by_hand(story["n"], i + 1) for i in range(len(lengths))] if story.get("n") else []
    if hand and all(hand):
        return [picture(s) for s in hand]
    for n in range(tries):
        try:
            who, idea = cast(story), json.dumps(story, ensure_ascii=False)
            stories = [in_this_town(s) for s in fix(think(lengths, done, story, who), lengths, who)]
            if story.get("star"):
                stories = [s | {"star": story["star"], "star_many": story.get("many", False)} for s in stories]
            stories = [s | {"places": story.get("places", []), "star": star(s)} for s in stories]
            # OWNER RULE (Dec 24, 2026): the titles are his topics. The first Short has the topic itself, the others the titles in stories.yaml
            named = [] if story.get("own") else story.get("titles") or [story["title"]]
            stories = [s | {"title": named[i], "fixed": True} if i < len(named) else s for i, s in enumerate(stories)]
            ready: list[dict] = []
            for s, sec in zip(stories, lengths):
                said = {_bare(b["say"]) for r in ready for b in r["beats"] if b.get("say")}
                s = {**s, "beats": [b for b in tired(only(s["beats"], who, idea)) if not b.get("say") or _bare(b["say"]) not in said]}      # no joke twice
                s["beats"] = _once(s["beats"])
                ready.append(resize(s, sec, who, idea, [r["title"] for r in ready] + [d.split(": ")[0] for d in done[-40:]]))
            stories = ready
            if len({_bare(s["title"]) for s in stories}) < len(stories):
                raise RuntimeError("two Shorts have the same title")
            for s, sec in zip(stories, lengths):
                if bad := problems(s, sec):
                    raise RuntimeError(f"\"{s.get('title')}\": " + "; ".join(bad))
            stories = _mix([thumbnail(picture(s), who) for s in stories])
            for s in stories:
                print(f"[writer] \"{s['title']}\" - {_words(s['beats'])} words, {len(s['beats'])} beats", flush=True)
            return stories
        except (RuntimeError, KeyError, TypeError, AttributeError, ValueError) as e:
            why.append(str(e)[:200])
            print(f"[writer] try {n + 1}: {why[-1]}", flush=True)
    raise RuntimeError("no story passed the checks: " + " | ".join(why))
