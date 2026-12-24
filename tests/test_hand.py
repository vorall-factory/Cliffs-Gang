"""The Shorts whose words are already written."""
import glob
import re

from engine import director, titles, writer
from engine.show import CONFIG, path


def test_every_written_short_is_fine():
    files = glob.glob(path("scripts", "*.txt"))
    assert files
    for f in files:
        n, c = map(int, re.search(r"(\d+)_(\d)\.txt", f).groups())
        s = writer.by_hand(n, c)
        assert not titles.problems(s["title"]), s["title"]
        assert s["star"] in director.THINGS and s["thumb_who"] in director.PEOPLE and s["thumb_face"] in director.FACES
        assert all(b["who"] in CONFIG["voices"] for b in s["beats"])
        assert not writer.problems(s, 170 if writer._words(s["beats"]) > 400 else 95), f
