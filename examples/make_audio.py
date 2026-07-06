#!/usr/bin/env python3
"""Sound design for the three 14s shorts — every motion event gets a sound.
Usage: python3 make_audio.py <court|desk|museum2>
Writes <example-dir>/audio.wav
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "burton-motion-videos", "scripts"))
from sfx_kit import Mix, whoosh, pop, thunk, tick, riser, buzz_bed

HERE = os.path.dirname(os.path.abspath(__file__))
BUZZ = os.path.join(HERE, "..", "burton-motion-videos", "assets", "burt-wing-buzz.wav")

def shared_tail(m):
    """Lesson + CTA events shared by all three (same timing skeleton)."""
    m.add(whoosh(0.6, 0.4), at=7.0)                 # furniture departs
    m.add(riser(0.9, 0.35), at=7.15)                # travel morph, peak at landing
    m.add(pop(210, 0.45), at=8.0)                   # mini lands (low pop)
    m.add(tick(), at=8.05)                          # headline
    m.add(tick(), at=8.45)                          # premise
    m.add(tick(0.18), at=8.85)                      # arrow
    m.add(pop(520, 0.5), at=9.32)                   # the red slash
    m.add(tick(), at=9.45)                          # THE LEAP label
    m.add(tick(0.16), at=9.65)                      # ghost line
    m.add(tick(), at=10.25)                         # takeaway
    m.add(whoosh(1.7, 0.62, soft=0.08), at=11.45)   # the big scene slide
    m.add(thunk(0.5), at=12.88)                     # settle
    m.add(tick(), at=13.05)                         # CTA
    m.add(tick(0.18), at=13.9)                      # loop headline

def claim_events(m):
    m.add(whoosh(0.4, 0.4), at=2.32)                # card slides in
    m.add(tick(), at=2.55)
    m.add(whoosh(0.4, 0.35), at=5.08)               # card exits

def court():
    m = Mix(14.0)
    m.add(whoosh(0.6, 0.5), at=0.02)                # wall drops
    m.add(whoosh(0.5, 0.42), at=0.14)               # floor rises
    m.add(tick(), at=0.12)                          # headline
    m.add(whoosh(0.5, 0.4), at=0.52)                # bench rises
    m.add(pop(340, 0.4), at=0.82)                   # flag pops
    m.add(pop(390, 0.35), at=0.88)                  # lamp 1
    m.add(pop(460, 0.35), at=1.0)                   # lamp 2
    m.add(whoosh(0.4, 0.35), at=0.86)               # pedestal
    m.add(thunk(0.75), at=1.4)                      # the tub lands
    m.add(pop(500, 0.4), at=1.42)                   # gavel pops on
    m.add(pop(300, 0.35), at=1.52)                  # rail post 1
    m.add(pop(360, 0.35), at=1.62)                  # rail post 2
    m.add(whoosh(0.45, 0.3, soft=0.14), at=1.6)     # rail draws
    m.add(whoosh(0.5, 0.25, soft=0.06), at=1.7)     # spotlight bloom
    claim_events(m)
    # the two gavel bangs
    m.add(thunk(0.95), at=5.6)
    m.add(thunk(0.85), at=6.1)
    m.add(tick(), at=5.72)                          # OBJECTION
    shared_tail(m)
    m.add(buzz_bed(BUZZ, 12.5, settle_after=10.8), at=1.5)
    return m

def desk():
    m = Mix(14.0)
    m.add(whoosh(0.6, 0.5), at=0.02)
    m.add(whoosh(0.5, 0.42), at=0.14)
    m.add(tick(), at=0.12)
    m.add(pop(360, 0.4), at=0.78)                   # window pops
    m.add(pop(420, 0.38), at=0.92)                  # poster pops
    m.add(pop(470, 0.32), at=1.02)                  # lamp
    m.add(whoosh(0.5, 0.4), at=0.85)                # desk rises
    m.add(pop(320, 0.42), at=1.32)                  # sleeper pops in
    m.add(pop(300, 0.3), at=1.3)                    # book 1
    m.add(pop(380, 0.3), at=1.42)                   # book 2
    m.add(pop(460, 0.3), at=1.54)                   # book 3
    m.add(pop(430, 0.28), at=1.5)                   # mug
    m.add(thunk(0.55), at=1.72)                     # clock lands
    claim_events(m)
    # THE ALARM: fast tick train + rattle thunks, dying out
    t = 5.5
    n = 0
    while t < 6.6:
        m.add(tick(0.34 * max(0.3, 1 - (t - 5.5))), at=t)
        if n % 3 == 0:
            m.add(pop(520, 0.3 * max(0.3, 1 - (t - 5.5))), at=t)
        t += 0.09
        n += 1
    m.add(pop(260, 0.5), at=5.95)                   # sleeper springs up
    m.add(tick(), at=5.72)                          # WAKE UP
    shared_tail(m)
    m.add(buzz_bed(BUZZ, 12.5, settle_after=10.8), at=1.5)
    return m

def museum2():
    m = Mix(14.0)
    m.add(whoosh(0.6, 0.5), at=0.02)
    m.add(whoosh(0.5, 0.42), at=0.14)
    m.add(tick(), at=0.12)
    m.add(pop(340, 0.38), at=0.78)                  # painting 1
    m.add(pop(410, 0.38), at=0.93)                  # painting 2
    m.add(pop(470, 0.32), at=1.05)                  # lamps
    m.add(whoosh(0.4, 0.35), at=0.86)               # pedestal
    m.add(thunk(0.75), at=1.4)                      # urn lands
    m.add(pop(300, 0.35), at=1.52)                  # rope post 1
    m.add(pop(360, 0.35), at=1.62)                  # rope post 2
    m.add(whoosh(0.45, 0.3, soft=0.14), at=1.6)     # rope draws
    m.add(whoosh(0.5, 0.25, soft=0.06), at=1.7)     # spotlight
    claim_events(m)
    m.add(thunk(0.7), at=5.55)                      # the palette-flip jolt / urn wobble
    m.add(tick(), at=5.72)                          # SOMETHING'S WRONG
    shared_tail(m)
    m.add(buzz_bed(BUZZ, 12.5, settle_after=10.8), at=1.5)
    return m

def _seg_events(m, S, interrupt):
    """One compressed segment's sounds; S = schedule start (absolute)."""
    m.add(tick(), at=S + 0.1)                       # hook headline
    m.add(whoosh(0.4, 0.4), at=S + 1.12)            # card in
    m.add(tick(), at=S + 1.35)
    m.add(whoosh(0.4, 0.35), at=S + 4.08)           # card out
    if interrupt == "museum":
        m.add(thunk(0.7), at=S + 4.55)
    elif interrupt == "court":
        m.add(thunk(0.95), at=S + 4.6)
        m.add(thunk(0.85), at=S + 5.1)
    else:  # desk alarm
        t = S + 4.5
        n = 0
        while t < S + 5.6:
            m.add(tick(0.34 * max(0.3, 1 - (t - S - 4.5))), at=t)
            if n % 3 == 0:
                m.add(pop(520, 0.3 * max(0.3, 1 - (t - S - 4.5))), at=t)
            t += 0.09
            n += 1
        m.add(pop(260, 0.5), at=S + 4.95)           # sleeper springs up
    m.add(tick(), at=S + 4.66)                      # interrupt headline
    m.add(whoosh(0.6, 0.4), at=S + 6.02)            # departure
    m.add(riser(0.9, 0.35), at=S + 6.15)            # travel morph
    m.add(pop(210, 0.45), at=S + 7.0)               # mini lands
    m.add(tick(), at=S + 7.05)                      # Attack the leap.
    m.add(tick(), at=S + 7.45)                      # premise
    m.add(tick(0.18), at=S + 7.85)                  # arrow
    m.add(pop(520, 0.5), at=S + 8.32)               # slash
    m.add(tick(), at=S + 8.45)                      # label
    m.add(tick(0.16), at=S + 8.65)                  # ghost
    m.add(tick(), at=S + 9.15)                      # takeaway

def long():
    m = Mix(55.0)
    m.add(tick(), at=0.15)                          # title line
    m.add(tick(0.18), at=0.6)                       # subtitle
    # museum assembly (starts 1.6)
    m.add(whoosh(0.6, 0.5), at=1.62)
    m.add(whoosh(0.5, 0.42), at=1.74)
    m.add(pop(340, 0.38), at=2.42)
    m.add(pop(410, 0.38), at=2.56)
    m.add(pop(470, 0.32), at=2.66)
    m.add(whoosh(0.4, 0.35), at=2.48)
    m.add(thunk(0.75), at=3.02)                     # urn lands
    m.add(pop(300, 0.32), at=3.12)
    m.add(pop(360, 0.32), at=3.22)
    m.add(whoosh(0.45, 0.3, soft=0.14), at=3.2)     # rope
    m.add(whoosh(0.5, 0.25, soft=0.06), at=3.3)     # spotlight
    _seg_events(m, 3.6, "museum")
    for t0 in (14.0, 25.9, 37.8):                   # the three world-slides
        m.add(whoosh(1.7, 0.62, soft=0.08), at=t0 - 0.05)
        m.add(thunk(0.5), at=t0 + 1.42)
    _seg_events(m, 15.5, "court")
    _seg_events(m, 27.4, "desk")
    # finale (39.3)
    m.add(tick(), at=39.75)                         # headline
    m.add(tick(), at=40.3)                          # takeaway 1
    m.add(tick(), at=41.1)                          # takeaway 2
    m.add(tick(), at=41.9)                          # takeaway 3
    m.add(tick(0.2), at=43.6)                       # arrow draws
    m.add(pop(520, 0.55), at=44.62)                 # THE red slash
    m.add(tick(), at=44.95)                         # label
    m.add(tick(), at=45.5)                          # headline swap
    m.add(tick(), at=48.6)                          # CTA
    m.add(whoosh(0.7, 0.35), at=52.2)               # Burt exits
    m.add(tick(), at=53.5)                          # title returns
    m.add(buzz_bed(BUZZ, 52.4, settle_after=47.5), at=0.6)
    return m

DIRS = {"court": "court-vs-jennifer", "desk": "desk-six-hours", "museum2": "museum-after-not-because",
        "long": "three-bad-arguments"}

if __name__ == "__main__":
    which = sys.argv[1]
    m = {"court": court, "desk": desk, "museum2": museum2, "long": long}[which]()
    out = os.path.join(HERE, DIRS[which], "audio.wav")
    m.write(out)
    print("wrote", out)
