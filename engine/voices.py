"""Voices with Kokoro (free, runs on the CPU). Every character and the narrator has their own voice.

speak(text, voice, speed) -> (audio float32 @ 24 kHz, [(word, start, end)])
A voice like "af_bella,af_sarah" is a blend of two voices (used once the cast outgrows the list).
Without Kokoro installed (local previews) a silent track with estimated timings is returned.
"""
from __future__ import annotations

import re

import numpy as np

SR = 24000
_PIPES: dict = {}
_OK = None


def available() -> bool:
    global _OK
    if _OK is None:
        try:
            import kokoro  # noqa: F401
            _OK = True
        except Exception:
            _OK = False
    return _OK


def _pipe(lang: str):
    from kokoro import KPipeline
    if lang not in _PIPES:
        _PIPES[lang] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
    return _PIPES[lang]


def speak(text: str, voice: str, speed: float = 1.0, style: str = "say"):
    text = re.sub(r"\s+", " ", text).strip()
    if style == "whisper":
        speed *= 0.92
    elif style == "shout":
        speed *= 1.06
    if not available():
        ws = text.split()
        step = 60 / 150 / speed
        n = int(SR * (len(ws) * step + 0.2))
        return np.zeros(n, np.float32), [(w, i * step, (i + 1) * step) for i, w in enumerate(ws)]
    pipe = _pipe("b" if voice.startswith("b") else "a")
    chunks, words, off = [], [], 0.0
    for r in pipe(text, voice=voice, speed=speed, split_pattern=r"\n+"):
        if r.audio is None:
            continue
        a = r.audio.numpy() if hasattr(r.audio, "numpy") else np.asarray(r.audio)
        for t in (r.tokens or []):
            if t.start_ts is None or not re.search(r"\w", t.text or ""):
                continue
            words.append((t.text, off + t.start_ts, off + (t.end_ts or t.start_ts + 0.25)))
        chunks.append(a)
        off += len(a) / SR
    audio = np.concatenate(chunks).astype(np.float32) if chunks else np.zeros(SR // 2, np.float32)
    if not words:
        ws = text.split()
        step = (len(audio) / SR) / max(1, len(ws))
        words = [(w, i * step, (i + 1) * step) for i, w in enumerate(ws)]
    if style == "whisper":
        audio *= 0.55
    elif style == "shout":
        audio = np.tanh(audio * 1.6) * 0.9
    elif style == "thought":
        audio *= 0.8
    return audio, words


def mouth_track(audio: np.ndarray, fps: int) -> np.ndarray:
    """Mouth opening 0..3 per video frame, from loudness (lip-sync)."""
    hop = SR // fps
    n = max(1, len(audio) // hop)
    rms = np.sqrt(np.mean(audio[: n * hop].reshape(n, hop) ** 2, axis=1)) if len(audio) >= hop else np.zeros(1)
    if rms.max() <= 1e-6:            # silent preview: fake talking
        return np.array([(i // 3) % 3 + (1 if i % 7 else 0) for i in range(n)]) % 4
    r = rms / (np.percentile(rms, 95) + 1e-6)
    return np.digitize(r, [0.12, 0.35, 0.7])
