#!/usr/bin/env python3
"""Six Hours at the Desk — full 14s desk video at the house standard.
Beats: HOOK(0-2 assembly, Burt already asleep) CLAIM(2-5.5 card) INTERRUPT(5.5-7 the
alarm goes off, sleeper springs awake) LESSON(7-11.5 travel morph + wall text)
CTA(11.5-14 scene slide, loop ending — he's asleep again).
Usage: python3 desk_video.py <start_frame> <end_frame> [width]
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "burton-motion-videos", "scripts"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import museum_scene as ms
import desk_scene as ds
from burt_poses_ext import burt, zzz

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
DT = ds.DESK_TOP

# ---------------- time-aware scene pieces ----------------
def walls(p):
    return (f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
            f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
            f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/>'
            f'<rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>')

def window_t(p, pop=1.0, dx=0.0, fade=1.0, moon_glow=1.0):
    if pop <= 0: return ""
    s = (f'<rect x="620" y="560" width="360" height="440" rx="24" fill="#141D33"/>'
         f'<rect x="620" y="560" width="360" height="440" rx="24" fill="none" stroke="{p["wall2"]}" stroke-width="12"/>'
         f'<line x1="800" y1="566" x2="800" y2="994" stroke="{p["wall2"]}" stroke-width="8"/>'
         f'<line x1="626" y1="780" x2="974" y2="780" stroke="{p["wall2"]}" stroke-width="8"/>'
         f'<circle cx="900" cy="660" r="42" fill="#FFF6E5" opacity="{0.95*moon_glow:.3f}"/>'
         f'<circle cx="884" cy="648" r="34" fill="#141D33"/>'
         f'<circle cx="900" cy="660" r="70" fill="#FFF6E5" opacity="{0.10*moon_glow:.3f}"/>')
    for (sx_, sy_, sr_) in ((680, 620, 4), (740, 700, 3), (700, 850, 3.5), (930, 880, 4), (860, 940, 3)):
        s += f'<circle cx="{sx_}" cy="{sy_}" r="{sr_}" fill="#FFF6E5" opacity="0.7"/>'
    return (f'<g opacity="{fade:.3f}" transform="translate({420*dx:.1f},0) '
            f'translate(800,780) scale({ob(pop):.3f}) translate(-800,-780)">{s}</g>')

def poster_t(p, pop=1.0, dx=0.0, fade=1.0):
    if pop <= 0: return ""
    s = (f'<rect x="120" y="600" width="300" height="380" rx="14" fill="{p["wall2"]}"/>'
         f'<rect x="120" y="600" width="300" height="380" rx="14" fill="none" stroke="{p["haze"]}" stroke-width="6"/>'
         f'<text x="270" y="668" text-anchor="middle" font-size="30" letter-spacing="7" fill="{p["haze"]}" {TXT}>THE PLAN</text>'
         f'<polyline points="170,900 240,860 300,880 370,760" fill="none" stroke="{p["accent"]}" stroke-width="9" '
         f'stroke-linecap="round" stroke-linejoin="round"/>'
         f'<circle cx="370" cy="760" r="12" fill="{p["accent"]}"/>')
    return (f'<g opacity="{fade:.3f}" transform="translate({-420*dx:.1f},0) '
            f'translate(270,790) scale({ob(pop):.3f}) translate(-270,-790)">{s}</g>')

def lamp_t(p, drop=1.0, rise=0.0, stutter=1.0):
    ly = -520 * (1 - ob(drop)) - 560 * rise
    return (f'<g transform="translate(0,{ly:.1f})">'
            f'<line x1="330" y1="100" x2="330" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
            f'<circle cx="330" cy="440" r="26" fill="{p["accent"]}"/>'
            f'<circle cx="330" cy="440" r="70" fill="{p["accent"]}" opacity="{0.12*drop*stutter:.3f}"/></g>')

def desk_group(p, t, rise=1.0, books=(1, 1, 1), open_book=1.0, mug=1.0, phone=1.0,
               clock_drop=1.0, clock_land=0.0, clock_ang=0.0, clock_jump=0.0, hands_spin=0.0,
               sleep_pop=1.0, awake=False, spring=0.0, zzz_a=1.0, zzz_t=0.0, xform=None):
    """The whole desk unit: sleeper + desk + props, each with its own entrance progress.
    Draw order: sleeper (behind) -> desk -> items on it."""
    if rise <= 0: return ""
    s = f'<clipPath id="dfc"><rect x="0" y="0" width="{W}" height="1475"/></clipPath><g clip-path="url(#dfc)">' if rise < 1 else ""
    g = f'<g transform="translate(0,{620*(1-oc(rise)):.1f})">' if rise < 1 else "<g>"
    # sleeper pops in with the desk
    if sleep_pop > 0:
        sp_ = ob(sleep_pop)
        g += f'<g transform="translate(500,1290) scale({sp_:.3f}) translate(-500,-1290)">{ds.sleeper(t=t, awake=awake, spring=spring)}</g>'
    # desk slab + front + legs + drawer
    g += (f'<ellipse cx="540" cy="1478" rx="330" ry="30" fill="#000000" opacity="0.22"/>'
          f'<rect x="70" y="{DT}" width="940" height="34" rx="10" fill="{ds.DESK}"/>'
          f'<rect x="90" y="{DT+34}" width="900" height="{ds.DESK_FRONT_H}" fill="{ds.DESK_D}"/>'
          f'<rect x="120" y="{DT+34+ds.DESK_FRONT_H}" width="34" height="{1460-DT-34-ds.DESK_FRONT_H}" fill="{ds.DESK}"/>'
          f'<rect x="926" y="{DT+34+ds.DESK_FRONT_H}" width="34" height="{1460-DT-34-ds.DESK_FRONT_H}" fill="{ds.DESK}"/>'
          f'<rect x="330" y="{DT+70}" width="420" height="88" rx="10" fill="{ds.DESK}" opacity="0.55"/>'
          f'<circle cx="540" cy="{DT+114}" r="10" fill="{ms.BRASS}"/>')
    # books (staggered pops about their own centers)
    bx, by = 150, DT - 26
    bdefs = ((bx, by, 200, ds.BOOK1), (bx + 14, by - 26, 186, ds.BOOK2), (bx + 4, by - 52, 176, ds.BOOK3))
    for i, (bxx, byy, bw, bc) in enumerate(bdefs):
        pr = books[i]
        if pr <= 0: continue
        cx_, cy_ = bxx + bw / 2, byy + 13
        g += (f'<g transform="translate({cx_},{cy_}) scale({ob(pr):.3f}) translate({-cx_},{-cy_})">'
              f'<rect x="{bxx}" y="{byy}" width="{bw}" height="26" rx="8" fill="{bc}"/></g>')
    if open_book > 0:
        g += (f'<g opacity="{io(open_book):.3f}">'
              f'<path d="M 400,{DT-4} Q 470,{DT-30} 540,{DT-6} Q 610,{DT-30} 680,{DT-4} '
              f'L 680,{DT+2} Q 610,{DT-18} 540,{DT+4} Q 470,{DT-18} 400,{DT+2} Z" fill="{ds.PAPER}"/>'
              f'<line x1="540" y1="{DT-6}" x2="540" y2="{DT+4}" stroke="#CBBA96" stroke-width="4"/></g>')
    if mug > 0:
        g += (f'<g transform="translate(875,{DT-31}) scale({ob(mug):.3f}) translate(-875,{-(DT-31)})">'
              f'<rect x="840" y="{DT-62}" width="70" height="62" rx="12" fill="{ds.MUG}"/>'
              f'<path d="M 910,{DT-48} q 34,4 0,34" fill="none" stroke="{ds.MUG}" stroke-width="12"/>'
              f'<ellipse cx="875" cy="{DT-62}" rx="35" ry="9" fill="{ds.DESK_D}" opacity="0.5"/></g>')
    if phone > 0:
        g += (f'<g opacity="{io(phone):.3f}"><rect x="738" y="{DT-20}" width="82" height="20" rx="8" fill="#3D4E6C"/></g>')
    # alarm clock drops from above with squash landing
    if clock_drop > 0:
        cy0 = DT - 78
        uy = -700 * (1 - oc(clock_drop))
        sy = 1 - 0.22 * math.sin(math.pi * clock_land)
        sx = 1 + 0.18 * math.sin(math.pi * clock_land)
        hr = 34 + hands_spin * 360 * 2.0
        mn = 120 + hands_spin * 360 * 6.0
        g += (f'<g transform="translate(700,{cy0+uy+clock_jump:.1f}) rotate({clock_ang:.1f}) scale({sx:.3f},{sy:.3f})">'
              f'<circle cx="0" cy="0" r="52" fill="{ds.CLOCK_BODY}"/>'
              f'<circle cx="0" cy="0" r="40" fill="{ds.CLOCK_FACE}"/>'
              f'<circle cx="-30" cy="-40" r="12" fill="{ds.CLOCK_BODY}"/><circle cx="30" cy="-40" r="12" fill="{ds.CLOCK_BODY}"/>'
              f'<rect x="-4" y="-58" width="8" height="12" rx="4" fill="{ds.DESK_D}"/>'
              f'<line x1="0" y1="0" x2="{18*math.sin(math.radians(hr)):.1f}" y2="{-18*math.cos(math.radians(hr)):.1f}" '
              f'stroke="#3D4E6C" stroke-width="6" stroke-linecap="round"/>'
              f'<line x1="0" y1="0" x2="{28*math.sin(math.radians(mn)):.1f}" y2="{-28*math.cos(math.radians(mn)):.1f}" '
              f'stroke="#3D4E6C" stroke-width="4" stroke-linecap="round"/>'
              f'<circle cx="0" cy="0" r="4" fill="{ds.CLOCK_BODY}"/>'
              f'<rect x="-10" y="46" width="20" height="10" rx="5" fill="{ds.DESK_D}"/></g>')
    if zzz_a > 0 and not awake:
        g += zzz(zzz_t, 565, 1030, a=zzz_a)
    g += '</g>'
    s += g + ('</g>' if rise < 1 else "")
    if xform:
        tx, ty, sc, rot = xform
        return f'<g transform="translate({tx:.1f},{ty:.1f}) rotate({rot:.1f}) scale({sc:.3f})">{s}</g>'
    return s

def papers_t(p, pops=(1, 1, 1), sink=0.0, fade=1.0):
    s = f'<g opacity="{fade:.3f}" transform="translate(0,{620*sink:.1f})">'
    for i, (px_, py_, pr_) in enumerate(((220, 1610, 34), (330, 1680, 26), (860, 1650, 30))):
        pp = pops[i]
        if pp <= 0: continue
        s += (f'<g transform="translate({px_},{py_}) scale({ob(pp):.3f}) translate({-px_},{-py_})">'
              f'<circle cx="{px_}" cy="{py_}" r="{pr_}" fill="{ds.PAPER}"/>'
              f'<path d="M {px_-pr_*0.5},{py_-pr_*0.2} q {pr_*0.4},{-pr_*0.5} {pr_},0 q {-pr_*0.3},{pr_*0.5} {-pr_},0 Z" '
              f'fill="#CBBA96" opacity="0.6"/>'
              f'<ellipse cx="{px_}" cy="{py_+pr_+6}" rx="{pr_*1.1}" ry="8" fill="#000000" opacity="0.15"/></g>')
    return s + '</g>'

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
    return f'<g transform="translate(0,{dy:.1f})" opacity="{cl(a*1.4):.3f}">{ds.claim_card()}</g>'

def lesson_block(p, a_prem, arrow_draw, slash_a, label_a, a_ghost, a_take):
    s = ""
    if a_prem > 0:
        s += f'<text x="230" y="760" font-size="62" fill="{p["text"]}" opacity="{a_prem:.3f}" {TXT}>Six hours at the desk.</text>'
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
        s += f'<text x="230" y="1046" font-size="62" fill="{p["text"]}" opacity="{0.4*a_ghost:.3f}" {TXT}>…six hours of studying.</text>'
    if a_take > 0:
        s += (f'<g transform="translate(230,1180) skewX(-8)" opacity="{a_take:.3f}">'
              f'<text x="0" y="0" font-size="46" fill="{p["accent"]}" {TXT}>time is not focus.</text></g>')
    return s

# ---------------- assembled warm desk (hook & incoming slide scene) ----------------
def warm_desk(p, t, t0, headline_a, parallax=(0, 0, 0), zt=0.55):
    dbg, dmid, dfg = parallax
    s = f'<g transform="translate(0,{dbg})">'
    wp = oc(seg(t, t0, t0 + 0.5))
    s += f'<g transform="translate(0,{-1450*(1-wp):.1f})"><rect width="{W}" height="1450" fill="{p["wall"]}"/>'
    s += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/><rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
    s += window_t(p, pop=seg(t, t0 + 0.5, t0 + 0.9))
    s += poster_t(p, pop=seg(t, t0 + 0.65, t0 + 1.0))
    if seg(t, t0 + 0.7, t0 + 1.1) > 0:
        s += lamp_t(p, drop=seg(t, t0 + 0.7, t0 + 1.1))
    s += '</g>'
    fp = oc(seg(t, t0 + 0.1, t0 + 0.55))
    s += f'<g transform="translate(0,{H*(1-fp):.1f})"><rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/></g>'
    s += f'<g transform="translate(0,{dmid})">'
    s += desk_group(p, (t - t0) if t < 90 else t, rise=seg(t, t0 + 0.8, t0 + 1.25),
                    books=(seg(t, t0 + 1.15, t0 + 1.4), seg(t, t0 + 1.25, t0 + 1.5), seg(t, t0 + 1.35, t0 + 1.6)),
                    open_book=seg(t, t0 + 1.25, t0 + 1.5), mug=seg(t, t0 + 1.35, t0 + 1.55),
                    phone=seg(t, t0 + 1.4, t0 + 1.6),
                    clock_drop=seg(t, t0 + 1.3, t0 + 1.75), clock_land=seg(t, t0 + 1.7, t0 + 2.0),
                    sleep_pop=seg(t, t0 + 1.1, t0 + 1.4),
                    zzz_a=io(seg(t, t0 + 1.7, t0 + 2.1)), zzz_t=zt)
    s += '</g>'
    s += f'<g transform="translate(0,{dfg})">'
    s += papers_t(p, pops=(seg(t, t0 + 1.5, t0 + 1.75), seg(t, t0 + 1.6, t0 + 1.85), seg(t, t0 + 1.7, t0 + 1.95)))
    s += '</g>'
    return s + '</g>'

# ---------------- commentator Burt ----------------
def burt_state(t):
    bob = 9 * math.sin(2 * math.pi * t / 2.6)
    if t < 1.5:
        return (-200, 320, -14, "deadpan", "idle", False)
    if t < 2.3:
        fp = oc(seg(t, 1.5, 2.3))
        return (lerp(-160, 880, fp), lerp(380, 1095, fp), -14 * (1 - fp) - 8, "deadpan", "idle", False)
    if t < 2.9:
        return (880, 1095 + bob, -8, "deadpan", "idle", False)
    if t < 5.5:
        return (880, 1095 + bob, -8, "shocked", "up", False)
    if t < 8.2:
        return (880, 1100 + bob, -4, "facepalm_face", "facepalm", False)
    if t < 8.9:
        fp = io(seg(t, 8.2, 8.9))
        return (lerp(880, 880, fp), lerp(1100, 1600, fp) + bob * (1 - fp), -4 * (1 - fp), "deadpan", "point", True)
    if t < 11.1:
        return (880, 1600 + 4 * math.sin(2 * math.pi * t / 2.6), 0, "deadpan", "point", True)
    if t < 11.5:
        fp = oc(seg(t, 11.1, 11.5))
        return (lerp(880, 880, fp), lerp(1600, 1095, fp), -8 * fp, "deadpan", "idle", False)
    wob = 4 * math.sin(2 * math.pi * (t - 11.5) / 0.9) * (1 if t < 12.9 else 0)
    face = "smug" if t > 13.0 else "deadpan"
    return (880, 1095 + bob, -8 + wob, face, "idle", False)

# ---------------- master frame ----------------
def frame(t):
    body = ""
    if t < 5.5:
        p = lerp_pal(WARM, COOL, io(seg(t, 2.0, 2.6)))
        hook_a = 1.0 if t < 1.9 else 1 - io(seg(t, 1.9, 2.3))
        body += warm_desk(p, t, 0.0, 0, zt=t)
        body += head(p, ["Can you spot", "the flaw?"], 210, 96, hook_a, settle=oc(seg(t, 0.0, 0.4)))
        body += claim_card_t(seg(t, 2.3, 2.8), seg(t, 5.1, 5.5))
    elif t < 7.0:
        p = lerp_pal(COOL, INV, io(seg(t, 5.5, 5.65)))
        body += walls(p)
        body += window_t(p, moon_glow=0.4)
        body += poster_t(p)
        body += lamp_t(p, stutter=(0.4 + 0.6 * abs(math.sin(2 * math.pi * 7 * t))))
        # THE ALARM: jitter + hop, hands spinning, rings flashing; sleeper springs awake
        ring_t = t - 5.5
        jump = -30 * abs(math.sin(2 * math.pi * 5.5 * ring_t)) * math.exp(-ring_t * 0.9)
        ang = 7 * math.sin(2 * math.pi * 11 * ring_t) * math.exp(-ring_t * 0.7)
        spring = seg(t, 5.75, 6.15)
        body += desk_group(p, t, clock_ang=ang, clock_jump=jump, hands_spin=io(seg(t, 5.5, 6.5)),
                           awake=t > 5.85, spring=spring, zzz_a=cl(1 - seg(t, 5.5, 5.8)), zzz_t=t)
        body += ds.clock_rings(cl(1.6 - ring_t) * (0.5 + 0.5 * abs(math.sin(2 * math.pi * 6 * ring_t))))
        body += papers_t(p)
        ha = io(seg(t, 5.66, 5.96)) * (1 - io(seg(t, 6.8, 7.0)))
        body += head(p, ["WAKE UP."], 280, 120, ha, settle=ob(seg(t, 5.66, 6.0)))
    elif t < 11.5:
        p = lerp_pal(INV, LES, io(seg(t, 7.0, 7.8)))
        body += walls(p)
        dp = io(seg(t, 7.0, 7.6))
        if dp < 1:
            body += window_t(p, dx=dp, fade=1 - dp, moon_glow=0.4)
            body += poster_t(p, dx=dp, fade=1 - dp)
            body += lamp_t(p, rise=dp)
            body += papers_t(p, sink=dp, fade=1 - dp)
        sp = io(seg(t, 7.6, 8.2))
        if sp > 0:
            body += (f'<g opacity="{sp:.3f}"><path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" '
                     f'fill="{p["spot"]}" opacity="0.07"/></g>')
        # travel morph: whole desk unit (sleeper back asleep) -> mini bottom-left
        mp = io(seg(t, 7.2, 8.0))
        tx, ty, sc = lerp(0, 60, mp), lerp(0, 1050, mp), lerp(1.0, 0.52, mp)
        rot = -5 * math.sin(math.pi * mp)
        body += desk_group(p, t, awake=False, zzz_a=io(seg(t, 8.2, 8.8)) * 0.8, zzz_t=t,
                           xform=(tx, ty, sc, rot))
        body += head(p, ["Attack the leap."], 320, 96, io(seg(t, 8.0, 8.4)), settle=oc(seg(t, 8.0, 8.5)))
        body += lesson_block(p, io(seg(t, 8.4, 8.8)), seg(t, 8.8, 9.2), seg(t, 9.3, 9.45),
                             io(seg(t, 9.4, 9.7)), io(seg(t, 9.6, 10.0)), io(seg(t, 10.2, 10.6)))
    else:
        sp = io(seg(t, 11.5, 12.9))
        body += f'<g transform="translate(0,{sp*H:.1f})">'
        body += walls(LES)
        body += f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{LES["spot"]}" opacity="0.07"/>'
        body += desk_group(LES, t, awake=False, zzz_a=0.8, zzz_t=t, xform=(60, 1050, 0.52, 0))
        body += head(LES, ["Attack the leap."], 320, 96, 1.0)
        body += lesson_block(LES, 1, 1, 1, 1, 1, 1)
        body += '</g>'
        lag_m, lag_f = 90 * (1 - sp), 170 * (1 - sp)
        body += f'<g transform="translate(0,{(sp-1)*H:.1f})">'
        body += warm_desk(WARM, 99, 0, 0, parallax=(0, -lag_m, -lag_f), zt=t)
        body += '</g>'
        cta = io(seg(t, 13.0, 13.4)) * (1 - io(seg(t, 13.72, 13.92)))
        body += head(WARM, ["Comment your real hours."], 210, 74, cta, sub="be honest")
        body += head(WARM, ["Can you spot", "the flaw?"], 210, 96, io(seg(t, 13.85, 14.0)))
    x, y, rot, face, arms, mirror = burt_state(t)
    wang = 13 * math.sin(2 * math.pi * 11 * t)
    clip, bee = burt(face, arms, "dv", wing_ang=wang)
    sx = -1.0 if mirror else 1.0
    body += f'<defs>{clip}</defs><g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sx},1.0)">{bee}</g>'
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
