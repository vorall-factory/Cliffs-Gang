"""OWNER RULE: captions show the real website ("voralltech.com"); only the voice says "dot com"."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import voices as v  # noqa: E402

for said, shown in {
    "Visit vorall tech dot com today": "Visit voralltech.com today",
    "VISIT DISCIPLINE FREQUENCY ZONE DOT COM": "VISIT DISCIPLINEFREQUENCYZONE.COM",
    "Go to www.bookinggecko.com now": "Go to www.bookinggecko.com now",
    "Look at amazon dot com": "Look at amazon.com",
    "Then the dot com bubble burst": "Then the dot com bubble burst",
}.items():
    assert v.real_sites(said) == shown, (said, v.real_sites(said))
assert v.speakable("Visit voralltech.com") == "Visit vorall tech dot com"
print("[check] websites are captioned right")
