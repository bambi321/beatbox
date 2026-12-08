# House (115–130 BPM)

Deep, classic, piano and tech house. Four-on-the-floor kick, offbeat hats, claps on 2 and 4, a bass that syncopates around the kick, and chords that carry the groove.

## Reading the numbers

| Measure | How to use it |
|---|---|
| `swing` | `Track(swing=...)`, capped at 0.25. If it's 0, use 0.05–0.1 anyway; dead-straight hats sound robotic. |
| `bands`: sub+bass share | > 0.7: deep, sub-led (`deep`/`sub` bass, roots in octave 2, fewer highs). 0.5–0.7: classic. < 0.5: lighter and keys-led (`organ` bass, piano or stabs up front). |
| `brightness_hz` | < 2000: dark and deep (low pad cutoff, `rhodes`, little air). 2000–3000: classic house. > 3000: bright (`piano`, `ride`, open hats, higher cutoffs). |
| `percussive_ratio` | > 0.4: drum-forward and tool-ish. < 0.25: lush, with chords and pads carrying the track. |
| `onsets_per_beat` | > 3: busy (16th shakers, `conga`/`perc` fills, ride). < 2: minimal (kick, clap, offbeat hat). |

## Drums

```python
t.drum("kick",    "x...x...x...x...", bars=..., tune=44)       # tuned near the root
t.drum("clap",    "....x.......x...", bars=..., gain=-3)
t.drum("hat",     "..x...x...x...x.", bars=..., gain=-4, humanize=1)
t.drum("shaker",  "xgxgxgxgxgxgxgxg", bars=..., gain=-12, humanize=1.5)
```

Busy references add `ride`, `conga` and `perc` fills; minimal ones keep to kick, clap and offbeat hat.

## Bass and chords

- **Kick and bass.** Tune the kick near the root (`tune=` Hz). The bassline syncopates *around* the kick: leave step 0 empty or short. Sidechain at 0.5–0.7.
- **Chords.** Minor 7ths, 9ths and 11ths and sus chords give the deep-house colour. Stabs go on offbeats, pads hold long, and progressions run 2–4 chords.
- **Hook.** A stab rhythm, an organ-bass riff, or a rhodes, piano or pluck motif.

## Arrangement

About 192 bars (6:12 at 124): intro (32) → groove → break → drop → second groove → outro (32). Use the energy curve to decide how many breaks. The first and last 32 bars follow the set's transition contract (`SKILL.md` step 5): no bass, chords only in their inner halves, and an intro that differs from every other track's.

## Mix

`t.mix("drums", highpass=140)`, reverb on chords and pads, `t.sidechain(depth=0.6)`.

## Words

- YouTube descriptor: 1 Hour Deep House Mix, Late Night House Mix, Melodic House Mix
- Tags start with: house music, deep house
- Loop palettes that often fit: `night`, `sunset`, `ocean`, `original`
