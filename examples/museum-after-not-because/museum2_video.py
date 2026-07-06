#!/usr/bin/env python3
"""Museum 'Spot the Flaw' — full 14s video at the new standard.
Beats: HOOK(0-2 assembly) CLAIM(2-5.5 card) INTERRUPT(5.5-7 flip+wobble+facepalm)
LESSON(7-11.5 flip-travel morph + wall text) CTA(11.5-14 scene slide, loop ending).
Usage: python3 museum_video.py <start_frame> <end_frame> [width]
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "burton-motion-videos", "scripts"))
import museum_scene as ms

W, H, FPS, DUR = 1080, 1920, 30, 14.0

def cl(x): return max(0.0, min(1.0, x))
def seg(t, a, b): return cl((t - a) / (b - a))
def oc(x): return 1 - (1 - x) ** 3
def ob(x, s=1.70158): x -= 1; return 1 + (s + 1) * x**3 + s * x**2
def io(x): return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x
def lerp_hex(h1, h2, x):
    c1 = [int(h1[i:i+2], 16) for i in (1, 3, 5)]
    c2 = [int(h2[i:i+2], 16) for i in (1, 3, 5)]
    return "#%02X%02X%02X" % tuple(round(lerp(a, b, x)) for a, b in zip(c1, c2))
def lerp_pal(p1, p2, x): return {k: lerp_hex(p1[k], p2[k], x) for k in p1}

WARM, COOL, INV, LES = ms.PAL["warm"], ms.PAL["cool"], ms.PAL["invert"], ms.PAL["lesson"]
TXT = 'font-family="Georgia, serif"'

# ---------------- shared scene pieces, time-aware ----------------
def walls(p):
    return (f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
            f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
            f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/>'
            f'<rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>')

def paintings(p, prog=(1, 1), dx=0.0, fade=1.0):
    s = ""
    for i, (cx, pw) in enumerate(((190, 200), (890, 200))):
        pr = prog[i]
        if pr <= 0: continue
        x0 = cx - pw // 2
        off = (-420 if cx < 540 else 420) * dx
        s += (f'<g opacity="{fade:.3f}" transform="translate({off:.1f},0) translate({cx},810) scale({ob(pr):.3f}) translate({-cx},-810)">'
              f'<path d="M {x0},980 L {x0},640 A {pw//2},{pw//2} 0 0 1 {x0+pw},640 L {x0+pw},980 Z" fill="{p["wall2"]}" stroke="{p["haze"]}" stroke-width="6"/>'
              f'<circle cx="{cx}" cy="720" r="44" fill="{p["haze"]}" opacity="0.8"/>'
              f'<rect x="{x0+34}" y="800" width="{pw-68}" height="110" rx="8" fill="{p["haze"]}" opacity="0.55"/></g>')
    return s

def lamps(p, drop=1.0, rise=0.0, stutter=1.0):
    s = ""
    for lx in (330, 750):
        ly = -520 * (1 - ob(drop)) - 560 * rise
        s += (f'<g transform="translate(0,{ly:.1f})">'
              f'<line x1="{lx}" y1="100" x2="{lx}" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
              f'<circle cx="{lx}" cy="440" r="26" fill="{p["accent"]}"/>'
              f'<circle cx="{lx}" cy="440" r="70" fill="{p["accent"]}" opacity="{0.12*drop*stutter:.3f}"/></g>')
    return s

def spot(p, a, sweep=1.0, pool=True):
    if a <= 0: return ""
    s = (f'<g transform="rotate({-14*(1-sweep):.2f} 540 60)" opacity="{a/0.16:.3f}">'
         f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{p["spot"]}" opacity="0.16"/>')
    if pool:
        s += f'<ellipse cx="540" cy="1470" rx="330" ry="56" fill="{p["spot"]}" opacity="0.22"/>'
    return s + '</g>'

def rope(p, posts=(1, 1), draw=1.0, sink=0.0, fade=1.0):
    s = f'<g opacity="{fade:.3f}" transform="translate(0,{620*sink:.1f})">'
    for i, px_ in enumerate((140, 940)):
        pr = posts[i]
        if pr <= 0: continue
        s += (f'<g transform="translate({px_},1806) scale({ob(pr):.3f}) translate({-px_},-1806)">'
              f'<rect x="{px_-10}" y="1560" width="20" height="240" fill="{ms.BRASS}"/>'
              f'<circle cx="{px_}" cy="1548" r="22" fill="{ms.BRASS}"/>'
              f'<ellipse cx="{px_}" cy="1806" rx="42" ry="12" fill="{ms.BRASS}"/></g>')
    if draw > 0:
        L = 900
        s += (f'<path d="M 150,1590 C 340,1700 740,1700 930,1590" stroke="{ms.ROPE}" stroke-width="26" fill="none" '
              f'stroke-linecap="round" stroke-dasharray="{L}" stroke-dashoffset="{L*(1-io(draw)):.1f}"/>')
        if draw >= 1:
            s += (f'<path d="M 150,1590 C 340,1700 740,1700 930,1590" stroke="#8A2734" stroke-width="26" fill="none" '
                  f'stroke-linecap="round" stroke-dasharray="4 34" opacity="0.6"/>')
    return s + '</g>'

def pedestal_urn(p, rise=1.0, urn_drop=1.0, land=0.0, tilt=0.0, xform=None, urn_spin=0.0):
    """xform: (tx, ty, scale) whole-group transform for the travel-to-mini morph."""
    s = ""
    if rise > 0:
        sh = f'<ellipse cx="540" cy="1462" rx="240" ry="34" fill="#000000" opacity="{0.25*rise:.3f}"/>'
        ped = (f'<clipPath id="fc"><rect x="0" y="0" width="{W}" height="1475"/></clipPath>'
               f'<g clip-path="url(#fc)"><g transform="translate(0,{380*(1-oc(rise)):.1f})">{ms.pedestal_shape()}</g></g>')
        s += sh + ped
    if urn_drop > 0:
        uy = -900 * (1 - oc(urn_drop))
        sy = 1 - 0.22 * math.sin(math.pi * land)
        sx = 1 + 0.18 * math.sin(math.pi * land)
        stretch = 1 + 0.25 * (1 - urn_drop)
        urn = (f'<g transform="translate(540,{1060+uy:.1f}) scale({sx:.3f},{sy*stretch:.3f}) translate(-540,-1060)">'
               f'<g transform="rotate({urn_spin:.1f} 540 880)">'
               f'<g transform="rotate({tilt:.2f} 540 1060)">{ms.urn_shape()}</g></g></g>')
        s += urn
    if xform:
        tx, ty, sc = xform
        return f'<g transform="translate({tx:.1f},{ty:.1f}) scale({sc:.3f})">{s}</g>'
    return s

def head(p, lines, y0, size, a, sub=None, settle=1.0):
    if a <= 0: return ""
    dy = -50 * (1 - settle)
    s = f'<g opacity="{a:.3f}" transform="translate(0,{dy:.1f})">'
    for i, ln in enumerate(lines):
        s += (f'<text x="540" y="{y0+i*(size+18)}" text-anchor="middle" font-size="{size}" '
              f'font-weight="bold" fill="{p["text"]}" {TXT}>{ln}</text>')
    if sub:
        s += (f'<text x="540" y="{y0+len(lines)*(size+18)+6}" text-anchor="middle" font-size="44" '
              f'fill="{p["accent"]}" font-style="italic" {TXT}>{sub}</text>')
    return s + '</g>'

def claim_card(a_in, a_out):
    """Slides down in, exits up."""
    a = a_in * (1 - a_out)
    if a <= 0: return ""
    dy = -420 * (1 - oc(a_in)) - 480 * io(a_out)
    return (f'<g transform="translate(0,{dy:.1f})" opacity="{cl(a*1.4):.3f}">'
            f'<rect x="110" y="170" width="860" height="360" rx="28" fill="#FFF6E5" opacity="0.96"/>'
            f'<path d="M 430,530 L 480,530 L 430,600 Z" fill="#FFF6E5" opacity="0.96"/>'
            f'<text x="180" y="248" font-size="27" letter-spacing="6" fill="#9A8A6E" {TXT}>THE CURATOR’S CLAIM</text>'
            f'<text x="180" y="330" font-size="54" fill="#1B2740" {TXT}>“Attendance doubled after</text>'
            f'<text x="180" y="404" font-size="54" fill="#1B2740" {TXT}>this urn arrived… so the</text>'
            f'<text x="180" y="478" font-size="54" fill="#1B2740" {TXT}>urn doubled attendance.”</text></g>')

def lesson_block(p, a_prem, arrow_draw, slash_a, label_a, a_ghost, a_take):
    s = ""
    if a_prem > 0:
        s += f'<text x="230" y="760" font-size="62" fill="{p["text"]}" opacity="{a_prem:.3f}" {TXT}>Attendance doubled after.</text>'
    if arrow_draw > 0:
        L = 150
        s += (f'<g opacity="0.5"><line x1="266" y1="808" x2="266" y2="936" stroke="{p["text"]}" stroke-width="7" '
              f'stroke-dasharray="{L}" stroke-dashoffset="{L*(1-io(arrow_draw)):.1f}"/>')
        if arrow_draw >= 1:
            s += f'<path d="M 248,928 L 266,958 L 284,928 Z" fill="{p["text"]}"/>'
        s += '</g>'
    if slash_a > 0:
        sc = ob(slash_a)
        s += (f'<g transform="translate(267,876) scale({sc:.3f}) translate(-267,-876)">'
              f'<line x1="222" y1="922" x2="312" y2="830" stroke="{ms.RED_MUTED}" stroke-width="12" stroke-linecap="round"/></g>')
    if label_a > 0:
        s += f'<text x="348" y="890" font-size="30" letter-spacing="7" fill="{ms.RED_MUTED}" opacity="{label_a:.3f}" {TXT}>THE LEAP</text>'
    if a_ghost > 0:
        s += f'<text x="230" y="1046" font-size="62" fill="{p["text"]}" opacity="{0.4*a_ghost:.3f}" {TXT}>…doubled because of it.</text>'
    if a_take > 0:
        s += (f'<g transform="translate(230,1180) skewX(-8)" opacity="{a_take:.3f}">'
              f'<text x="0" y="0" font-size="46" fill="{p["accent"]}" {TXT}>after is not because.</text></g>')
    return s

def wobble_marks(p, a):
    if a <= 0: return ""
    return (f'<g opacity="{a:.3f}" stroke="{p["text"]}" stroke-width="10" stroke-linecap="round">'
            f'<path d="M 420,660 L 396,624"/><path d="M 540,636 L 540,592"/><path d="M 660,660 L 684,624"/></g>')

# ---------------- Burt across the whole video ----------------
def burt_state(t):
    """(x, y, rot, face, arms, mirror)"""
    bob = 9 * math.sin(2 * math.pi * t / 2.6)
    if t < 1.5:
        return (-200, 320, -14, "deadpan", "idle", False)
    if t < 2.3:
        fp = oc(seg(t, 1.5, 2.3))
        return (lerp(-160, 850, fp), lerp(380, 760, fp), -14 * (1 - fp) - 8, "deadpan", "idle", False)
    if t < 2.9:
        return (850, 760 + bob, -8, "deadpan", "idle", False)
    if t < 5.5:   # reacts to the claim (0.2s after card settles)
        return (850, 760 + bob, -8, "shocked", "up", False)
    if t < 8.2:   # facepalm through the interrupt
        return (850, 800 + bob, -4, "facepalm_face", "facepalm", False)
    if t < 8.9:   # travels down to pointing position
        fp = io(seg(t, 8.2, 8.9))
        return (lerp(850, 880, fp), lerp(800, 1600, fp) + bob * (1 - fp), -4 * (1 - fp), "deadpan", "point", True)
    if t < 11.1:  # points at the leap
        return (880, 1600 + 4 * math.sin(2 * math.pi * t / 2.6), 0, "deadpan", "point", True)
    if t < 11.5:  # returns to hover for the slide
        fp = oc(seg(t, 11.1, 11.5))
        return (lerp(880, 850, fp), lerp(1600, 760, fp), -8 * fp, "deadpan", "idle", False)
    wob = 4 * math.sin(2 * math.pi * (t - 11.5) / 0.9) * (1 if t < 12.9 else 0)
    face = "smug" if t > 13.0 else "deadpan"
    return (850, 760 + bob, -8 + wob, face, "idle", False)

# ---------------- assembled warm museum (for beat 1 & incoming slide scene) ----------------
def warm_museum(p, t, t0, headline_a, parallax=(0, 0, 0), settle=1.0):
    dbg, dmid, dfg = parallax
    s = f'<g transform="translate(0,{dbg})">'
    wp = oc(seg(t, t0, t0 + 0.5))
    s += f'<g transform="translate(0,{-1450*(1-wp):.1f})"><rect width="{W}" height="1450" fill="{p["wall"]}"/>'
    s += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/><rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
    s += paintings(p, (seg(t, t0 + 0.5, t0 + 0.85), seg(t, t0 + 0.65, t0 + 1.0)))
    if seg(t, t0 + 0.7, t0 + 1.1) > 0:
        s += lamps(p, drop=seg(t, t0 + 0.7, t0 + 1.1))
    s += '</g>'
    fp = oc(seg(t, t0 + 0.1, t0 + 0.55))
    s += f'<g transform="translate(0,{H*(1-fp):.1f})"><rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/></g>'
    s += spot(p, 0.16 * io(seg(t, t0 + 1.6, t0 + 2.0)), sweep=io(seg(t, t0 + 1.6, t0 + 2.0)))
    s += f'<g transform="translate(0,{dmid})">'
    s += pedestal_urn(p, rise=seg(t, t0 + 0.8, t0 + 1.25), urn_drop=seg(t, t0 + 1.0, t0 + 1.45),
                      land=seg(t, t0 + 1.4, t0 + 1.7))
    s += '</g>'
    s += f'<g transform="translate(0,{dfg})">'
    s += rope(p, posts=(seg(t, t0 + 1.4, t0 + 1.7), seg(t, t0 + 1.5, t0 + 1.8)), draw=seg(t, t0 + 1.5, t0 + 1.95))
    s += '</g>'
    return s + '</g>'   # closes the dbg wrapper opened at the top

# ---------------- master frame ----------------
def frame(t):
    body = ""
    if t < 5.5:
        p = lerp_pal(WARM, COOL, io(seg(t, 2.0, 2.6)))
        hook_a = 1.0 if t < 1.9 else 1 - io(seg(t, 1.9, 2.3))
        body += warm_museum(p, t, 0.0, 0)
        body += head(p, ["Can you spot", "the flaw?"], 210, 96, hook_a, settle=oc(seg(t, 0.0, 0.4)))
        body += claim_card(seg(t, 2.3, 2.8), seg(t, 5.1, 5.5))
    elif t < 7.0:
        p = lerp_pal(COOL, INV, io(seg(t, 5.5, 5.65)))
        body += walls(p)
        body += paintings(p, (1, 1))
        body += lamps(p, stutter=(0.4 + 0.6 * abs(math.sin(2 * math.pi * 7 * t))))
        tilt = 6 * math.sin(2 * math.pi * 3.5 * (t - 5.5)) * math.exp(-(t - 5.5) * 1.8)
        body += pedestal_urn(p, tilt=tilt)
        body += rope(p)
        body += wobble_marks(p, cl(1.5 - (t - 5.5)))
        ha = io(seg(t, 5.6, 5.9)) * (1 - io(seg(t, 6.8, 7.0)))
        body += head(p, ["SOMETHING’S", "WRONG."], 250, 110, ha, settle=ob(seg(t, 5.6, 5.95)))
    elif t < 11.5:
        p = lerp_pal(INV, LES, io(seg(t, 7.0, 7.8)))
        body += walls(p)
        dp = io(seg(t, 7.0, 7.6))
        if dp < 1:
            body += paintings(p, (1, 1), dx=dp, fade=1 - dp)
            body += lamps(p, rise=dp)
            body += rope(p, sink=dp, fade=1 - dp)
        body += spot(p, 0.07 * io(seg(t, 7.6, 8.2)), pool=False)
        # travel morph: full pedestal+urn -> mini, urn spins 360 en route with squash landing
        mp = io(seg(t, 7.2, 8.0))
        tx, ty, sc = lerp(0, -5, mp), lerp(0, 795, mp), lerp(1.0, 0.62, mp)
        spin = 360 * io(seg(t, 7.3, 7.9))
        land2 = seg(t, 7.95, 8.2)
        body += pedestal_urn(p, urn_spin=spin, land=land2, xform=(tx, ty, sc))
        body += head(p, ["Attack the leap."], 320, 96, io(seg(t, 8.0, 8.4)), settle=oc(seg(t, 8.0, 8.5)))
        body += lesson_block(p, io(seg(t, 8.4, 8.8)), seg(t, 8.8, 9.2), seg(t, 9.3, 9.45),
                             io(seg(t, 9.4, 9.7)), io(seg(t, 9.6, 10.0)), io(seg(t, 10.2, 10.6)))
    else:
        sp = io(seg(t, 11.5, 12.9))
        # outgoing lesson
        body += f'<g transform="translate(0,{sp*H:.1f})">'
        body += walls(LES) + spot(LES, 0.07, pool=False)
        body += pedestal_urn(LES, xform=(-5, 795, 0.62))
        body += head(LES, ["Attack the leap."], 320, 96, 1.0)
        body += lesson_block(LES, 1, 1, 1, 1, 1, 1)
        body += '</g>'
        # incoming warm museum with parallax lag
        lag_m, lag_f = 90 * (1 - sp), 170 * (1 - sp)
        body += f'<g transform="translate(0,{(sp-1)*H:.1f})">'
        body += warm_museum(WARM, 99, 0, 0, parallax=(0, -lag_m, -lag_f))
        body += '</g>'
        cta = io(seg(t, 13.0, 13.4)) * (1 - io(seg(t, 13.72, 13.92)))
        body += head(WARM, ["Comment a real reason."], 210, 74, cta, sub="what else doubled it?")
        body += head(WARM, ["Can you spot", "the flaw?"], 210, 96, io(seg(t, 13.85, 14.0)))
    # Burt on top of everything
    x, y, rot, face, arms, mirror = burt_state(t)
    wang = 13 * math.sin(2 * math.pi * 11 * t)
    clip, bee = ms.burt(face, arms, "m2v", wing_ang=wang)
    sx = -1.05 if mirror else 1.05
    body += f'<defs>{clip}</defs><g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sx},1.05)">{bee}</g>'
    return f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg"><rect width="{W}" height="{H}" fill="{WARM["floor"]}"/>{body}</svg>'

if __name__ == "__main__":
    import cairosvg
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "vframes"), exist_ok=True)
    a, b = int(sys.argv[1]), int(sys.argv[2])
    width = int(sys.argv[3]) if len(sys.argv) > 3 else 1080
    for i in range(a, b):
        cairosvg.svg2png(bytestring=frame(i / FPS).encode(), write_to=os.path.join(here, "vframes", f"f{i:04d}.png"), output_width=width)
    print(f"rendered {a}..{b-1} @{width}")
