# Asset design — characters, props, and type

## Why the workflow is shaped this way
Design mistakes discovered at the animation stage cost 10× to fix. So assets move
through cheap disposable stages: variant lineup → pick → full rig sheet → sign-off.
Never skip to "final" art.

## Character workflow

1. **Variant lineup.** 3 distinct style directions of the same character on one sheet,
   each in its own labeled panel. Vary the axes that matter (roundness, geometry,
   props/personality), keep the brand constants (palette, glasses, blush). Present, let
   the user pick. This converts vague feedback ("cuter, softer") into a concrete choice.
2. **Full sheet on ONE rig.** Winner gets: 3+ expressions (top row) and 4+ poses
   (bottom row). Build as shared symbols (`<defs>`: body, wings, antennae, lenses,
   glasses frames, blush) + swappable face/arm layers. If each pose is a fresh drawing,
   animation becomes redrawing; if it's layer swaps on one body, animation is transforms.
3. **Sign-off**, then motion library (see motion-language.md).

## Rig construction rules

- Layer order for glasses characters: lens fills → eyes → glasses frames. (Lens fill
  drawn after eyes = washed-out eyes. Real bug, twice.)
- Keep expression state swappable: default antennae vs sprung antennae, deadpan /
  shocked / smug / happy faces, arm sets (idle, point, facepalm, up). Encode as named
  variants in code (see `burt()` in scripts/museum_scene.py).
- Mirroring: `scale(-1,1)` on the whole character is safe for text-free rigs; use it to
  flip pointing direction instead of drawing a second arm set.
- Wings/limbs that will animate take an angle/param in the generator function, not baked
  transforms.

## The cute-soft style (Burt's approved look)

- Flat matte fills. No gradients, no specular shine anywhere on the character. Depth
  comes from: one darker tone per material, blush, and soft opacity shadows.
- Round everything: fully-rounded stripe ends (`rx` = half height), bobble antennae,
  stubby limbs, oversized head-to-body ratio.
- Face formula: oversized squircle glasses (thin navy frames), dark bean eyes with a
  white sparkle (2 sparkles = extra cute), blush circles at 50% opacity, small warm
  mouth, thin `#E8B96F` brows. Brow angle alone carries most emotion.
- Rejected (v1 mistakes): gradient-shaded body, bold sharp stripes, glossy highlights,
  spiky stinger emphasis. "Shiny and sharp" is the anti-style.

## Scene assets

- Build scenes as layered Python functions: `bg_layer` (wall, arches, lamps, haze
  bands), `spotlight`, `mid_layer` (pedestal/prop split into separately animatable
  pieces), `fg_layer` (rope, vignette). Layers exist so parallax and per-object
  animation are free later.
- Glow blooms on every light source (flat circle + big low-opacity circle).
- 3–5 depth cues per scene minimum: haze bands, occlusion shadows under objects,
  fg elements that can lag in parallax.

## Typography standards (the "tasteful text" rules)

Born from the user rejecting a floating diagram card. When showing a lot of text:

- Write text into the world (on the wall, a plaque, a book page) rather than floating
  UI cards over the scene.
- Hierarchy per frame: ONE headline (big serif, its own clear zone), body lines
  (~62px at 1080w), small labels in letterspaced caps (~30px, `letter-spacing="6-7"`),
  optional one-line italic takeaway in accent gold. Nothing else.
- Left-align anything longer than a few words; center only short headlines.
- One accent color per frame. Red = one mark only (the slash), muted `#CC6B52`.
  The takeaway line is accent gold, not red.
- Ghost de-emphasized content at ~40% opacity instead of adding more words.
- Fewer words on screen; the VO carries explanation. Four words ("might is not must.")
  beat a sentence.
- Labels above quotes: small letterspaced caps ("THE MUSEUM'S CLAIM") make cards feel
  like museum didactics instead of slides.
