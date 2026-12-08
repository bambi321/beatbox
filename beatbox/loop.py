"""Recolour the channel's disco loop to suit a set, and time it to the set's tempo.

    .venv/bin/python -m beatbox.loop brand/disco-loop.mp4 sets/<name>/loop.mp4 --palette night --bpm 174
    .venv/bin/python -m beatbox.loop ... --preview sets/<name>/loop-preview.png

The loop is flat pixel art, so each of its colours can be moved on its own:
every pixel is matched to a colour family (sky, magenta, cyan, gold, green
...) and the palette moves each family to a new hue, saturation and
brightness. Skin tones in the dancers' strip are left alone. The frames are untouched otherwise, so
the recoloured loop is still seamless.

The floor changes colour every 10 frames: a 180 BPM pulse at the source's
30 fps. `--bpm` changes the frame rate (not the frames) so the floor flashes
on that tempo's beat: 29 fps for 174 BPM. For slow sets pass double the
tempo (194 for 97 BPM) so the animation keeps near its natural speed.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

SOURCE_FPS, SOURCE_BPM = 30, 180  # the floor flips every 10 frames at 30 fps
DANCERS = (0.38, 0.54)  # the dancers' heads and arms, as a fraction of the height: skin is protected here only

# The loop's colour families: (hue from, hue to, min saturation, min value, max value).
# A pixel joins the first family it matches; anything unmatched (white, black, greys, skin) keeps its colour.
FAMILIES = [
    ("magenta", (280, 340, 0.25, 0.60, 1.01)),  # floor tiles, speaker cones, shirts, pink hair, sparkles
    ("purple", (270, 340, 0.30, 0.25, 0.60)),   # equaliser bars and beams
    ("sky", (225, 300, 0.20, 0.00, 0.60)),      # night sky, dark floor tiles, speaker cabinets
    ("trim", (235, 290, 0.25, 0.60, 1.01)),     # lavender trousers, speaker trims, the mirror ball's string
    ("shadow", (330, 360, 0.20, 0.00, 0.40)),   # warm dark greys
    ("cyan", (165, 215, 0.40, 0.70, 1.01)),     # floor tiles, speaker tweeters, a shirt, stars, pale-blue beam blends
    ("teal", (180, 215, 0.40, 0.20, 0.70)),     # equaliser bars
    ("steel", (210, 235, 0.25, 0.45, 1.01)),    # mid steel-blue where beams cross the floor
    ("gold", (36, 70, 0.45, 0.50, 1.01)),       # floor tiles, a shirt, blonde hair, beams
    ("orange", (5, 36, 0.40, 0.45, 1.01)),      # where a gold beam crosses magenta (skin is protected)
    ("green", (70, 160, 0.40, 0.40, 1.01)),     # a shirt
]

# Each palette moves a family to (new hue, saturation x, value x). Families it leaves out keep their colour.
# Pick the palette whose mood matches the set's name; add one here when none fits.
PALETTES = {
    "original": {},  # the brand colours, unchanged: only the tempo timing applies
    "night": {  # midnight blue, royal blue, ice blue, moonlight silver
        "steel": (215, 0.90, 1.00),
        "magenta": (222, 0.95, 0.96), "purple": (232, 1.00, 0.95), "sky": (224, 1.00, 1.05),
        "trim": (226, 0.85, 0.95), "shadow": (224, 0.80, 1.00), "cyan": (198, 0.62, 0.92),
        "teal": (210, 0.85, 0.95), "gold": (218, 0.26, 0.86), "orange": (218, 0.30, 0.84),
        "green": (172, 0.80, 0.90),
    },
    "sunset": {  # plum dusk sky, coral, amber, rose, warm gold
        "steel": (18, 0.70, 0.95),
        "magenta": (8, 0.85, 0.98), "purple": (335, 0.90, 0.95), "sky": (305, 1.00, 1.00),
        "trim": (20, 0.55, 0.95), "shadow": (310, 0.80, 1.00), "cyan": (36, 0.85, 0.98),
        "teal": (345, 0.85, 0.85), "gold": (48, 1.00, 1.00), "orange": (24, 1.00, 1.00),
        "green": (330, 0.70, 0.95),
    },
    "ember": {  # smouldering maroon sky, fire red, orange, gold
        "steel": (12, 0.80, 0.90),
        "magenta": (2, 0.95, 0.95), "purple": (352, 0.95, 0.85), "sky": (350, 0.95, 0.95),
        "trim": (14, 0.60, 0.90), "shadow": (350, 0.80, 1.00), "cyan": (28, 0.95, 1.00),
        "teal": (8, 0.90, 0.80), "gold": (45, 1.00, 1.00), "orange": (22, 1.00, 1.00),
        "green": (38, 0.90, 1.00),
    },
    "forest": {  # deep green night, leaf green, moss, lime, firefly gold
        "steel": (125, 0.60, 0.85),
        "magenta": (135, 0.80, 0.85), "purple": (150, 0.90, 0.80), "sky": (160, 1.00, 0.95),
        "trim": (100, 0.45, 0.85), "shadow": (150, 0.80, 1.00), "cyan": (78, 0.80, 0.95),
        "teal": (165, 0.85, 0.85), "gold": (48, 1.00, 1.00), "orange": (38, 0.90, 0.95),
        "green": (110, 0.90, 0.95),
    },
    "ice": {  # dark slate, frost, pale cyan, snow white
        "steel": (205, 0.45, 1.00),
        "magenta": (196, 0.50, 0.98), "purple": (206, 0.75, 0.90), "sky": (212, 1.00, 1.00),
        "trim": (200, 0.30, 1.00), "shadow": (212, 0.60, 1.00), "cyan": (186, 0.25, 1.00),
        "teal": (200, 0.70, 0.95), "gold": (200, 0.08, 1.00), "orange": (200, 0.15, 1.00),
        "green": (176, 0.45, 1.00),
    },
    "ocean": {  # deep sea navy, aqua, sea green, sand
        "steel": (190, 0.70, 0.95),
        "magenta": (182, 0.85, 0.90), "purple": (196, 0.90, 0.85), "sky": (205, 1.00, 1.00),
        "trim": (186, 0.50, 0.95), "shadow": (205, 0.80, 1.00), "cyan": (160, 0.60, 0.95),
        "teal": (192, 0.85, 0.90), "gold": (40, 0.45, 0.95), "orange": (30, 0.50, 0.95),
        "green": (152, 0.80, 0.90),
    },
}


def _hsv(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mx, mn = rgb.max(-1), rgb.min(-1)
    d = mx - mn
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    safe = np.where(d == 0, 1, d)
    h = np.select([mx == r, mx == g], [(g - b) / safe % 6, (b - r) / safe + 2], (r - g) / safe + 4) * 60
    h = np.where(d == 0, 0, h)
    s = np.where(mx == 0, 0, d / np.where(mx == 0, 1, mx))
    return h, s, mx


def _rgb(h: np.ndarray, s: np.ndarray, v: np.ndarray) -> np.ndarray:
    c = v * s
    x = c * (1 - np.abs(h / 60 % 2 - 1))
    z = np.zeros_like(c)
    k = (h // 60).astype(int) % 6
    r = np.choose(k, [c, x, z, z, x, c])
    g = np.choose(k, [x, c, c, x, z, z])
    b = np.choose(k, [z, z, x, c, c, x])
    return np.stack([r, g, b], -1) + (v - c)[..., None]


def recolour(frame: np.ndarray, palette: dict) -> np.ndarray:
    """One RGB uint8 frame, its colour families moved as the palette says."""
    rgb = frame.astype(np.float32) / 255
    h, s, v = _hsv(rgb)
    rows = np.arange(frame.shape[0])[:, None] / frame.shape[0]
    skin = (h >= 10) & (h < 36) & (s < 0.78) & ~((s > 0.6) & (v > 0.95))
    skin &= (rows >= DANCERS[0]) & (rows <= DANCERS[1])
    done = skin.copy()
    nh, ns, nv = h.copy(), s.copy(), v.copy()
    for family, (h0, h1, smin, vmin, vmax) in FAMILIES:
        m = ~done & (h >= h0) & (h < h1) & (s >= smin) & (v >= vmin) & (v < vmax)
        done |= m
        if family in palette:
            th, sx, vx = palette[family]
            nh[m], ns[m], nv[m] = th, np.clip(s[m] * sx, 0, 1), np.clip(v[m] * vx, 0, 1)
    return (np.clip(_rgb(nh, ns, nv), 0, 1) * 255 + 0.5).astype(np.uint8)


def _size(path: Path) -> tuple[int, int, int]:
    info = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
         "stream=width,height,nb_read_frames", "-of", "json", str(path)],
        capture_output=True, text=True, check=True).stdout)["streams"][0]
    return info["width"], info["height"], int(info["nb_read_frames"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--palette", choices=sorted(PALETTES), required=True)
    ap.add_argument("--bpm", type=float, help="time the floor flashes to this tempo (default: keep 30 fps)")
    ap.add_argument("--preview", type=Path, help="also save a 2x2 sheet of frames, before and after")
    a = ap.parse_args()

    w, h, n = _size(a.src)
    fps = SOURCE_FPS * a.bpm / SOURCE_BPM if a.bpm else SOURCE_FPS
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", str(a.src), "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{w}x{h}", "-r", f"{fps:g}", "-i", "-", "-c:v", "libx264", "-crf", "18",
                            "-preset", "slow", "-tune", "animation", "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart", str(a.out)], stdin=subprocess.PIPE)
    picks, before, after = {0, n // 4, n // 2, 3 * n // 4}, [], []
    for i in range(n):
        frame = np.frombuffer(dec.stdout.read(w * h * 3), np.uint8).reshape(h, w, 3)
        out = recolour(frame, PALETTES[a.palette])
        enc.stdin.write(out.tobytes())
        if i in picks:
            before.append(frame)
            after.append(out)
    enc.stdin.close()
    enc.wait()
    dec.wait()

    if a.preview:
        half = lambda f: np.asarray(Image.fromarray(f).resize((w // 2, h // 2), Image.NEAREST))
        sheet = np.vstack([np.hstack([half(b), half(f)]) for b, f in zip(before, after)])
        Image.fromarray(sheet).save(a.preview)
    print(f"LOOP={a.out}  {n} frames at {fps:g} fps = {n / fps:.3f}s per pass  palette {a.palette}")


if __name__ == "__main__":
    main()
