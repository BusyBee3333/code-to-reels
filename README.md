# code-to-reels

**An [Agent Skill](https://code.claude.com/docs/en/skills) that produces broadcast-style, 9:16 animated explainer shorts — entirely in code.** No After Effects, no browser, no headless Chromium. Just Python → SVG → [cairosvg](https://cairosvg.org/) → ffmpeg, with synthesized sound design.

Give it to Claude Code (or any agent that supports Skills) and it knows how to design a mascot, board out a 5-beat script, choreograph Kurzgesagt-style transitions, render 420 deterministic frames, and mix the SFX bed — following a workflow with human approval gates so rework happens at the cheap stages, not after animation.

The skill was **learned by actually building and shipping these videos** with a brand owner. Every "Do / Don't" in it is a real defect that was found and fixed. Here's an example it produced:

▶️ **[`examples/museum-spot-the-flaw/museum-spot-the-flaw.mp4`](examples/museum-spot-the-flaw/museum-spot-the-flaw.mp4)** — _14 seconds · 30fps · 1080×1920 · one Python file + a reusable scene generator._

![Beat boards for the museum short](examples/museum-spot-the-flaw/beat-boards.png)

> _The five approval stills (one per beat) the skill boards out before animating anything._

---

## Why this exists

Making a polished short-form explainer usually means a motion designer, a timeline editor, and hours of manual keyframing. This skill collapses that into a **deterministic code pipeline an agent can drive end to end**:

- **Everything is a function of `t`.** The same Python code that draws your approval stills *is* the animation engine — you never maintain two drawings of the same thing.
- **No runtime surprises.** Pure `cairosvg` + `ffmpeg`. A 300-frame test renders in ~11 seconds. The skill explicitly documents abandoning an HTML/browser pipeline that cost hours of ARM64 pain.
- **Sound is code too.** [`sfx_kit.py`](burton-motion-videos/scripts/sfx_kit.py) synthesizes whooshes, pops, thunks, risers and a mascot wing-buzz — every motion event gets a sound.
- **Opinionated on taste.** Palette journeys, typography rules, one-red-mark-per-frame, "write the argument into the scene instead of floating a PowerPoint card" — the aesthetic guardrails are baked in.

It ships with a worked, reproducible example (a museum "Spot the Flaw" logic short) so an agent can see the whole thing end to end.

---

## What's in the box

```
burton-motion-videos/          ← the Agent Skill (drop into ~/.claude/skills/)
├── SKILL.md                   ← the workflow: brand system, 5-beat structure, staged gates, Do/Don'ts
├── references/
│   ├── asset-design.md        ← character rig construction, cute-style rules, typography standards
│   ├── motion-language.md     ← easing library, entrance/morph/slide recipes, mascot acting rules
│   └── render-pipeline.md     ← exact cairosvg/ffmpeg commands, perf numbers, sound mix levels
├── scripts/
│   ├── museum_scene.py        ← reference scene generator + mascot rig-as-code (copy its architecture)
│   ├── transitions_test.py    ← the animation-engine pattern: assembly, morph, scene-slide
│   └── sfx_kit.py             ← sound synthesis kit + mixdown helper
└── assets/
    ├── burt-character-sheet-v2.svg   ← canonical mascot (expressions + poses on one rig)
    ├── burt-motion-library.svg       ← his 6 motions as a live CSS demo (browser preview)
    └── burt-wing-buzz.wav            ← the buzz loop

examples/museum-spot-the-flaw/ ← a complete, reproducible video
dist/burton-motion-videos.skill ← zipped skill for one-click upload to claude.ai
```

---

## Install

### Claude Code (or any local agent with Skills)

```bash
git clone https://github.com/USER/code-to-reels.git
cp -R code-to-reels/burton-motion-videos ~/.claude/skills/
```

Then just ask: *"make a Burton-method short about X"* — the skill auto-triggers. It also fires on partial tasks: "design a new character pose", "add a transition", "re-render the desk one".

### claude.ai (web / desktop)

Upload [`dist/burton-motion-videos.skill`](dist/burton-motion-videos.skill) in **Settings → Capabilities → Skills**.

### Dependencies for rendering

```bash
pip install cairosvg numpy      # add --break-system-packages in a sandbox

# cairosvg needs the native cairo library + ffmpeg on PATH:
#   macOS:  brew install cairo ffmpeg
#   Debian: apt install libcairo2 ffmpeg
```

---

## The pipeline at a glance

The skill runs a **5-beat, 14-second structure** through **staged gates** (each stage is cheaper to fix than the next, so nothing advances without sign-off):

| Beat | Time | What happens |
|------|------|--------------|
| **HOOK** | 0–2s | Question on frame one (works as a thumbnail); mascot flies in via self-assembling scene |
| **CLAIM** | 2–5.5s | The flawed argument, presented straight |
| **INTERRUPT** | 5.5–7s | Full palette flip + physical scene reaction — the retention spike |
| **LESSON** | 7–11.5s | Argument written into the scene; the logical leap marked once in red |
| **CTA** | 11.5–14s | Comment bait; final frame pixel-matches frame one (invisible loop) |

**Stages:** Prereqs → Assets (variant lineup → pick → full rig sheet) → Beat boards (5 stills) → Motion (keyframe strip) → Render + sound → Data loop (target the retention drop-off in the next cut). Full detail in [`SKILL.md`](burton-motion-videos/SKILL.md).

---

## Adapt it to your own brand

The skill is written around one house style ("Burton Method" / Burt the bee), but it's really a **reusable method**. To reskin:

1. Swap the palette + mascot in [`museum_scene.py`](burton-motion-videos/scripts/museum_scene.py) (`PAL` and `burt()`).
2. Keep the architecture: every scene element is a function taking palette/params and a time `t`.
3. Keep the gates and QA passes — they're what make agent-driven video not look like agent-driven video.

The three reference docs are largely brand-agnostic craft (easing, morph recipe, typography, mix levels) and transfer directly.

## License

MIT — see [LICENSE](LICENSE). The mascot artwork ("Burt") is an example asset; bring your own character for your own brand.
