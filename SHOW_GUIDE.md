# Cliff's Gang: show guide

Owner: Jimmy. The bot follows this file.

## The show in one line
Cliff is a vampire and a good one. When monsters come to town he stops them, and nobody ever knows it was him.

## Owner rules (Dec 23, 2026)
- Same rules as Corie's Magic: 10 Shorts a day (5 of 1:35 and 5 of 2:50) and 2 long YouTube videos a month. YouTube only. Free GitHub only.
- **Every video starts with "In this town"**, and then the story goes on.
- Cliff is the main character. Nobody in town knows he is a vampire, and it never comes out.
- One day he leaves for another town. The old town has nobody to protect it, and the new town has its own crazy things.
- The sillier the better. Viewers are teens.
- **Not only monsters** (Dec 24, 2026): crazy and silly things of every kind happen in the town. After each big Cliff story comes one of those.
- Big pictures. The words that are said are written on the picture.
- Titles: 2 to 6 words, one or two in CAPITALS, one or two emojis at the end, no character names, no tags.
- Description: one sentence about the story, then "SUBSCRIBE for +1000 AURA 🧛".
- Cliff is a grown man, pale, with a black cape. The people around him are a mix, so every viewer finds somebody.
- Running joke: "-500 AURA" on the screen when Cliff embarrasses himself.
- The bot tells the 24 stories of `stories.yaml` in order with one idea of `ideas.txt` after each, then the rest of the 500 ideas, and only then its own, which must feel like those.
- Nothing is posted before Jimmy says start. After that the bot does everything by itself.

## The two towns
- **Quietville**: small, clean, attacked every night. Its sign says "0 monsters (we think)".
- **Oddly**: one bus ride away. Houses upside down, floating trees, a giant sock everybody is proud of. Nothing surprises anybody.

## The cast
| Name | Who | The joke |
|---|---|---|
| Cliff | Vampire, 300 years old | Cape, fangs, pointed ears, and nobody notices. Terrible excuses. Tomato juice only |
| Tank | The baker, his best friend | Enormous, and scared of everything |
| Mayor Biggs | Mayor of Quietville | Takes the credit for everything |
| Granny Pearl | Neighbour | Sees every monster and thinks it is her nephew |
| Officer Doyle | The police | Always arrests the wrong one |
| Mei | Inventor | Her machines work, never the way she wanted |
| Rosa | The news | The disaster is always right behind her |
| Pip | A kid, 10 | The only one who knows. Nobody believes him |
| Mayor Nettle | Mayor of Oddly | Nothing surprises her |
| Gus | Drives bus 13 | Has seen everything, never asks |
| Howard | Werewolf | Has an office job and a schedule |
| Linda | Mummy | Wants to speak to the manager |
| Greg | Yeti | Too warm |
| Doug | Zombie | Very polite, eats only salad |

## It must look 3D (Jimmy, Dec 24, 2026: "the video looks too much like a 2D video")
- The camera never stands straight in front. It looks from the side, from low or from high, and glides during the shot (`studio/story.js`).
- Light comes from one side. Everything has a dark side and a shadow on the ground.
- Streets have houses near, further away and far off, on both sides, and real block clouds.
- Everybody has a real nose that sticks out.

## Topics, titles and thumbnails (Jimmy, Dec 24, 2026)
- The bot follows the topics he chose, from the first line to the last. Nothing random is added to fill the time.
- Titles are his topics.
- The tenth Short of the day is one of his 500 ideas.
- The thumbnail is SCARY or SILLY, whatever fits the story best (the bot decides). Scary: in the dark, the thing is awake and somebody is terrified. Silly: bright colors, somebody turned into something or a far too big thing that is very pleased. Not the main character every time (`engine/thumb.py`).
- How to choose: danger makes them click = scary. The title is a joke, or it is the happy ending = silly. Never three dark ones of the same thing in a row. The writer also picks who is in it and the faces that tell the joke (`THUMBNAIL` in `engine/writer.py`).
- Long videos (2 a month: the 1st and the 15th, since Dec 25, 2026) are finished Shorts put together, all different stories; nothing new is drawn. 8 to 10 minutes, give or take. The title always STARTS with "In This World" or "In This Town", and has a number (#1, #2 ...), never the name of a game. The thumbnail is four slanted pictures, no words about the stories on them. (Jimmy, Dec 25, 2026)

## The guardrails (Jimmy, Dec 25, 2026)
`engine/guard.py`, the same in all six bots. The numbers are locked: 10 Shorts a day, their lengths and hours, 2 long videos a month of 8 to 10 minutes, the narrator. When `config.yaml` says something else, nothing is posted. Bad words, brands, links, cruelty, romance, politics are never allowed, checked when a story is written and again right before YouTube. A second look checks every new story. Never more than 30 uploads in 24 hours. A rule changes only when Jimmy says so.
- No tags and no hashtags on any video. A Short has only its title, no description. A long video has a brief description. (Jimmy, Dec 25, 2026)
