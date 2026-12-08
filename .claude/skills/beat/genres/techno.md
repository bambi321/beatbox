# Techno (124–150 BPM)

Driving, hypnotic, mostly dark. A heavy four-on-the-floor kick with a rumbling low end, layered hats, very few chords, and long 32-bar phrases that change through filters rather than new parts.

## Reading the numbers

| Measure | How to use it |
|---|---|
| `swing` | Use it, capped at 0.12. Techno is mostly straight; 0–0.05 is typical. |
| `bands`: sub+bass share | > 0.7: rumble techno (a `sub` bass on the offbeat with reverb, kick tuned low). 0.5–0.7: driving. < 0.5: hypnotic or melodic, a stab or lead up front. |
| `brightness_hz` | < 2000: dark warehouse (hats low, no ride). 2000–3500: classic. > 3500: hard or peak-time (16th hats, ride, open hats). |
| `percussive_ratio` | > 0.4: a pure tool, drums and bass only. < 0.25: melodic techno, pads and a lead carry it. |
| `onsets_per_beat` | > 3: 16th hats, perc and toms. < 2: kick, offbeat hat, one perc. |

## Drums

```python
t.drum("kick",    "x...x...x...x...", bars=..., tune=48, decay=0.35)
t.drum("hat",     "..x...x...x...x.", bars=..., gain=-4)
t.drum("hat",     "xxxxxxxxxxxxxxxx", bars=..., gain=-14, humanize=1.5)  # 16ths
t.drum("clap",    "....x.......x...", bars=..., gain=-6)                 # optional
t.drum("perc",    "...x..x.......x.", bars=..., gain=-10)
t.drum("ride",    "x.x.x.x.x.x.x.x.", bars=..., gain=-12)                # peak sections
```

## Bass and chords

- **Rumble.** A `sub` note on each offbeat (`". . F1 . . . F1 . . . F1 . . . F1 ."`) with `t.mix("bass", reverb=0.3, lowpass=300)` and sidechain at 0.7.
- **Chords.** One chord or a minor 2-chord vamp at most: `stab` or `organ` with short offbeat hits. Minor, sus4, 5 (power) chords.
- **Hook.** A repeating 1-bar `pluck` or `lead` riff of 3–5 notes, opened and closed with `t.sweep` over 16–32 bars.

## Arrangement

About 192 bars (5:49 at 132) in 32-bar phrases: intro (32) → build (riff filtered) → peak → break (16 bars, kick out, riff and pad alone) → peak 2 → outro (32). Change the filter every 8 bars. The first and last 32 bars follow the set's transition contract (`SKILL.md` step 5): no bass, chords only in their inner halves, and an intro that differs from every other track's.

## Mix

`t.mix("drums", highpass=150)`, short reverb on stabs, delay on the riff, `t.sidechain(depth=0.6)`.

## Words

- YouTube descriptor: 1 Hour Hypnotic Techno Mix, Dark Techno Mix, Warehouse Techno Mix
- Tags start with: techno, techno mix, underground techno
- Loop palettes that often fit: `original`, `night`, `ember`
