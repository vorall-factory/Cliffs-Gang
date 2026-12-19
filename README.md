# Nurse Marie Pierre engine

Fully automatic animated drama: **Nurse Marie Pierre**, a Haitian-born nurse at the fictional
St. Celestine Memorial Hospital in Brooklyn. A new ~15-minute episode every day at 5 AM (New York),
plus a vertical Short 2 hours later. Separate engine: its own repo, settings, Drive folder and Gemini key.

What one run does (GitHub Actions, free):
1. The writers' room (Gemini) keeps a show bible in Drive (`Nurse Marie Pierre/bible.json`): cast, looks,
   voices, locations, open storylines, season plan, episode log. It writes the next episode from it:
   recap → tonight's intro → hook → A/B plots → lesson → cliffhanger → "next time".
2. Every character and the narrator has their own Kokoro voice; mouths move with the voice.
3. Characters and locations are drawn in code (`engine/puppet.py`, `engine/sets.py`); the bot invents new
   ones only when the story needs them, and records why.
4. Comic speech bubbles, narrator caption boxes, camera moves, location ambience and sound effects.
5. Uploads private + scheduled, sets the thumbnail, adds it to the playlist, schedules a Short, emails a report.

Story rules: `STORY_RULES.md`. Settings: `config.yaml`.

Run it by hand: Actions → "Nurse Marie Pierre episode" → Run workflow →
`test` (preview, no upload; download it from the run's Artifacts), `publish_now`, `normal`, or `check`.

Secrets: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, DRIVE_REFRESH_TOKEN, GEMINI_API_KEY (own project),
YT_REFRESH_TOKEN (the Nurse Marie Pierre channel; scopes youtube.upload, youtube, youtube.force-ssl).

## Comment replies
Comment replies run once a day inside the daily episode run (and `.github/workflows/comments.yml` still runs Mon, Wed, Fri at 9:53 PM; it does nothing on days already answered).
It replies as the show's team, never reveals unaired story, and never answers health questions (those are emailed to you).
Run it by hand with **preview** ticked to see the replies without posting. Its memory is `comments.json` in the Drive folder.
