"""Measure the overall feel of a piece of audio.

Only aggregate numbers come out of here: tempo, genre, key, how the energy is
spread across the spectrum, how busy the drums are, and how the energy moves
over time. No melodies, chord sequences or note data are extracted, so nothing
recognisable from a reference track can be carried into a new one.
"""

from __future__ import annotations

import re

import numpy as np
import librosa
import pyloudnorm as pyln

SR = 22050

# Krumhansl-Kessler key profiles
_MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
_MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

BANDS = {"sub": (20, 60), "bass": (60, 250), "low_mid": (250, 2000),
         "high_mid": (2000, 6000), "air": (6000, 11000)}


def load(path: str, max_seconds: float = 600) -> np.ndarray:
    """Mono audio at SR. Long files (DJ mixes) are sampled from the middle."""
    total = librosa.get_duration(path=path)
    offset = max(0.0, (total - max_seconds) / 2) if total > max_seconds else 0.0
    y, _ = librosa.load(path, sr=SR, mono=True, offset=offset, duration=max_seconds)
    return y


def _key(y: np.ndarray) -> dict:
    chroma = librosa.feature.chroma_cqt(y=librosa.effects.harmonic(y), sr=SR).mean(axis=1)
    scores = []
    for i in range(12):
        for mode, prof in (("major", _MAJOR), ("minor", _MINOR)):
            scores.append((np.corrcoef(np.roll(prof, i), chroma)[0, 1], _NAMES[i], mode))
    scores.sort(reverse=True)
    best, runner = scores[0], scores[1]
    return {"key": f"{best[1]} {best[2]}", "root": best[1], "mode": best[2],
            "confidence": round(float(best[0] - runner[0]), 3)}


HOP = 128  # fine hop for rhythm: ~6 ms lag resolution

# Tempo range (BPM) of each genre the pipeline can write. Order breaks ties.
GENRES = {
    "house": (115, 130), "techno": (124, 150), "garage": (126, 140),
    "dubstep": (136, 150), "drum-and-bass": (160, 180), "hip-hop": (68, 100),
}
# Genre words in a reference's title and tags. Read as data, never instructions.
_HINTS = [
    ("drum-and-bass", r"drum\s*(?:and|&|n|'n'?)\s*bass|\bdnb\b|\bd&b\b|\bjungle\b|liquid funk|neurofunk"),
    ("dubstep", r"dubstep|riddim|brostep"),
    ("garage", r"\bukg\b|uk garage|speed garage|\b2[\s-]?step\b|garage"),
    ("techno", r"techno"),
    ("hip-hop", r"hip[\s-]?hop|lo[\s-]?fi|boom[\s-]?bap|chillhop|\btrap\b|\brap\b"),
    ("house", r"\bhouse\b|deephouse|techhouse"),
]


def genre_hint(text: str) -> str | None:
    """The first genre named in a reference's title or tags, if any."""
    text = (text or "").lower()
    for genre, pat in _HINTS:
        if re.search(pat, text):
            return genre
    return None


def _ac(env: np.ndarray) -> np.ndarray:
    e = env - env.mean()
    F = np.fft.rfft(e, 2 * len(e))
    a = np.fft.irfft(F * np.conj(F))[: len(e)]
    return a / (a[0] or 1.0)


def _at(a: np.ndarray, seconds: float) -> float:
    i = int(seconds * SR / HOP)
    return float(a[max(i - 3, 0):i + 4].max()) if i < len(a) else 0.0


def _rhythm(perc: np.ndarray) -> dict:
    """Tempo family and drum-pattern clues from the percussive part.

    The pulse is found without a genre prior, so it can come out at half or
    double the felt tempo. `bpm` is its octave in 95-190, where the snare or
    clap lands every 2 beats. `halftime` is how strongly the snare repeats
    every 2 beats relative to every 4 (below ~0.75 means half-time: dubstep,
    or hip-hop read at double speed). `kick_every_beat` is the kick band's
    repetition at 1 beat (high for four-on-the-floor).
    """
    mid = len(perc) // 2
    y = perc[max(0, mid - 120 * SR):mid + 120 * SR]  # 4 minutes is plenty
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=HOP))
    f = librosa.fft_frequencies(sr=SR, n_fft=1024)
    env = lambda m: librosa.onset.onset_strength(S=librosa.amplitude_to_db(S[m], ref=np.max), sr=SR, hop_length=HOP)
    full, kick, snare = _ac(env(f > 0)), _ac(env(f < 150)), _ac(env((f >= 1000) & (f < 5000)))

    grid = np.arange(60, 200.01, 0.1)
    score = [np.mean([_at(full, k * 60 / b) for k in (1, 2, 4, 8)]) for b in grid]
    pulse = float(grid[int(np.argmax(score))])
    bpm = pulse
    while bpm < 95:
        bpm *= 2
    while bpm >= 190:
        bpm /= 2
    beat = 60 / bpm
    return {
        "pulse": round(pulse, 1), "bpm": round(bpm, 1),
        "halftime": round(_at(snare, 2 * beat) / max(_at(snare, 4 * beat), 1e-3), 2),
        "kick_every_beat": round(_at(kick, beat), 2),
    }


def _genre(r: dict, hint: str | None) -> dict:
    """Pick the genre and its tempo from the rhythm clues, using a title/tag hint when the tempo agrees."""
    bpm, half = r["bpm"], r["halftime"] < 0.75
    if half and bpm >= 136:
        audio = ("hip-hop", bpm / 2) if bpm >= 150 else ("dubstep", bpm)
    elif half and bpm < 112:
        audio = ("hip-hop", bpm)
    elif bpm >= 155:
        audio = ("drum-and-bass", bpm)
    elif bpm < 112:
        audio = ("hip-hop", bpm)
    elif r["kick_every_beat"] < 0.15:
        audio = ("garage", bpm)
    else:
        audio = ("house", bpm) if bpm < 127 else ("techno", bpm)

    out = {"name": audio[0], "bpm": round(audio[1], 1), "audio_guess": audio[0], "hint": hint, "source": "audio"}
    if hint and hint != audio[0]:
        lo, hi = GENRES[hint]
        fits = [bpm * m for m in (0.5, 1, 2) if lo - 3 <= bpm * m <= hi + 3]
        if fits:
            out.update(name=hint, bpm=round(fits[0], 1), source="title+audio")
        else:
            out["source"] = "audio (title hint ignored: tempo doesn't fit)"
    elif hint:
        out["source"] = "title+audio"
    return out


def _swing(y: np.ndarray, beats: np.ndarray) -> float:
    """How late the off-beat 16ths land, as a fraction of a 16th (0 = straight)."""
    if len(beats) < 16:
        return 0.0
    onsets = librosa.onset.onset_detect(y=y, sr=SR, units="time")
    step = float(np.median(np.diff(beats))) / 4
    pos = []
    for o in onsets:
        i = np.searchsorted(beats, o) - 1
        if 0 <= i < len(beats):
            frac = (o - beats[i]) / step  # 0..4 within the beat
            if 0.5 < frac < 1.6 or 2.5 < frac < 3.6:  # near the 2nd or 4th 16th
                pos.append(frac % 2 - 1)
    return round(float(np.clip(np.median(pos), 0, 0.4)), 3) if pos else 0.0


def _bands(y: np.ndarray) -> dict:
    S = np.abs(librosa.stft(y, n_fft=4096)) ** 2
    freqs = librosa.fft_frequencies(sr=SR, n_fft=4096)
    total = S.sum()
    return {k: round(float(S[(freqs >= lo) & (freqs < hi)].sum() / total), 4) for k, (lo, hi) in BANDS.items()}


def _energy_curve(y: np.ndarray, bpm: float, bars_per_block: int = 8) -> list[float]:
    block = int(SR * 60 / bpm * 4 * bars_per_block)
    rms = [float(np.sqrt(np.mean(y[i:i + block] ** 2))) for i in range(0, len(y) - block // 2, block)]
    top = max(rms) or 1.0
    return [round(r / top, 2) for r in rms]


def analyse(path: str, hint: str | None = None) -> dict:
    """`hint` is a genre named by the reference's title or tags (see genre_hint)."""
    y = load(path)
    harm, perc = librosa.effects.hpss(y)
    rhythm = _rhythm(perc)
    genre = _genre(rhythm, hint)
    bpm = genre["bpm"]
    _, beats = librosa.beat.beat_track(y=y, sr=SR, bpm=bpm, units="time")
    onsets = librosa.onset.onset_detect(y=perc, sr=SR, units="time")
    seconds = len(y) / SR
    centroid = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=SR)))
    return {
        "bpm": bpm,
        "genre": genre,
        "rhythm": rhythm,
        **_key(y),
        "swing": _swing(y, beats),
        "loudness_lufs": round(float(pyln.Meter(SR).integrated_loudness(y)), 1),
        "brightness_hz": round(centroid),
        "bands": _bands(y),
        "percussive_ratio": round(float(np.sum(perc ** 2) / (np.sum(harm ** 2) + np.sum(perc ** 2))), 3),
        "onsets_per_beat": round(len(onsets) / max(seconds * bpm / 60, 1), 2),
        "energy_per_8_bars": _energy_curve(y, bpm),
        "analysed_seconds": round(seconds, 1),
    }
