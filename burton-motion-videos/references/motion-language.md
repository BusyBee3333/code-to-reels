# Motion language — transitions, choreography, acting

The reference implementation is `scripts/transitions_test.py` (user-approved motion
test). Its three moves are the house transition vocabulary.

## Easing library (use these, tuned)

```python
def cl(x): return max(0.0, min(1.0, x))
def seg(t, a, b): return cl((t - a) / (b - a))     # local progress in [a,b]
def oc(x): return 1 - (1 - x) ** 3                  # ease-out cubic: arrivals
def ob(x, s=1.70158): x -= 1; return 1 + (s+1)*x**3 + s*x**2   # overshoot: pops
def io(x): return x * x * (3 - 2 * x)               # smoothstep: fades, palette, slides
```

Arrivals decelerate (`oc`), pops overshoot (`ob`), ambient changes smooth (`io`).
Nothing moves linearly.

## Move 1 — Assembly (a scene builds itself)

Order objects by structural logic (architecture → furniture → props → light →
character → text) and stagger starts by 0.1–0.25s so entrances read as choreography,
not a pile. Approved timings for a ~3.5s assembly:

| t (s)      | object     | motion                                      | sound   |
|------------|------------|---------------------------------------------|---------|
| 0.0–0.8    | wall       | drops from above, `oc`                       | whoosh  |
| 0.2–0.9    | floor      | rises from below, `oc`                       | whoosh  |
| 0.8–1.5    | paintings  | scale-pop about own center, `ob`, staggered  | pops    |
| 1.2–1.8    | lamps      | drop on cords, `ob`, glow fades in           | pops    |
| 1.4–2.0    | pedestal   | rises THROUGH the floor (clip to floor line) | whoosh  |
| 1.8–2.35   | hero prop  | falls with stretch, squash on land           | THUNK   |
| 2.5–2.9    | rope posts | scale-pop, staggered 0.12s                   | pops    |
| 2.7–3.25   | rope       | draws itself (stroke-dasharray offset)       | zip     |
| 2.8–3.4    | spotlight  | sweeps on (rotate −14°→0 about source) + fade| bloom   |
| 3.0–3.9    | Burt       | flies in, decelerating arc                   | buzz on |
| 3.3–3.8    | headline   | fades in with −50px settle                   | tick    |

Squash & stretch numbers that read well: stretch 1.25× tall while falling; on landing
scaleX 1+0.18·sin(π·p), scaleY 1−0.22·sin(π·p) over ~0.3s.

The pedestal-through-floor trick: clip the rising object to everything above the floor
line so it emerges rather than overlaps.

## Move 2 — Morph (an object becomes the next idea)

The approved recipe (urn → the leap arrow), generalizes to any A→B:

1. Departure: everything not involved exits (paintings slide off horizontally + fade,
   lamps rise off, pedestal/rope sink) over ~0.8s while the palette starts lerping.
2. The object lifts off, **flips 180°** mid-air (io over ~0.65s), travels toward B's
   position while scaling toward B's size.
3. Squash into a simple intermediate (a pill) — complex silhouettes can't tween into
   each other, but anything can squash into a pill and a pill can be anything.
4. Crossfade pill → B during the final 0.2s AT SPEED. The eye accepts the swap because
   it happens mid-motion; a static crossfade would look like a dissolve.
5. New text staggers in (0.2s apart per line) only after the morph lands.

Palette lerp helper: interpolate each hex channel; run it over ~1s spanning the morph.

## Move 3 — Scene slide (world changes, character stays)

- Outgoing scene translates down a full screen height (`io`, ~1.6s); incoming scene
  rides in from above, sharing the edge.
- **Parallax inside the incoming scene:** bg at slide position, midground lags ~90px
  behind, foreground lags ~170px, all converging to 0 as the slide completes. The lag
  then "catch-up" is what sells depth.
- **Burt is drawn outside both scene groups**, fixed position, tiny rotation wobble
  (±4°, 0.9s period) — the world moves under him. This is the signature shot.
- Big airy whoosh spanning the whole slide, settle-thunk at the end.

## Burt acting rules

- Wing flutter always: `wing_ang = 13·sin(2π·11·t)` passed to `burt(..., wing_ang=)`.
- Hover bob always: `y += 9·sin(2π·t/2.6)` — pause the bob only during hops/landings.
- Every VO/text beat gets a physical echo: shocked+sprung antennae on the claim,
  facepalm on the interrupt, point (mirror with scale(-1,1) to aim left) on the lesson,
  smug on the CTA. He reacts a beat AFTER the trigger (0.2–0.3s) — reaction, not psychic.
- Blinks land on pauses, never mid-line.
- Position: keep him in the right third, out of text zones; he may cross the frame only
  during entrances/exits.

## Keyframe strip QA (before any full render)

Sample 6–8 defining moments (`frame(t)` at chosen t values), render small, view as a
contact strip. Check: pose readability, text zones, palette state, nothing half-entered
looking broken. Fix at stills speed, then commit to the full render.
