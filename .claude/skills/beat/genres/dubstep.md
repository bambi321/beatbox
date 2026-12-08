# Dubstep (136–150 BPM, half-time)

Deep, dub-leaning dubstep: 140 BPM with a half-time feel. The snare lands on beat 3 of each bar, the sub is huge, and there's lots of space, reverb and delay. The engine suits the deep and dub styles better than heavy brostep.

## Reading the numbers

| Measure | How to use it |
|---|---|
| `swing` | 0–0.1. Hats can swing slightly. |
| `bands`: sub+bass share | > 0.7: deep dubstep, a long `sub` bass in octave 1. 0.5–0.7: `reese` bass with movement. < 0.5: melodic, pads up front. |
| `brightness_hz` | < 2000: dark, dub-heavy (little air, conga and delay). > 3000: brighter, 16th hats and a lead. |
| `percussive_ratio` | > 0.4: drum-led. < 0.25: pads and bass carry it. |
| `onsets_per_beat` | > 2.5: busy hats and perc. < 1.5: sparse, kick and snare only. |

## Drums

Half-time: one snare per bar on beat 3, kicks around it. Write 2-bar (32-step) patterns.

```python
KICK  = "x.........x.....|x.....x...x....."
SNARE = "........x.......|........x......."
t.drum("kick",  KICK,  bars=..., tune=46)
t.drum("snare", SNARE, bars=..., gain=0, tune=180)
t.drum("clap",  SNARE, bars=..., gain=-6)
t.drum("hat",   "x.x.x.x.x.x.x.x.", bars=..., gain=-8, humanize=1)
t.drum("conga", "...x......x..x..", bars=..., gain=-10)   # dub skank
```

## Bass and chords

- **Bass.** Long sub notes in octave 1 (F1 ≈ 44 Hz). For movement use `reese` and open and close it with `t.sweep("bass", (bar, bar), 200, 1800)` on alternate bars. Rests make the rhythm: `"F1 - - - - - . . F1 - - . Ab1 - - ."`.
- **Chords.** Sparse and dark: minor, m7, m9 and sus pads held 2 bars each, with an offbeat `organ` or `stab` skank in dub sections.
- **Hook.** A high `lead` or `pluck` phrase with delay, or the bass rhythm itself.
- **Sidechain** light, 0.3, or none.

## Arrangement

About 192 bars (5:29 at 140): intro (32) → build → drop (32) → break (16) → drop 2 (32) → more drops or a dub section → outro (32). The first and last 32 bars follow the set's transition contract (`SKILL.md` step 5): no bass, chords only in their inner halves, and an intro that differs from every other track's.

## Mix

`t.mix("drums", highpass=110)`, heavy reverb and delay on the skank and lead (`delay=0.35`), `t.sidechain(depth=0.3)`.

## Words

- YouTube descriptor: 1 Hour Deep Dubstep Mix, Dub Dubstep Mix, Late Night Dubstep Mix
- Tags start with: dubstep, deep dubstep, 140
- Loop palettes that often fit: `night`, `forest`, `ember`
