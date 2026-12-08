# Drum & bass (160–180 BPM)

Liquid, rollers, jungle-tinged or darker neuro. Fast two-step breakbeats over a slow, heavy low end: the drums run at 174 while the bass and chords move at half that speed. Write at the full tempo (~174), never at the 87 half-time.

## Reading the numbers

| Measure | How to use it |
|---|---|
| `swing` | Ignore it; the detector is unreliable at this tempo. Use 0–0.04. |
| `bands`: sub+bass share | > 0.7: sub-led, `sub` bass rooted in octave 1–2 (F1 ≈ 44 Hz). 0.5–0.7: `reese` or `deep` bass with movement. < 0.5: lighter, breaks-led, pads and keys up front. |
| `brightness_hz` | < 2000: dark rollers (low pad cutoff, little air). 2000–3000: classic liquid. > 3000: bright (16th shakers, ride, piano, higher cutoffs). |
| `percussive_ratio` | < 0.25: liquid, pads and keys carry it. > 0.4: drum-led rollers or jungle. |
| `onsets_per_beat` (at 174) | > 2: busy breaks (ghost snares, 16th shakers, ride). < 1.5: sparse two-step. |

Liquid with a high sub share is the most common: lush m9 and maj7 pads, rhodes or piano, a soft sub bass, crisp breaks.

## Drums

Two-step is the backbone: kick on 1 and the "and" of 3, snare on 2 and 4 of each 174 bar. Write the patterns as 2 bars (32 steps) so the second bar can vary.

```python
KICK  = "x.........x.....|x.........x....."   # two-step
KICK2 = "x.........x.....|x.......x.x....."   # the push before a phrase change
SNARE = "....x.......x...|....x.......x..."
GHOST = "..........g.....|.......g......g."   # ghost snares between the hits
HATS  = "x.x.x.x.x.x.x.x."                    # 8ths; 16th shakers on top for busier tracks
t.drum("kick",  KICK,  bars=..., tune=52, decay=0.22)
t.drum("snare", SNARE, bars=..., gain=0, tune=200)
t.drum("snare", GHOST, bars=..., gain=-4)       # g = ghost, already −9 dB
t.drum("hat",   HATS,  bars=..., gain=-6, humanize=1)
t.drum("ride",  "x...x...x...x...", bars=..., gain=-12)  # liquid lift in the drops
```

Snare first, kick second: the snare is the loudest drum in drum & bass. Keep the kick short (decay 0.2–0.25) so it doesn't smear into the sub.

## Bass and chords

- **Bass at half speed.** Long notes, one or two per bar, rooted in octave 1–2. A typical shape holds the root for most of a bar and moves to the 3rd, 5th or 7th for the last 4–6 steps. `sub` for liquid, `reese` for darker rollers (with `t.sweep("bass", ...)` to open and close it). The bass can land with the kick; it doesn't have to dodge it.
- **Chords.** Lush and slow: 2 bars per chord (`bars_per_chord=2`), 4-chord progressions of m9, m11, maj7, maj9 and 7sus4. Pads hold; rhodes or piano play a slow rhythm like `"x-------...x----"`.
- **Hook.** A high rhodes, piano, pluck or stab motif with lots of space, often 1 bar of phrase and 1 bar of rest, sitting over the pads.
- **Sidechain** light, 0.25–0.4, or none.

## Arrangement

At 174 BPM, 200 bars ≈ 4:36. 32-bar blocks:

- intro, 32 bars: no bass; its own recipe (a filtered break, percussion first, hats and a hook preview ...), with pads or keys only in bars 17–32. The first and last 32 bars follow the set's transition contract (`SKILL.md` step 5): no bass, chords only in their inner halves, and an intro that differs from every other track's.
- drop 1, 32 bars: bass in, full breaks, the hook in the second 16
- breakdown, 16–32 bars: drums out or reduced to hats, pads and hook alone, the sub held or gone, a riser at the end
- drop 2, 32 bars: everything back, a variation (KICK2 push, ride, extra ghosts)
- outro, 32 bars: bass out, pads or keys only in the first 16, drums thinning last

## Mix

`t.mix("drums", highpass=100)` (keep the snare's body), generous reverb on pads and keys (0.4–0.6), delay on the hook, `t.sidechain(depth=0.3)`.

## Words

- YouTube descriptor: 1 Hour Liquid Drum & Bass Mix, Atmospheric Drum & Bass Mix, Rolling Drum & Bass Mix
- Tags start with: drum and bass, liquid dnb, dnb, 174 bpm
- Loop palettes that often fit: `night`, `ocean`, `ice`
