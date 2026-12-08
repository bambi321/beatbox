# beatbox

Original, royalty-free DJ sets written as code. Give it a YouTube link to a track or mix you like the feel of, and it works out the genre (house, techno, UK garage, dubstep, drum & bass or hip-hop), composes enough **new** tracks in that style for a 50–60 minute set, DJ-mixes them into one continuous mix, and builds an upload video: your channel's animated loop, recoloured to match the set's name, playing under the whole mix.

```
/beat https://www.youtube.com/watch?v=...
```

| Output | What it is |
|---|---|
| `sets/<name>/mix.mp4` | **The upload**: the set's animated loop repeating under the whole mix, 1920×1080. |
| `sets/<name>/meta.md` | YouTube title, description with chapter timestamps, and tags. |
| `sets/<name>/thumbnail.png` | The YouTube thumbnail: a still from the loop. |
| `sets/<name>/loop.mp4` | The channel's loop, recoloured for this set and timed so its dance floor flashes on the beat. |
| `sets/<name>/mix.mp3`, `tracklist.md` | The mix as audio (320k, −14 LUFS, YouTube's loudness, fading in over 4 seconds and out over 15), and the chapters on their own. |
| `tracks/<title>/track.py`, `track.mp3` | Each track in the set: the song as a Python script, and its render. Edit the script and re-run to change the music. |

## How it works

```
YouTube link
   │  beatbox.fetch      yt-dlp → analyse → delete the audio
   ▼
style.json               genre, tempo, key, swing, low-end share, brightness, drum density, energy curve
   │  Claude              opens the genre's playbook and plans a set: tempo, key path, energy arc, a different intro per track
   ▼
tracks/*/track.py        one script per track, using the beatbox engine (drums, bass, chords, melody, fx, mix)
   │  python track.py     every sound synthesised from scratch, then mixed and mastered
   │  beatbox.check       measures each track against the reference and flags problems
   ▼
tracks/*/track.wav
   │  beatbox.mix render  32-bar DJ transitions (highs crossfade, lows swap mid-way), a fade in and out → mix.wav, mix.mp3, chapters
   │  beatbox.loop        recolours brand/disco-loop.mp4 to match the set's name, timed to its tempo
   │  beatbox.mix video   the loop repeated under the mix → mix.mp4, plus a thumbnail from the loop
   ▼
mix.mp4 + thumbnail.png + meta.md
```

## Why it's copyright-safe

Content ID flags audio that matches a recording or a recognisable melody. beatbox is built so neither can get into a set:

- **Only aggregate numbers leave the reference.** The analysis measures tempo, key, spectrum balance and energy, never notes, chords or melodies, so there is nothing recognisable to copy. See `beatbox/analysis.py`.
- **The reference audio is deleted** straight after analysis, and it's never mixed in.
- **Every sound is synthesised** from oscillators and noise in `beatbox/engine.py`. There are no samples or loops from anywhere.
- **Chords, basslines and melodies are written fresh** for each track. The skill also checks earlier tracks so progressions don't repeat.

Tempo, key, genre and groove aren't owned by anyone. False Content ID claims can still happen on any upload; if one does, dispute it and point to the track's `track.py`.

Downloading from YouTube, even only for analysis, is a grey area under YouTube's terms. beatbox keeps it to a temporary download that's deleted once measured.

## Requirements

| Requirement | Why |
|---|---|
| **macOS** or **Linux** | Developed on macOS (Apple Silicon); nothing in it is Mac-only. |
| **[Homebrew](https://brew.sh)** | Installs the command-line tools below. |
| **ffmpeg** | Converts audio, encodes the MP3 and builds the upload video. |
| **yt-dlp** | Downloads the reference audio from YouTube. |
| **[uv](https://docs.astral.sh/uv/)** | Creates the Python environment. It downloads Python 3.12 for you. |
| **Python 3.12** | The audio libraries (librosa, pedalboard) are pinned to it. |
| **[Claude Code](https://docs.claude.com/en/docs/claude-code/overview)** | Runs the `/beat` skill, which plans the set and writes each track. |
| **A Claude account** | A Claude Pro or Max plan, or an Anthropic API key, to sign in to Claude Code. |
| **Internet access** | Only to download the reference from YouTube. Rendering is fully offline. |

No other API keys, paid services or plugins are needed. Every sound is synthesised locally.

## Setup

**1. Install the tools**

```bash
brew install ffmpeg yt-dlp uv
```

On Linux, use `sudo apt install ffmpeg` and `pipx install yt-dlp`, then install uv with `curl -LsSf https://astral.sh/uv/install.sh | sh`.

**2. Get the code and the Python environment**

```bash
git clone https://github.com/bambi321/beatbox.git
cd beatbox
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e .
```

**3. Check it works** by rendering the demo track. This needs no internet and no Claude:

```bash
.venv/bin/python examples/demo/track.py
open examples/demo/track.mp3
```

**4. Install Claude Code and sign in**

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude        # first run asks you to sign in
```

## Your channel's loop

The upload video is built from a short, seamless animation of your own, saved as `brand/disco-loop.mp4` (1920×1080). Each set gets a recoloured copy whose colours suit its name, such as blues for "Night Drift" or embers for "Heatwave". `brand/README.md` describes the channel's look, and `beatbox/loop.py` holds the palettes. `brand/` is git-ignored, so your branding stays on your machine.

`beatbox/loop.py` is tuned to the Beatbox Bunker disco loop: its colour families and its 180 BPM floor pulse. A different loop needs its own colour families and pulse set there.

## Making your first set

Start Claude Code **from the repo folder**, so it picks up the `/beat` skill and the project rules in `CLAUDE.md`:

```bash
cd beatbox
claude
```

Then give it a YouTube link to a track or mix whose feel you like:

```
/beat https://www.youtube.com/watch?v=...
```

It plans the set, writes and renders every track, mixes them, and builds the video. Expect it to take a while, as it composes 11–15 tracks. It ends with the paths to `mix.mp4`, `thumbnail.png` and `meta.md` in `sets/<name>/`. Listen before you post: Claude checks the mix by measurement but can't hear it. `--tracks N` sets the number of tracks; otherwise it picks enough for 50–60 minutes.

The skill pre-approves the commands it runs. Claude Code may still ask permission for anything else.

**Changing a track:** ask Claude ("make the bass deeper in track 3", "give the opener a softer start"), or edit `tracks/<title>/track.py` yourself, re-run it, then remix and rebuild the video:

```bash
.venv/bin/python tracks/<title>/track.py
.venv/bin/python -m beatbox.mix render sets/<name> tracks/<1> ... tracks/<N>
.venv/bin/python -m beatbox.mix video sets/<name>
```

**Same link again:** running `/beat` on it makes a new, different set. It never overwrites earlier tracks or sets.

**Everything in `tracks/` and `sets/` stays on your machine.** Both are git-ignored, so your references and renders are never pushed.

## Running the steps by hand

The `/beat` skill does all of this. Each step also works on its own:

```bash
.venv/bin/python -m beatbox.fetch "<youtube-url>"                                       # → tracks/.wip-<id>/style.json
.venv/bin/python -m beatbox.mix new "Night Drift" --from tracks/.wip-<id> --count 15   # → sets/night-drift/ + 15 work folders
.venv/bin/python tracks/.wip-<id>-01/track.py                                           # → track.wav, track.mp3, render.json
.venv/bin/python -m beatbox.check tracks/.wip-<id>-01                                   # → reference vs new track report
.venv/bin/python -m beatbox.rename tracks/.wip-<id>-01 "Harbour Lights"                 # → tracks/harbour-lights/
.venv/bin/python -m beatbox.mix render sets/night-drift tracks/<1> ... tracks/<15>      # → mix.wav, mix.mp3, tracklist.md (fades in 4 s, out 15 s)
.venv/bin/python -m beatbox.loop brand/disco-loop.mp4 sets/night-drift/loop.mp4 --palette night --bpm 174
.venv/bin/python -m beatbox.mix video sets/night-drift                                  # → mix.mp4 + thumbnail.png
```

To make a single track with no reference at all, copy `examples/demo/track.py` into a new folder under `tracks/` and edit it. `docs/engine.md` is the full engine reference.

## Troubleshooting

| Problem | Fix |
|---|---|
| The download fails with "Sign in to confirm" or "HTTP Error 403" | YouTube changed something. Update the downloader with `brew upgrade yt-dlp`. |
| `/beat` isn't recognised | Start `claude` from inside the `beatbox` folder. |
| `No module named beatbox` | Use `.venv/bin/python`, not your system Python, and run the setup step 2 install again. |
| `loop.mp4 not found` when building the video | Make the set's loop first with `beatbox.loop`, and check `brand/disco-loop.mp4` exists. |

## Layout

```
beatbox/
  engine.py      synth engine: drums, bass, keys, fx, mix, sidechain, master
  analysis.py    style measurement (aggregate numbers only)
  fetch.py       download → analyse → delete
  rename.py      names a finished track's folder after its title
  check.py       new track vs reference report
  mix.py         opens a set, DJ-mixes its tracks, builds the upload video and thumbnail
  loop.py        recolours the channel's video loop to suit a set and times it to its tempo
docs/engine.md   engine reference for writing tracks
examples/demo/   a demo track script, and the layout new tracks follow
tracks/<name>/   one folder per track, named after its title (git-ignored, stays local)
sets/<name>/     one folder per DJ set (git-ignored, stays local)
brand/           your channel's logo, banner and video loop, with a README on the look (git-ignored)
.claude/skills/beat/SKILL.md   the /beat pipeline: plan, compose, mix, animate
.claude/skills/beat/genres/     one playbook per genre: drums, bass, chords, arrangement, mix
```

## Limits

- **It sounds synthesised, not like a studio release.** Think clean background music in the reference's genre. Better samples or a real synth engine, such as SuperCollider, would be the next step up.
- **Claude can't hear the result.** Quality control is by measurement: loudness, peaks, spectrum balance against the reference, energy per 8 bars and a spectrogram. Listen before posting.
- **Genre detection is a best guess.** It reads the drum pattern (kick on every beat, snare every 2 or 4 beats) and the tempo, and uses a genre named in the reference's title or tags when the tempo fits. Genres outside the six it knows get the nearest one. It names the genre it chose, and why, at the end of each run.
- **Key detection can be off.** It sometimes reports the relative major or minor (F minor ↔ Ab major), which is musically the same set of notes.
