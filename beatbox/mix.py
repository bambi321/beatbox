"""Mix finished tracks into one continuous DJ set, ready for YouTube.

    .venv/bin/python -m beatbox.mix new "<Set title>" --from tracks/.wip-<id> --count 15
    .venv/bin/python -m beatbox.mix render sets/<name> tracks/<a> tracks/<b> ... [--overlap 32] [--fade-in 4] [--fade-out 15]
    .venv/bin/python -m beatbox.mix video sets/<name>               # needs sets/<name>/loop.mp4

`new` makes sets/<name>/ and one work-in-progress folder per track
(tracks/.wip-<id>-01 ...), each with the reference's style.json.

`render` lines the tracks up on the bar grid and overlaps each outro with the
next intro for `--overlap` bars, the way a DJ would: the highs crossfade
across the whole overlap and the lows swap at its midpoint. Every track must
share one tempo. The set fades in over its first `--fade-in` seconds and out
over its last `--fade-out` seconds. Writes mix.wav, mix.mp3, tracklist.md
(YouTube chapters) and render.json.

`video` repeats the set's animated loop (sets/<name>/loop.mp4, made by
beatbox.loop) under mix.wav for the whole set and writes mix.mp4, the upload,
plus thumbnail.png, a still from the loop.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from .engine import SR, _limit
from .rename import slug

ROOT = Path(__file__).resolve().parent.parent
_LOW = signal.butter(4, 180, "lowpass", fs=SR, output="sos")


def _title(track: Path) -> str:
    meta = track / "meta.md"
    if meta.exists():
        first = meta.read_text().splitlines()[0]
        if first.startswith("# "):
            return first[2:].strip()
    return track.name.replace("-", " ").title()


def _clock(s: float) -> str:
    s = int(s)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


TRUE_PEAK = -1.0  # dBTP ceiling for the finished set


def _measure(wav: Path) -> tuple[float, float]:
    """Integrated loudness (LUFS) and true peak (dBTP), via ffmpeg's EBU R128 meter."""
    meter = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav),
                            "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
    return (float(re.findall(r"I:\s+(-?[\d.]+) LUFS", meter)[-1]),
            float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", meter)[-1]))


def _split(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Lows below 180 Hz and everything else; the two add back up exactly."""
    low = signal.sosfiltfilt(_LOW, x, axis=0)
    return low, x - low


def _fade(x: np.ndarray, seconds: float, out: bool) -> np.ndarray:
    """A smooth (sine-squared) fade over the first, or with `out` the last, `seconds` of x."""
    n = min(int(seconds * SR), len(x))
    if n <= 0:
        return x
    x = x.copy()
    curve = np.sin(np.linspace(0, np.pi / 2, n, dtype=np.float32))[:, None] ** 2
    if out:
        x[-n:] *= curve[::-1]
    else:
        x[:n] *= curve
    return x


def _blend(a: np.ndarray, b: np.ndarray, bar: int) -> np.ndarray:
    """Overlap the end of `a` with the start of `b` (same length): highs crossfade, lows swap mid-way."""
    n = len(a)
    t = np.linspace(0, 1, n)[:, None]
    swap = np.clip((np.arange(n) - (n - bar) / 2) / bar, 0, 1)[:, None]  # 1-bar ramp at the midpoint
    a_lo, a_hi = _split(a)
    b_lo, b_hi = _split(b)
    out = a_hi * np.cos(t * np.pi / 2) + b_hi * np.sin(t * np.pi / 2) + a_lo * (1 - swap) + b_lo * swap
    return _limit(out.T).T


def new(args) -> None:
    src = Path(args.src)
    style = src / "style.json"
    if not style.exists():
        sys.exit(f"{style} not found: run beatbox.fetch first")
    set_dir = ROOT / "sets" / slug(args.title)
    if set_dir.exists():
        sys.exit(f"{set_dir.relative_to(ROOT)} already exists: pick another title")
    set_dir.mkdir(parents=True)
    shutil.copy(style, set_dir / "style.json")
    (set_dir / "set.json").write_text(json.dumps({"title": args.title, "count": args.count}, indent=2) + "\n")
    print(f"SET_DIR={set_dir.relative_to(ROOT)}")
    for i in range(1, args.count + 1):
        d = src.parent / f"{src.name}-{i:02d}"
        d.mkdir(exist_ok=False)
        shutil.copy(style, d / "style.json")
        print(f"TRACK_DIR={d.resolve().relative_to(ROOT)}")
    if [p.name for p in src.iterdir()] == ["style.json"]:
        shutil.rmtree(src)


def render(args) -> None:
    set_dir, tracks = Path(args.set_dir), [Path(t) for t in args.tracks]
    renders = [json.loads((t / "render.json").read_text()) for t in tracks]
    bpms = {r["bpm"] for r in renders}
    if len(bpms) > 1:
        sys.exit(f"tracks must share one tempo, got {sorted(bpms)}")
    bpm = bpms.pop()
    bar_f = SR * 240 / bpm
    bar, ov = round(bar_f), round(args.overlap * bar_f)
    for t, r in zip(tracks, renders):
        if r["bars"] < 2 * args.overlap + 16:
            sys.exit(f"{t} has {r['bars']} bars: too short for a {args.overlap}-bar overlap")

    out_wav = set_dir / "mix.wav"
    chapters, carry, pos = [], None, 0
    with sf.SoundFile(out_wav, "w", SR, 2, subtype="PCM_24") as out:
        for i, (t, r) in enumerate(zip(tracks, renders)):
            x, sr = sf.read(t / "track.wav", dtype="float32", always_2d=True)
            assert sr == SR, f"{t}: sample rate {sr}"
            last = i == len(tracks) - 1
            end = len(x) if last else round((r["bars"] - args.overlap) * bar_f)  # where the next track comes in
            if carry is None:
                chapters.append((0, t, r))
                chunk = _fade(x[:end], args.fade_in, out=False)  # the set fades in
                pos = end
            else:
                head = x[:ov]
                head = np.pad(head, ((0, ov - len(head)), (0, 0)))
                out.write(_blend(carry, head, bar))
                chapters.append(((pos + ov / 2) / SR, t, r))  # the bass swap is where the track arrives
                chunk = x[ov:end]
                pos += ov + (end - ov)
            out.write(_fade(chunk, args.fade_out, out=True) if last else chunk)  # and fades out
            if not last:
                carry = x[end:end + ov]
                carry = np.pad(carry, ((0, ov - len(carry)), (0, 0)))
            print(f"  {i + 1:2d}/{len(tracks)}  {_clock(chapters[-1][0]):>7}  {_title(t)}", flush=True)

    lufs, peak = _measure(out_wav)
    if peak > TRUE_PEAK:  # inter-sample peaks would clip once YouTube re-encodes: turn the whole set down
        tmp = out_wav.with_suffix(".tmp.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out_wav), "-af",
                        f"volume={TRUE_PEAK - peak:.2f}dB", "-c:a", "pcm_s24le", str(tmp)], check=True)
        tmp.replace(out_wav)
        lufs, peak = _measure(out_wav)
    mp3 = set_dir / "mix.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out_wav),
                    "-codec:a", "libmp3lame", "-b:a", "320k", str(mp3)], check=True)
    duration = sf.info(out_wav).duration

    style = json.loads((set_dir / "style.json").read_text())["style"]
    info = {
        "bpm": bpm, "key": "", "genre": renders[0].get("genre", style["genre"]["name"]),
        "duration_s": round(duration, 2), "lufs": lufs, "true_peak_db": peak, "overlap_bars": args.overlap,
        "fade_in_s": args.fade_in, "fade_out_s": args.fade_out,
        "tracks": [{"title": _title(t), "dir": str(t), "key": r.get("key", ""), "chapter_s": round(s, 2)}
                   for s, t, r in chapters],
    }
    (set_dir / "render.json").write_text(json.dumps(info, indent=2) + "\n")
    lines = [f"{_clock(s)} {_title(t)}" for s, t, _ in chapters]
    (set_dir / "tracklist.md").write_text("\n".join(lines) + "\n")
    print(f"MIXED={mp3}  {_clock(duration)}  {lufs} LUFS  true peak {peak} dB")


def video(args) -> None:
    set_dir = Path(args.set_dir)
    loop, wav = set_dir / "loop.mp4", set_dir / "mix.wav"
    mp4, thumb = set_dir / "mix.mp4", set_dir / "thumbnail.png"
    for f in (loop, wav):
        if not f.exists():
            sys.exit(f"{f} not found" + (": make it with beatbox.loop" if f == loop else ""))
    # The loop is seamless, so it repeats by stream copy: no re-encode, and -t trims it to the mix exactly.
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(loop), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                    "-t", f"{sf.info(wav).duration:.3f}", "-movflags", "+faststart", str(mp4)], check=True)
    # The YouTube thumbnail is a still of the same animation, mid-loop.
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(loop), "-vf",
                    "select=eq(n\\,75),scale=1280:720:flags=neighbor", "-frames:v", "1", str(thumb)], check=True)
    print(f"VIDEO={mp4}\nTHUMBNAIL={thumb}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("new")
    a.add_argument("title")
    a.add_argument("--from", dest="src", required=True)
    a.add_argument("--count", type=int, default=15)
    a.set_defaults(fn=new)
    a = sub.add_parser("render")
    a.add_argument("set_dir")
    a.add_argument("tracks", nargs="+")
    a.add_argument("--overlap", type=int, default=32, help="bars each outro overlaps the next intro")
    a.add_argument("--fade-in", type=float, default=4.0, help="seconds the set fades in over")
    a.add_argument("--fade-out", type=float, default=15.0, help="seconds the set fades out over")
    a.set_defaults(fn=render)
    a = sub.add_parser("video")
    a.add_argument("set_dir")
    a.set_defaults(fn=video)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
