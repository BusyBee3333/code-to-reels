# Render pipeline — frames, sound, assembly

## Why this pipeline
Everything is deterministic Python: SVG strings → cairosvg PNG frames → ffmpeg.
No browsers, no headless Chromium, no CSS animation runtime. The old HTML/browser
pipeline cost hours of ARM64/stub pain and a 45-second render-salvage dance; this one
renders a 300-frame test in ~11 seconds. Never go back.

## Setup

```bash
pip install cairosvg --break-system-packages   # the flag is required in the sandbox
# ffmpeg is preinstalled (verify: which ffmpeg)
```

## Frame generation

- Scene code exposes `frame(t) -> svg_string`. The scene generator used for approval
  stills IS the animation engine — same functions, `t` parameter. Never maintain two
  drawings of the same thing.
- Render pattern (see scripts/transitions_test.py `__main__`):

```python
cairosvg.svg2png(bytestring=svg.encode(), write_to=f"frames/f{i:04d}.png", output_width=540)
```

- Performance measured: ~36ms/frame at 540px width, roughly 4× that at 1080px.
  Time 10 frames first, then chunk so each shell call stays under the 45s timeout:
  `python3 engine.py 0 150`, `python3 engine.py 150 300`, ...
- Resolution policy: motion tests at 540×960 (fast review), final deliverables at
  1080×1920.

## Sound design

Use `scripts/sfx_kit.py` (whoosh, pop, thunk, tick, riser, buzz-loop, add/mix helpers).
Principles:

- Every motion event gets a sound; nothing moves silently. Map: entrances→whoosh,
  pops→pop (vary pitch 300–520Hz so they don't machine-gun), heavy landing→thunk,
  text-in→tick, morph→riser peaking at the crossfade + low pop on the squash,
  scene slide→the longest loudest whoosh, settle→soft thunk.
- Burt's wing buzz (`assets/burt-wing-buzz.wav`) loops from his entrance at ~0.30 gain,
  ducking to ~0.12 once he's settled. It sits UNDER everything.
- Mix: sum events, normalize to 0.82 peak. When VO exists it goes on top and the whole
  SFX bed ducks ~6dB under speech.
- Keep SFX soft/lowpassed — the brand is dry tutor, not action movie.

## Assembly

```bash
ffmpeg -y -framerate 30 -i frames/f%04d.png -i audio.wav \
  -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -shortest out.mp4
```

- `-crf 18` for final deliverables, `20` for tests. `yuv420p` is required for phone
  players.
- 14s final = 420 frames. Chunk renders accordingly.

## cairosvg quirks (encoded scars)

- `tspan` inside `text-anchor="middle"` text mis-measures → overlapping words. Don't
  use tspan for emphasis; restructure instead.
- `letter-spacing` attribute works; use it for label caps.
- CSS `@keyframes` in SVGs are ignored by cairosvg (fine — animation comes from Python
  `t`, not CSS; CSS-animated SVGs like the motion library are browser-preview assets).
- Fonts: Georgia serif falls back to a compatible serif in the sandbox; metrics are
  close enough that approved stills match rendered frames.

## VO integration (when the recording arrives)

1. Split the recording at silences into numbered lines (ffmpeg silencedetect).
2. Place lines at their beat timestamps; nudge scene beats ±0.2s to meet the voice
   rather than stretching audio.
3. Duck SFX bed under each line; Burt's reaction lands 0.2–0.3s after the line's
   operative word.
