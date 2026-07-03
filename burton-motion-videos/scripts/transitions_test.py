#!/usr/bin/env python3
"""Motion test: the three transition moves for Burton videos.
  A (0-4.3s)  ASSEMBLY  — the museum builds itself, object by object
  B (4.3-7.0) MORPH     — urn flips upside down, warps into the lesson's arrow
  C (7.0-10s) SLIDE     — lesson slides out, museum rides back in under a fixed Burt
Usage: python3 transitions_test.py <start_frame> <end_frame>
"""
import sys, math
import museum_scene as ms

W, H, FPS, DUR = 1080, 1920, 30, 10.0

# ---------- easing ----------
def cl(x): return max(0.0, min(1.0, x))
def seg(t, a, b): return cl((t - a) / (b - a))
def oc(x): return 1 - (1 - x) ** 3                       # ease-out cubic
def ob(x, s=1.70158): x -= 1; return 1 + (s + 1) * x**3 + s * x**2   # overshoot
def io(x): return x * x * (3 - 2 * x)                    # smoothstep

def lerp(a, b, x): return a + (b - a) * x
def lerp_hex(h1, h2, x):
    c1 = [int(h1[i:i+2], 16) for i in (1, 3, 5)]
    c2 = [int(h2[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(round(lerp(a, b, x)) for a, b in zip(c1, c2))
def lerp_pal(p1, p2, x):
    return {k: lerp_hex(p1[k], p2[k], x) for k in p1}

WARM, LESSON = ms.PAL["warm"], ms.PAL["lesson"]

# ---------- assembled museum scene with per-object entrance progress ----------
def museum(p, t0, t, burt_xy=None, headline_a=0.0, parallax=(0, 0, 0)):
    """t0 = assembly start time. parallax = extra y offsets (bg, mid, fg)."""
    dbg, dmid, dfg = parallax
    s = ""
    # wall drops in / floor rises
    wp, fp = oc(seg(t, t0, t0 + 0.8)), oc(seg(t, t0 + 0.2, t0 + 0.9))
    s += f'<g transform="translate(0,{(-1450*(1-wp))+dbg:.1f})"><rect width="{W}" height="1450" fill="{p["wall"]}"/>'
    s += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/><rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
    # paintings pop (staggered, overshoot)
    for i, (cx, pw) in enumerate(((190, 200), (890, 200))):
        pp = ob(seg(t, t0 + 0.8 + i * 0.2, t0 + 1.3 + i * 0.2))
        if pp > 0:
            x0 = cx - pw // 2
            s += (f'<g transform="translate({cx},810) scale({pp:.3f}) translate({-cx},-810)">'
                  f'<path d="M {x0},980 L {x0},640 A {pw//2},{pw//2} 0 0 1 {x0+pw},640 L {x0+pw},980 Z" '
                  f'fill="{p["wall2"]}" stroke="{p["haze"]}" stroke-width="6"/>'
                  f'<circle cx="{cx}" cy="720" r="44" fill="{p["haze"]}" opacity="0.8"/>'
                  f'<rect x="{x0+34}" y="800" width="{pw-68}" height="110" rx="8" fill="{p["haze"]}" opacity="0.55"/></g>')
    # lamps drop on cords
    lp = ob(seg(t, t0 + 1.2, t0 + 1.8))
    if lp > 0:
        for lx in (330, 750):
            ly = -520 * (1 - lp)
            s += (f'<g transform="translate(0,{ly:.1f})">'
                  f'<line x1="{lx}" y1="100" x2="{lx}" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
                  f'<circle cx="{lx}" cy="440" r="26" fill="{p["accent"]}"/>'
                  f'<circle cx="{lx}" cy="440" r="70" fill="{p["accent"]}" opacity="{0.12*lp:.3f}"/></g>')
    s += '</g>'
    s += f'<g transform="translate(0,{(H*(1-fp))+dbg:.1f})"><rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/></g>'
    # spotlight sweeps on
    sp = io(seg(t, t0 + 2.8, t0 + 3.4))
    if sp > 0:
        s += (f'<g transform="rotate({-14*(1-sp):.2f} 540 60)" opacity="{sp:.3f}">'
              f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{p["spot"]}" opacity="0.16"/>'
              f'<ellipse cx="540" cy="1470" rx="330" ry="56" fill="{p["spot"]}" opacity="0.22"/></g>')
    # pedestal rises out of the floor (clip to above-floor so it emerges)
    pp = oc(seg(t, t0 + 1.4, t0 + 2.0))
    shp = seg(t, t0 + 1.8, t0 + 2.3)
    mid = f'<g transform="translate(0,{dmid})">'
    if shp > 0:
        mid += f'<ellipse cx="540" cy="1462" rx="240" ry="34" fill="#000000" opacity="{0.25*shp:.3f}"/>'
    if pp > 0:
        mid += (f'<clipPath id="floorclip"><rect x="0" y="0" width="{W}" height="1475"/></clipPath>'
                f'<g clip-path="url(#floorclip)"><g transform="translate(0,{380*(1-pp):.1f})">{ms.pedestal_shape()}</g></g>')
    # urn drops in with squash-and-stretch landing
    up = seg(t, t0 + 1.8, t0 + 2.35)
    if up > 0:
        uy = -900 * (1 - oc(up))
        land = seg(t, t0 + 2.3, t0 + 2.6)
        sy = 1 - 0.22 * math.sin(math.pi * land)
        sx = 1 + 0.18 * math.sin(math.pi * land)
        stretch = 1 + 0.25 * (1 - up) if up < 1 else 1.0   # stretched while falling
        mid += (f'<g transform="translate(540,{1060+uy:.1f}) scale({sx:.3f},{sy*stretch:.3f}) translate(-540,-1060)">'
                f'{ms.urn_shape()}</g>')
    mid += '</g>'
    s += mid
    # rope: posts pop, rope draws itself
    fg = f'<g transform="translate(0,{dfg})">'
    for i, px_ in enumerate((140, 940)):
        pp2 = ob(seg(t, t0 + 2.5 + i * 0.12, t0 + 2.85 + i * 0.12))
        if pp2 > 0:
            fg += (f'<g transform="translate({px_},1806) scale({pp2:.3f}) translate({-px_},-1806)">'
                   f'<rect x="{px_-10}" y="1560" width="20" height="240" fill="{ms.BRASS}"/>'
                   f'<circle cx="{px_}" cy="1548" r="22" fill="{ms.BRASS}"/>'
                   f'<ellipse cx="{px_}" cy="1806" rx="42" ry="12" fill="{ms.BRASS}"/></g>')
    rp = io(seg(t, t0 + 2.7, t0 + 3.25))
    if rp > 0:
        L = 900
        fg += (f'<path d="M 150,1590 C 340,1700 740,1700 930,1590" stroke="{ms.ROPE}" stroke-width="26" fill="none" '
               f'stroke-linecap="round" stroke-dasharray="{L}" stroke-dashoffset="{L*(1-rp):.1f}"/>')
        if rp >= 1:
            fg += (f'<path d="M 150,1590 C 340,1700 740,1700 930,1590" stroke="#8A2734" stroke-width="26" fill="none" '
                   f'stroke-linecap="round" stroke-dasharray="4 34" opacity="0.6"/>')
    fg += '</g>'
    s += fg
    # headline
    if headline_a > 0:
        hy = -50 * (1 - headline_a)
        s += (f'<g opacity="{headline_a:.3f}" transform="translate(0,{hy:.1f})">'
              f'<text x="540" y="210" text-anchor="middle" font-size="96" font-weight="bold" fill="{p["text"]}" font-family="Georgia, serif">Can you spot</text>'
              f'<text x="540" y="324" text-anchor="middle" font-size="96" font-weight="bold" fill="{p["text"]}" font-family="Georgia, serif">the flaw?</text></g>')
    return s

# ---------- lesson scene pieces (morph target) ----------
def lesson_text(p, a1, a2, a3, arrow_a):
    s = ""
    if a1 > 0:
        s += f'<text x="230" y="760" font-size="62" fill="{p["text"]}" opacity="{a1:.3f}" font-family="Georgia, serif">The urn is orange.</text>'
    if arrow_a > 0:
        s += (f'<g opacity="{arrow_a:.3f}">'
              f'<line x1="266" y1="808" x2="266" y2="936" stroke="{p["text"]}" stroke-width="7" opacity="0.5"/>'
              f'<path d="M 248,928 L 266,958 L 284,928 Z" fill="{p["text"]}" opacity="0.5"/>'
              f'<line x1="222" y1="922" x2="312" y2="830" stroke="{ms.RED_MUTED}" stroke-width="12" stroke-linecap="round"/>'
              f'<text x="348" y="890" font-size="30" letter-spacing="7" fill="{ms.RED_MUTED}" font-family="Georgia, serif">THE LEAP</text></g>')
    if a2 > 0:
        s += f'<text x="230" y="1046" font-size="62" fill="{p["text"]}" opacity="{0.4*a2:.3f}" font-family="Georgia, serif">…their favorite color.</text>'
    if a3 > 0:
        s += (f'<text x="230" y="1180" font-size="46" font-style="italic" fill="{p["accent"]}" opacity="{a3:.3f}" '
              f'font-family="Georgia, serif">might is not must.</text>')
    return s

def headline_attack(p, a):
    if a <= 0: return ""
    return (f'<text x="540" y="320" text-anchor="middle" font-size="96" font-weight="bold" fill="{p["text"]}" '
            f'opacity="{a:.3f}" font-family="Georgia, serif">Attack the leap.</text>')

# ---------- the full frame ----------
def frame(t):
    body = ""
    burt_pose = ("deadpan", "idle")
    burt_pos = None  # (x, y, rot, mirror)

    if t < 7.0:
        # palette drift warm -> lesson during morph
        mp = io(seg(t, 4.5, 5.5))
        p = lerp_pal(WARM, LESSON, mp)
        hl_in = io(seg(t, 3.3, 3.8)) * (1 - io(seg(t, 4.3, 4.7)))
        # scene furniture fades/departs during morph
        if t < 4.3:
            body += museum(p, 0.0, t, headline_a=hl_in)
        else:
            dp = io(seg(t, 4.3, 5.1))  # departure progress
            # rebuild assembled museum, then slide furniture off
            body += f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
            body += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/><rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
            body += f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
            if dp < 1:
                for i, (cx, pw) in enumerate(((190, 200), (890, 200))):
                    x0, dx = cx - pw // 2, (-420 if cx < 540 else 420) * dp
                    body += (f'<g transform="translate({dx:.1f},0)" opacity="{1-dp:.3f}">'
                             f'<path d="M {x0},980 L {x0},640 A {pw//2},{pw//2} 0 0 1 {x0+pw},640 L {x0+pw},980 Z" fill="{p["wall2"]}" stroke="{p["haze"]}" stroke-width="6"/>'
                             f'<circle cx="{cx}" cy="720" r="44" fill="{p["haze"]}" opacity="0.8"/>'
                             f'<rect x="{x0+34}" y="800" width="{pw-68}" height="110" rx="8" fill="{p["haze"]}" opacity="0.55"/></g>')
                for lx in (330, 750):
                    body += (f'<g transform="translate(0,{-540*dp:.1f})">'
                             f'<line x1="{lx}" y1="100" x2="{lx}" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
                             f'<circle cx="{lx}" cy="440" r="26" fill="{p["accent"]}"/></g>')
                body += (f'<g transform="translate(0,{620*dp:.1f})" opacity="{1-dp:.3f}">'
                         f'<ellipse cx="540" cy="1462" rx="240" ry="34" fill="#000000" opacity="0.25"/>{ms.pedestal_shape()}'
                         f'<path d="M 150,1590 C 340,1700 740,1700 930,1590" stroke="{ms.ROPE}" stroke-width="26" fill="none" stroke-linecap="round"/>'
                         f'<rect x="130" y="1560" width="20" height="240" fill="{ms.BRASS}"/><rect x="930" y="1560" width="20" height="240" fill="{ms.BRASS}"/></g>')
            body += f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{p["spot"]}" opacity="{0.16*(1-0.55*mp):.3f}"/>'
            body += headline_attack(p, io(seg(t, 5.2, 5.7)))
            # ---- THE MORPH: urn lifts, flips 180, squashes, becomes the arrow ----
            mp2 = seg(t, 4.4, 5.5)
            if mp2 < 1:
                lift = oc(seg(t, 4.4, 5.0))
                flip = 180 * io(seg(t, 4.55, 5.2))
                sq = io(seg(t, 5.05, 5.5))
                cx = lerp(540, 266, io(seg(t, 4.7, 5.4)))
                cy = lerp(880, 880, 0.0) - 160 * lift * (1 - 0.4 * sq)
                scale = lerp(1.0, 0.42, io(seg(t, 4.6, 5.4)))
                sxx, syy = scale * (1 + 1.1 * sq * 0.0 + 0.0), scale
                # squash into a vertical pill as it becomes the arrow
                sxx = scale * (1 - 0.72 * sq)
                syy = scale * (1 - 0.30 * sq)
                body += (f'<g opacity="{1 - seg(t, 5.35, 5.55):.3f}" '
                         f'transform="translate({cx:.1f},{cy+160*lift*0:.1f}) rotate({flip:.1f}) scale({sxx:.3f},{syy:.3f}) translate(-540,-880)">'
                         f'{ms.urn_shape()}</g>')
            # lesson text staggers in
            body += lesson_text(p, io(seg(t, 5.5, 5.9)), io(seg(t, 5.7, 6.1)), io(seg(t, 5.9, 6.3)),
                                io(seg(t, 5.35, 5.75)))
        burt_pos = burt_flight(t)
    else:
        # ---- SLIDE: lesson exits down, museum rides in from the top ----
        sp = io(seg(t, 7.0, 8.6))
        p2 = LESSON
        p1 = WARM
        ay = sp * H            # lesson scene offset
        # outgoing lesson scene
        body += f'<g transform="translate(0,{ay:.1f})">'
        body += f'<rect width="{W}" height="1450" fill="{p2["wall"]}"/><rect y="1450" width="{W}" height="{H-1450}" fill="{p2["floor"]}"/>'
        body += f'<rect y="1160" width="{W}" height="14" fill="{p2["wall2"]}"/><rect y="90" width="{W}" height="10" fill="{p2["wall2"]}"/>'
        body += headline_attack(p2, 1.0) + lesson_text(p2, 1, 1, 1, 1)
        body += '</g>'
        # incoming museum, fully assembled, with layer parallax (bg leads, fg trails)
        by = (sp - 1) * H
        lag_mid, lag_fg = 90 * (1 - sp), 170 * (1 - sp)
        body += f'<g transform="translate(0,{by:.1f})">'
        body += museum(p1, -99.0, t, headline_a=io(seg(t, 8.4, 8.9)), parallax=(0, -lag_mid, -lag_fg))
        body += '</g>'
        burt_pos = burt_flight(t)

    # ---- Burt, drawn last, world moves under him during the slide ----
    x, y, rot, face, arms = burt_pos
    mirror = arms == "point_l"
    if mirror:
        arms = "point"
    wang = 13 * math.sin(2 * math.pi * 11 * t)
    clip, bee = ms.burt(face, arms, "mt", wing_ang=wang)
    sx = -1.05 if mirror else 1.05
    body += f'<defs>{clip}</defs><g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sx},1.05)">{bee}</g>'
    return f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'

def burt_flight(t):
    """Burt's position/pose over the whole test."""
    bob = 9 * math.sin(2 * math.pi * (t - 3.8) / 2.6)
    if t < 3.0:
        return (-200, 300, -14, "deadpan", "idle")           # off-screen
    if t < 3.9:
        fp = oc(seg(t, 3.0, 3.9))
        x = lerp(-160, 850, fp); y = lerp(360, 760, fp)
        return (x, y, -14 * (1 - fp) - 8, "deadpan", "idle")
    if t < 4.4:
        return (850, 760 + bob, -8, "deadpan", "idle")
    if t < 5.4:                                              # watches the flip
        return (850, 760 + bob, -8, "shocked", "up")
    if t < 7.0:                                              # points at the leap
        return (850, 900 + bob, -4, "deadpan", "point_l")
    # rides fixed while the world slides
    wob = 4 * math.sin(2 * math.pi * (t - 7.0) / 0.9)
    return (850, 760 + bob, -8 + wob, "smug" if t > 8.8 else "deadpan", "idle")

if __name__ == "__main__":
    import cairosvg
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for i in range(a, b):
        svg = frame(i / FPS)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=f"frames/f{i:04d}.png", output_width=540)
    print(f"rendered {a}..{b-1}")
