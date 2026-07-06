#!/usr/bin/env python3
"""The People vs. Jennifer — full 14s court video at the house standard.
Beats: HOOK(0-2 assembly) CLAIM(2-5.5 card) INTERRUPT(5.5-7 gavel bang + OBJECTION)
LESSON(7-11.5 travel morph + wall text) CTA(11.5-14 scene slide, loop ending).
Usage: python3 court_video.py <start_frame> <end_frame> [width]
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "burton-motion-videos", "scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import museum_scene as ms
import court_scene as cs
from burt_poses_ext import burt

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

# ---------------- time-aware scene pieces ----------------
def walls(p):
    return (f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
            f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
            f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/>'
            f'<rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>')

def paneling(p, a=1.0):
    if a <= 0: return ""
    s = f'<g opacity="{a:.3f}">'
    for px_ in (120, 360, 600, 840):
        s += f'<rect x="{px_}" y="560" width="14" height="520" rx="7" fill="{p["wall2"]}" opacity="0.75"/>'
    return s + '</g>'

def bench_t(p, rise=1.0, gavel_a=1.0, gavel_ang=0.0, gavel_lift=0.0, dx=0.0, fade=1.0):
    """Bench rises through the floor; gavel pops on after. dx slides it off (departure)."""
    if rise <= 0: return ""
    s = f'<g opacity="{fade:.3f}" transform="translate({-520*dx:.1f},0)">'
    s += (f'<clipPath id="bfc"><rect x="0" y="0" width="{W}" height="1475"/></clipPath>'
          f'<g clip-path="url(#bfc)"><g transform="translate(0,{560*(1-oc(rise)):.1f})">')
    s += (f'<rect x="30" y="900" width="400" height="560" fill="{cs.WOOD}"/>'
          f'<rect x="30" y="900" width="400" height="26" fill="{cs.WOOD_D}"/>'
          f'<rect x="14" y="856" width="432" height="52" rx="10" fill="{cs.WOOD_D}"/>'
          f'<rect x="66" y="980" width="150" height="200" rx="12" fill="{cs.WOOD_D}" opacity="0.45"/>'
          f'<rect x="244" y="980" width="150" height="200" rx="12" fill="{cs.WOOD_D}" opacity="0.45"/>'
          f'<circle cx="230" cy="1300" r="52" fill="{cs.BRASS}" opacity="0.9"/>'
          f'<circle cx="230" cy="1300" r="36" fill="{cs.WOOD}"/>'
          f'<circle cx="230" cy="1300" r="18" fill="{cs.BRASS}"/>')
    if gavel_a > 0:
        ga = ob(gavel_a)
        s += (f'<g transform="translate(315,839) scale({ga:.3f}) translate(-315,-839)">'
              f'<rect x="270" y="830" width="90" height="18" rx="6" fill="{cs.WOOD_D}"/></g>')
        s += (f'<g transform="translate(150,846) scale({ga:.3f})">'
              f'<g transform="rotate({gavel_ang:.1f}) translate(0,{-gavel_lift:.1f})">'
              f'<rect x="0" y="-10" width="130" height="14" rx="7" fill="{cs.WOOD_D}"/>'
              f'<rect x="118" y="-38" width="44" height="66" rx="14" fill="{cs.WOOD}"/>'
              f'<rect x="118" y="-38" width="44" height="12" rx="6" fill="{cs.BRASS}"/>'
              f'<rect x="118" y="16" width="44" height="12" rx="6" fill="{cs.BRASS}"/></g></g>')
    return s + '</g></g></g>'

def flag_t(p, pop=1.0, sway=0.0, dx=0.0, fade=1.0):
    if pop <= 0: return ""
    return (f'<g opacity="{fade:.3f}" transform="translate({400*dx:.1f},0) '
            f'translate(906,1460) scale({ob(pop):.3f}) translate(-906,-1460)">{cs.flag(p, sway=sway)}</g>')

def lamps_t(p, drop=1.0, rise=0.0, stutter=1.0):
    s = ""
    for lx in (330, 750):
        ly = -520 * (1 - ob(drop)) - 560 * rise
        s += (f'<g transform="translate(0,{ly:.1f})">'
              f'<line x1="{lx}" y1="100" x2="{lx}" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
              f'<circle cx="{lx}" cy="440" r="26" fill="{p["accent"]}"/>'
              f'<circle cx="{lx}" cy="440" r="70" fill="{p["accent"]}" opacity="{0.12*drop*stutter:.3f}"/></g>')
    return s

def rail_t(p, posts=(1, 1), draw=1.0, sink=0.0, fade=1.0):
    """The bar of the court: end posts pop, rail draws, balusters pop under it."""
    s = f'<g opacity="{fade:.3f}" transform="translate(0,{620*sink:.1f})">'
    for i, px_ in enumerate((140, 940)):
        pr = posts[i]
        if pr <= 0: continue
        s += (f'<g transform="translate({px_},1800) scale({ob(pr):.3f}) translate({-px_},-1800)">'
              f'<rect x="{px_-10}" y="1600" width="20" height="200" fill="{cs.WOOD}"/>'
              f'<circle cx="{px_}" cy="1588" r="20" fill="{cs.WOOD_D}"/></g>')
    if draw > 0:
        dw = io(draw)
        for j, bx in enumerate((300, 460, 620, 780)):
            bp = ob(seg(dw, 0.2 + j * 0.15, 0.5 + j * 0.15))
            if bp > 0:
                s += (f'<g transform="translate({bx},1800) scale(1,{bp:.3f}) translate({-bx},-1800)">'
                      f'<rect x="{bx-7}" y="1650" width="14" height="150" rx="7" fill="{cs.WOOD}" opacity="0.9"/></g>')
        L = 830
        s += (f'<rect x="130" y="1622" width="820" height="26" rx="13" fill="{cs.WOOD_D}" '
              f'stroke="none" clip-path="none" opacity="1" transform="translate({-820*(1-dw):.1f},0)"/>'
              f'<rect x="0" y="1622" width="{130}" height="26" fill="{p["floor"]}"/>') if False else ""
        s += (f'<clipPath id="railclip"><rect x="130" y="1610" width="{820*dw:.1f}" height="50"/></clipPath>'
              f'<g clip-path="url(#railclip)"><rect x="130" y="1622" width="820" height="26" rx="13" fill="{cs.WOOD_D}"/></g>')
    return s + '</g>'

def pedestal_tub(p, rise=1.0, drop=1.0, land=0.0, tilt=0.0, xform=None, spin=0.0):
    """Evidence pedestal rises; tub drops with squash; whole group can travel-morph."""
    s = ""
    if rise > 0:
        s += f'<ellipse cx="540" cy="1462" rx="240" ry="34" fill="#000000" opacity="{0.25*rise:.3f}"/>'
        s += (f'<clipPath id="pfc"><rect x="0" y="0" width="{W}" height="1475"/></clipPath>'
              f'<g clip-path="url(#pfc)"><g transform="translate(0,{380*(1-oc(rise)):.1f})">{ms.pedestal_shape()}'
              f'<rect x="474" y="1230" width="132" height="76" rx="8" fill="{cs.BRASS}"/>'
              f'<text x="540" y="1276" text-anchor="middle" font-size="24" letter-spacing="5" fill="#8A6B34" {TXT}>EXHIBIT A</text>'
              f'</g></g>')
    if drop > 0:
        uy = -900 * (1 - oc(drop))
        sy = 1 - 0.22 * math.sin(math.pi * land)
        sx = 1 + 0.18 * math.sin(math.pi * land)
        stretch = 1 + 0.25 * (1 - drop)
        s += (f'<g transform="translate(540,{1060+uy:.1f}) scale({sx:.3f},{sy*stretch:.3f}) translate(-540,-1060)">'
              f'<g transform="rotate({spin:.1f} 540 900)">'
              f'<g transform="rotate({tilt:.2f} 540 1060)">{cs.tub_shape()}</g></g></g>')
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

def claim_card_t(a_in, a_out):
    a = a_in * (1 - a_out)
    if a <= 0: return ""
    dy = -420 * (1 - oc(a_in)) - 480 * io(a_out)
    return f'<g transform="translate(0,{dy:.1f})" opacity="{cl(a*1.4):.3f}">{cs.claim_card()}</g>'

def lesson_block(p, a_prem, arrow_draw, slash_a, label_a, a_ghost, a_take):
    s = ""
    if a_prem > 0:
        s += f'<text x="230" y="760" font-size="62" fill="{p["text"]}" opacity="{a_prem:.3f}" {TXT}>The ice cream is gone.</text>'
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
        s += f'<text x="230" y="1046" font-size="62" fill="{p["text"]}" opacity="{0.4*a_ghost:.3f}" {TXT}>…Jennifer ate it.</text>'
    if a_take > 0:
        s += (f'<g transform="translate(230,1180) skewX(-8)" opacity="{a_take:.3f}">'
              f'<text x="0" y="0" font-size="46" fill="{p["accent"]}" {TXT}>gone is not guilty.</text></g>')
    return s

def wobble_marks(p, a):
    if a <= 0: return ""
    return (f'<g opacity="{a:.3f}" stroke="{p["text"]}" stroke-width="10" stroke-linecap="round">'
            f'<path d="M 420,840 L 396,804"/><path d="M 540,816 L 540,772"/><path d="M 660,840 L 684,804"/></g>')

def gavel_bang(t):
    """Two bangs at 5.62 and 6.12: raise fast, slam, tiny bounce. Returns (ang, lift)."""
    ang = 0.0
    for tb in (5.62, 6.12):
        raise_p = seg(t, tb - 0.22, tb - 0.06)
        slam_p = seg(t, tb - 0.06, tb)
        if raise_p > 0 and slam_p < 1:
            ang = min(ang, -44 * io(raise_p) * (1 - slam_p))
        bounce = seg(t, tb, tb + 0.14)
        if 0 < bounce < 1:
            ang = min(ang, -9 * math.sin(math.pi * bounce))
    return ang, 0.0

# ---------------- assembled warm court (hook & incoming slide scene) ----------------
def warm_court(p, t, t0, headline_a, parallax=(0, 0, 0)):
    dbg, dmid, dfg = parallax
    s = f'<g transform="translate(0,{dbg})">'
    wp = oc(seg(t, t0, t0 + 0.5))
    s += f'<g transform="translate(0,{-1450*(1-wp):.1f})"><rect width="{W}" height="1450" fill="{p["wall"]}"/>'
    s += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/><rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
    s += paneling(p, a=seg(t, t0 + 0.35, t0 + 0.7))
    s += bench_t(p, rise=seg(t, t0 + 0.5, t0 + 0.95), gavel_a=seg(t, t0 + 1.3, t0 + 1.6))
    s += flag_t(p, pop=seg(t, t0 + 0.65, t0 + 1.0))
    if seg(t, t0 + 0.7, t0 + 1.1) > 0:
        s += lamps_t(p, drop=seg(t, t0 + 0.7, t0 + 1.1))
    s += '</g>'
    fp = oc(seg(t, t0 + 0.1, t0 + 0.55))
    s += f'<g transform="translate(0,{H*(1-fp):.1f})"><rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/></g>'
    sw = io(seg(t, t0 + 1.6, t0 + 2.0))
    if sw > 0:
        s += (f'<g transform="rotate({-14*(1-sw):.2f} 540 60)" opacity="{sw:.3f}">'
              f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{p["spot"]}" opacity="0.16"/>'
              f'<ellipse cx="540" cy="1470" rx="330" ry="56" fill="{p["spot"]}" opacity="0.22"/></g>')
    s += f'<g transform="translate(0,{dmid})">'
    s += pedestal_tub(p, rise=seg(t, t0 + 0.8, t0 + 1.25), drop=seg(t, t0 + 1.0, t0 + 1.45), land=seg(t, t0 + 1.4, t0 + 1.7))
    s += '</g>'
    s += f'<g transform="translate(0,{dfg})">'
    s += rail_t(p, posts=(seg(t, t0 + 1.4, t0 + 1.7), seg(t, t0 + 1.5, t0 + 1.8)), draw=seg(t, t0 + 1.5, t0 + 1.95))
    s += '</g>'
    return s + '</g>'

# ---------------- Burt ----------------
def burt_state(t):
    bob = 9 * math.sin(2 * math.pi * t / 2.6)
    if t < 1.5:
        return (-200, 320, -14, "deadpan", "idle", False)
    if t < 2.3:
        fp = oc(seg(t, 1.5, 2.3))
        return (lerp(-160, 850, fp), lerp(380, 760, fp), -14 * (1 - fp) - 8, "deadpan", "idle", False)
    if t < 2.9:
        return (850, 760 + bob, -8, "deadpan", "idle", False)
    if t < 5.5:
        return (850, 760 + bob, -8, "shocked", "up", False)
    if t < 8.2:
        return (850, 800 + bob, -4, "facepalm_face", "facepalm", False)
    if t < 8.9:
        fp = io(seg(t, 8.2, 8.9))
        return (lerp(850, 880, fp), lerp(800, 1600, fp) + bob * (1 - fp), -4 * (1 - fp), "deadpan", "point", True)
    if t < 11.1:
        return (880, 1600 + 4 * math.sin(2 * math.pi * t / 2.6), 0, "deadpan", "point", True)
    if t < 11.5:
        fp = oc(seg(t, 11.1, 11.5))
        return (lerp(880, 850, fp), lerp(1600, 760, fp), -8 * fp, "deadpan", "idle", False)
    wob = 4 * math.sin(2 * math.pi * (t - 11.5) / 0.9) * (1 if t < 12.9 else 0)
    face = "smug" if t > 13.0 else "deadpan"
    return (850, 760 + bob, -8 + wob, face, "idle", False)

# ---------------- master frame ----------------
def frame(t):
    body = ""
    if t < 5.5:
        p = lerp_pal(WARM, COOL, io(seg(t, 2.0, 2.6)))
        hook_a = 1.0 if t < 1.9 else 1 - io(seg(t, 1.9, 2.3))
        body += warm_court(p, t, 0.0, 0)
        body += head(p, ["Can you spot", "the flaw?"], 210, 96, hook_a, settle=oc(seg(t, 0.0, 0.4)))
        body += claim_card_t(seg(t, 2.3, 2.8), seg(t, 5.1, 5.5))
    elif t < 7.0:
        p = lerp_pal(COOL, INV, io(seg(t, 5.5, 5.65)))
        body += walls(p) + paneling(p)
        gang, glift = gavel_bang(t)
        body += bench_t(p, gavel_ang=gang, gavel_lift=glift)
        body += flag_t(p, sway=2.4 * math.sin(2 * math.pi * 1.8 * (t - 5.5)) * math.exp(-(t - 5.5) * 1.4))
        body += lamps_t(p, stutter=(0.4 + 0.6 * abs(math.sin(2 * math.pi * 7 * t))))
        tilt = 0.0
        for tb in (5.62, 6.12):
            if t >= tb:
                tilt += 6 * math.sin(2 * math.pi * 3.5 * (t - tb)) * math.exp(-(t - tb) * 2.2)
        body += pedestal_tub(p, tilt=tilt)
        body += rail_t(p)
        body += wobble_marks(p, cl(1.5 - (t - 5.62)) if t >= 5.62 else 0)
        ha = io(seg(t, 5.66, 5.96)) * (1 - io(seg(t, 6.8, 7.0)))
        body += head(p, ["OBJECTION."], 280, 120, ha, settle=ob(seg(t, 5.66, 6.0)))
    elif t < 11.5:
        p = lerp_pal(INV, LES, io(seg(t, 7.0, 7.8)))
        body += walls(p)
        dp = io(seg(t, 7.0, 7.6))
        if dp < 1:
            body += paneling(p, a=1 - dp)
            body += bench_t(p, dx=dp, fade=1 - dp)
            body += flag_t(p, dx=dp, fade=1 - dp)
            body += lamps_t(p, rise=dp)
            body += rail_t(p, sink=dp, fade=1 - dp)
        sp = io(seg(t, 7.6, 8.2))
        if sp > 0:
            body += (f'<g opacity="{sp:.3f}"><path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" '
                     f'fill="{p["spot"]}" opacity="0.07"/></g>')
        mp = io(seg(t, 7.2, 8.0))
        tx, ty, sc = lerp(0, -5, mp), lerp(0, 795, mp), lerp(1.0, 0.62, mp)
        spin = 360 * io(seg(t, 7.3, 7.9))
        land2 = seg(t, 7.95, 8.2)
        body += pedestal_tub(p, spin=spin, land=land2, xform=(tx, ty, sc))
        body += head(p, ["Attack the leap."], 320, 96, io(seg(t, 8.0, 8.4)), settle=oc(seg(t, 8.0, 8.5)))
        body += lesson_block(p, io(seg(t, 8.4, 8.8)), seg(t, 8.8, 9.2), seg(t, 9.3, 9.45),
                             io(seg(t, 9.4, 9.7)), io(seg(t, 9.6, 10.0)), io(seg(t, 10.2, 10.6)))
    else:
        sp = io(seg(t, 11.5, 12.9))
        body += f'<g transform="translate(0,{sp*H:.1f})">'
        body += walls(LES)
        body += f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{LES["spot"]}" opacity="0.07"/>'
        body += pedestal_tub(LES, xform=(-5, 795, 0.62))
        body += head(LES, ["Attack the leap."], 320, 96, 1.0)
        body += lesson_block(LES, 1, 1, 1, 1, 1, 1)
        body += '</g>'
        lag_m, lag_f = 90 * (1 - sp), 170 * (1 - sp)
        body += f'<g transform="translate(0,{(sp-1)*H:.1f})">'
        body += warm_court(WARM, 99, 0, 0, parallax=(0, -lag_m, -lag_f))
        body += '</g>'
        cta = io(seg(t, 13.0, 13.4)) * (1 - io(seg(t, 13.72, 13.92)))
        body += head(WARM, ["Comment your verdict."], 210, 78, cta, sub="acquit or convict")
        body += head(WARM, ["Can you spot", "the flaw?"], 210, 96, io(seg(t, 13.85, 14.0)))
    x, y, rot, face, arms, mirror = burt_state(t)
    wang = 13 * math.sin(2 * math.pi * 11 * t)
    clip, bee = burt(face, arms, "cv", wing_ang=wang)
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
