"""OWNER RULE: nobody on screen ever has a third arm - each person is drawn once, by engine/puppet.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import moments, puppet  # noqa: E402

assert not hasattr(moments, "_person_side"), "the old stick figure is back"
cast = {"marie": {"id": "marie", "name": "Marie Pierre", "spec": dict(puppet.MARIE)}}
opts = {"cast": cast, "here": ["marie"], "seed": 3, "text": "Call me now"}
drawn, real = [], moments._who
moments._who = lambda *a, **k: (drawn.append(a[1]), real(*a, **k))[1]
for name in moments.MOMENTS:
    moments.render(name, 2.0, opts)
for kind in ("person", "nurse", "doctor"):
    for pose in ("stand", "walk", "run", "sit", "lie", "arms_up", "kneel"):
        for desc in ("", "Marie shouts in anger", "a nurse celebrates"):
            spec = moments.clean_spec({"parts": [{"type": kind, "pose": pose}, {"type": "sign", "x": 0.8, "y": 0.4, "text": "Room 412"}]})
            drawn.clear()
            moments.render_custom(spec, 1.0, dict(opts, desc=desc))
            assert len(drawn) == (0 if pose == "lie" else 1), (kind, pose, desc, len(drawn))
            assert "Marie" not in desc or kind != "nurse" or pose == "lie" or drawn[0] == puppet.MARIE, "Marie must look like Marie"
print("[check] everyone has two arms")
