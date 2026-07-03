# Example — Museum "Spot the Flaw"

The pilot video the skill was built around. A 14-second logic short: a museum plaque
makes a flawed argument ("*might* is not *must*"), the mascot catches the leap, and the
scene morphs to mark it.

| File | What it is |
|------|-----------|
| `museum-spot-the-flaw.mp4` | The final rendered output (1080×1920, 30fps, 14s) |
| `museum_video.py` | The full production render script — every beat as a function of `t` |
| `beat-boards.png` | The 5 approval stills (one per beat) presented as a contact sheet |
| `keyframe-strip.png` | The keyframe strip sampled before committing to a full render |

## How it was made

This is the worked example of the [`burton-motion-videos`](../../burton-motion-videos)
skill's pipeline. `museum_video.py` imports the skill's reusable scene generator
([`museum_scene.py`](../../burton-motion-videos/scripts/museum_scene.py)) — the same
code that drew the approval stills *is* the animation engine.

## Reproduce the frames

```bash
# from this directory, with the skill's scripts importable
pip install cairosvg numpy            # add --break-system-packages in a sandbox
# cairosvg needs native cairo: macOS `brew install cairo ffmpeg`, Debian `apt install libcairo2 ffmpeg`
cp ../../burton-motion-videos/scripts/museum_scene.py .

mkdir -p vframes
# render in chunks (keeps each call fast; ~36ms/frame at 540px, ~4x at 1080px)
python3 museum_video.py 0 150
python3 museum_video.py 150 300
python3 museum_video.py 300 420

# mux to video (silent). yuv420p is required for phone players.
ffmpeg -y -framerate 30 -i vframes/f%04d.png \
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p out.mp4
```

## Add the sound

`museum_video.py` renders **frames only**. The soundtrack was synthesized separately
with the skill's [`sfx_kit.py`](../../burton-motion-videos/scripts/sfx_kit.py) — every
motion event (whoosh on entrances, thunk on the prop landing, riser through the morph,
the mascot's wing-buzz bed) placed at its beat timestamp, summed and normalized. See
[`render-pipeline.md`](../../burton-motion-videos/references/render-pipeline.md) for the
event→sound map and mix levels, then mux with:

```bash
ffmpeg -y -framerate 30 -i vframes/f%04d.png -i audio.wav \
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -shortest museum-spot-the-flaw.mp4
```
