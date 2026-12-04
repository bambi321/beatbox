# Hip-hop and lo-fi (68–100 BPM)

Instrumental hip-hop beats: lo-fi, chillhop, boom bap and slow trap-tinged beats. A swung kick and snare, jazzy chords, a warm sub, and vinyl texture. These are beats to listen or rap over, not DJ tools.

## Reading the numbers

| Measure | How to use it |
|---|---|
| `swing` | The swing is the feel: use the measured value, clamped to 0.12–0.25. |
| `bands`: sub+bass share | > 0.7: heavy sub, trap-tinged (long `sub` notes, 808-like). 0.5–0.7: boom bap (`deep` bass following the roots). < 0.5: lo-fi, keys-led, a light bass. |
| `brightness_hz` | < 2000: lo-fi (`t.mix` lowpass at 3000–5000 on keys and drums, `vinyl` bed). > 3000: crisp boom bap or trap (16th or triplet hats). |
| `percussive_ratio` | > 0.4: drum-led boom bap. < 0.25: keys and samples-style chords carry it. |
| `onsets_per_beat` | > 3: hat rolls and perc. < 2: kick, snare, 8th hats. |

## Drums

```python
t.drum("kick",  "x......x..x.....", bars=..., tune=50)        # boom bap; vary it every 4 bars
t.drum("snare", "....x.......x...", bars=..., gain=-2)
t.drum("hat",   "x.x.x.x.x.x.x.x.", bars=..., gain=-7, humanize=1.5)
t.drum("rim",   "..........x.....", bars=..., gain=-12)
```

Trap-tinged: `hat` 16ths with rolls (`"xxxxxxxxxxxxxxxx"` at −10 with `humanize=2`), the snare or clap on beat 3 only, and a long `sub` bass.

## Bass and chords

- **Bass.** Follows the chord roots in octave 2, often landing with the kick. No sidechain.
- **Chords.** Jazzy: m9, maj9, m11, 7 and 9 chords, 2–4 per loop, 1 bar each, played by `rhodes` or `piano` with a lazy rhythm (`"x-------..x-----"`).
- **Hook.** A short rhodes, piano or bell motif over the loop, repeated with small changes.

## Arrangement

Beats aren't DJ-mixed, so skip the 16-bar drum intro. 2:30–3:30 long:

- intro (4 bars): the chords alone, filtered, with `vinyl`
- loop A (16 bars): drums in
- loop B (16 bars): the hook joins, a kick variation
- break (4–8 bars): drums out or kick only
- loop A' (16 bars), then an outro (4–8 bars) of the chords fading out

## Mix

`t.fx("vinyl", 1, length_bars=BARS, gain=-8)`, `t.mix("chords", reverb=0.25, lowpass=4000)` for lo-fi, no `t.sidechain`.

## Words

- YouTube descriptor: Lo-Fi Hip Hop Beat, Chill Hip Hop Instrumental, Boom Bap Beat
- Tags start with: lofi hip hop, chill beats, hip hop instrumental
- Palettes: `dusk`, `sunset`
