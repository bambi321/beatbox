# UK garage (126–140 BPM)

2-step, speed garage and bassline. A swung, skippy kick that misses beats 2 and 4, a snare or clap on 2 and 4, shuffled hats, a bouncy bass, and chopped chord stabs.

## Reading the numbers

| Measure | How to use it |
|---|---|
| `swing` | The shuffle is the genre: use 0.15–0.25 even if `swing` measures lower. |
| `bands`: sub+bass share | > 0.7: bassline or speed garage (`reese` or `organ` bass, loud and moving). 0.5–0.7: classic 2-step (`deep` or `sub`). < 0.5: vocal-garage style, keys and stabs up front. |
| `brightness_hz` | < 2000: dark, late-night (rhodes, low cutoffs). > 3000: bright (shakers, open hats, piano). |
| `percussive_ratio` | > 0.4: drum-led. < 0.25: chords and pads carry it. |
| `onsets_per_beat` | > 3: shakers, congas and clap ghosts. < 2: kick, snare, hat. |

## Drums

```python
KICK  = "x.........x.....|x.......x.x....."   # 2-step: no kick on beats 2 and 4
t.drum("kick",   KICK, bars=..., tune=50)
t.drum("snare",  "....x.......x...", bars=..., gain=-2)
t.drum("clap",   "....x.......x...", bars=..., gain=-5)     # layered with the snare
t.drum("hat",    "..x...x...x...x.", bars=..., gain=-4, humanize=1)
t.drum("shaker", "xgxgxgxgxgxgxgxg", bars=..., gain=-12, humanize=1.5)
t.drum("clap",   "...g.....g....g.", bars=..., gain=-6)   # clap ghosts
```

Speed garage uses a four-on-the-floor kick with the same swung hats and an off-beat `organ` or `reese` bass.

## Bass and chords

- **Bass.** Short, bouncy, syncopated notes in octave 2, with octave jumps and slides between root and 5th. Sidechain at 0.3–0.5.
- **Chords.** m7, m9, maj7 and 7sus4 as chopped `stab` or `organ` hits on swung offbeats (`"..x....x..x....."`), 2–4 chords.
- **Hook.** A chopped stab rhythm or a short `pluck` motif.

## Arrangement

About 192 bars (5:44 at 134): intro (32) → groove → break (8–16 bars) → drop → groove 2 → outro (32). The first and last 32 bars follow the set's transition contract (`SKILL.md` step 5): no bass, chords only in their inner halves, and an intro that differs from every other track's.

## Mix

`t.mix("drums", highpass=130)`, short reverb on the stabs, `t.sidechain(depth=0.4)`.

## Words

- YouTube descriptor: 1 Hour UK Garage Mix, 2-Step Garage Mix, Late Night Garage Mix
- Tags start with: uk garage, ukg, 2 step
- Loop palettes that often fit: `sunset`, `original`, `night`
