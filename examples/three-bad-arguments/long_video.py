#!/usr/bin/env python3
"""Three Bad Arguments — ~55s long-form compilation at the house standard.
Museum (after/because) -> Court (gone/guilty) -> Desk (time/focus), joined by the
signature world-slides-under-Burt transition, ending on a unified 'Attack the leap.'
finale. Loop: final frame matches frame one (the title card).

Timeline:
  0.0-1.6    title card
  1.6-14.0   museum segment  (2.0 assembly + 10.4 schedule)
  14.0-15.5  slide museum -> court
  15.5-25.9  court segment   (10.4 schedule)
  25.9-27.4  slide court -> desk
  27.4-37.8  desk segment    (10.4 schedule)
  37.8-39.3  slide desk -> finale wall
  39.3-52.0  finale: three takeaways, the big leap arrow, one red slash
  52.0-55.0  fade out, title returns (loop)
Usage: python3 long_video.py <start_frame> <end_frame> [width]
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "burton-motion-videos", "scripts"))
sys.path.insert(0, os.path.join(HERE, "..", "court-vs-jennifer"))
sys.path.insert(0, os.path.join(HERE, "..", "desk-six-hours"))
sys.path.insert(0, os.path.join(HERE, "..", "museum-after-not-because"))
import importlib.util as _ilu
def _load(name, path):
    spec = _ilu.spec_from_file_location(name, path)
    mod = _ilu.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod
import museum_scene as ms
mv = _load("mv2", os.path.join(HERE, "..", "museum-after-not-because", "museum2_video.py"))
cv = _load("cv2x", os.path.join(HERE, "..", "court-vs-jennifer", "court_video.py"))
dv = _load("dv2x", os.path.join(HERE, "..", "desk-six-hours", "desk_video.py"))
from burt_poses_ext import burt

W, H, FPS, DUR = 1080, 1920, 30, 55.0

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
RED = ms.RED_MUTED

# absolute segment starts
T_MUS, T_S1, T_CRT, T_S2, T_DSK, T_S3, T_FIN, T_OUT = 1.6, 14.0, 15.5, 25.9, 27.4, 37.8, 39.3, 52.0
HOOKS = {"museum": "Bad argument #1.", "court": "Bad argument #2.", "desk": "Bad argument #3."}
IHEAD = {"museum": ["SOMETHING’S", "WRONG."], "court": ["OBJECTION."], "desk": ["WAKE UP."]}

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

def title_card(a, sub_a=1.0):
    if a <= 0: return ""
    p = LES
    s = f'<g opacity="{a:.3f}">'
    s += (f'<text x="540" y="830" text-anchor="middle" font-size="100" font-weight="bold" fill="{p["text"]}" {TXT}>Three bad</text>'
          f'<text x="540" y="948" text-anchor="middle" font-size="100" font-weight="bold" fill="{p["text"]}" {TXT}>arguments.</text>')
    s += (f'<g opacity="{sub_a:.3f}"><text x="540" y="1050" text-anchor="middle" font-size="52" fill="{p["accent"]}" '
          f'font-style="italic" {TXT}>One skill.</text></g>')
    return s + '</g>'

def finale_wall(p):
    return (f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
            f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
            f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/>'
            f'<rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
            f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{p["spot"]}" opacity="0.07"/>')

# ---------------- per-scene segment renderers (local schedule) ----------------
# schedule (local tl): 0-1.1 hook | 1.1-4.5 claim | 4.5-6.0 interrupt | 6.0-9.6 lesson | ->10.4
def sched_claim(tl):  return seg(tl, 1.1, 1.6), seg(tl, 4.1, 4.5)
def sched_lesson(tl):
    return dict(dp=io(seg(tl, 6.0, 6.6)), mp=io(seg(tl, 6.2, 7.0)),
                spin=360 * io(seg(tl, 6.3, 6.9)), land=seg(tl, 6.95, 7.2),
                head_a=io(seg(tl, 7.0, 7.4)), head_s=oc(seg(tl, 7.0, 7.5)),
                prem=io(seg(tl, 7.4, 7.8)), arrow=seg(tl, 7.8, 8.2), slash=seg(tl, 8.3, 8.45),
                label=io(seg(tl, 8.4, 8.7)), ghost=io(seg(tl, 8.6, 9.0)), take=io(seg(tl, 9.1, 9.5)))

def museum_seg(t):
    """tl 0-12.4: 2.0 assembly, then the 10.4 schedule."""
    tl = t - T_MUS
    sl = tl - 2.0   # schedule-local
    body = ""
    if sl < 4.5:    # hook + claim phases (scene warm->cool)
        p = lerp_pal(WARM, COOL, io(seg(sl, 0.9, 1.5)))
        body += mv.warm_museum(p, tl, 0.0, 0)
        hook_a = oc(seg(tl, 0.2, 0.6)) * (1 - io(seg(sl, 0.9, 1.3)))
        body += head(p, [HOOKS["museum"]], 230, 92, hook_a, settle=oc(seg(tl, 0.2, 0.6)))
        ai, ao = sched_claim(sl)
        body += mv.claim_card(ai, ao)
    elif sl < 6.0:  # interrupt
        p = lerp_pal(COOL, INV, io(seg(sl, 4.5, 4.65)))
        body += mv.walls(p) + mv.paintings(p, (1, 1))
        body += mv.lamps(p, stutter=(0.4 + 0.6 * abs(math.sin(2 * math.pi * 7 * sl))))
        tilt = 6 * math.sin(2 * math.pi * 3.5 * (sl - 4.5)) * math.exp(-(sl - 4.5) * 1.8)
        body += mv.pedestal_urn(p, tilt=tilt)
        body += mv.rope(p)
        body += mv.wobble_marks(p, cl(1.5 - (sl - 4.5)))
        ha = io(seg(sl, 4.55, 4.85)) * (1 - io(seg(sl, 5.8, 6.0)))
        body += head(p, IHEAD["museum"], 250, 110, ha, settle=ob(seg(sl, 4.55, 4.9)))
    else:           # lesson
        p = lerp_pal(INV, LES, io(seg(sl, 6.0, 6.8)))
        body += mv.walls(p)
        L = sched_lesson(sl)
        if L["dp"] < 1:
            body += mv.paintings(p, (1, 1), dx=L["dp"], fade=1 - L["dp"])
            body += mv.lamps(p, rise=L["dp"])
            body += mv.rope(p, sink=L["dp"], fade=1 - L["dp"])
        body += mv.spot(p, 0.07 * io(seg(sl, 6.6, 7.2)), pool=False)
        tx, ty, sc = lerp(0, -5, L["mp"]), lerp(0, 795, L["mp"]), lerp(1.0, 0.62, L["mp"])
        body += mv.pedestal_urn(p, urn_spin=L["spin"], land=L["land"], xform=(tx, ty, sc))
        body += head(p, ["Attack the leap."], 320, 96, L["head_a"], settle=L["head_s"])
        body += mv.lesson_block(p, L["prem"], L["arrow"], L["slash"], L["label"], L["ghost"], L["take"])
    return body

def court_seg(t):
    tl = t - T_CRT
    body = ""
    if tl < 4.5:
        p = lerp_pal(WARM, COOL, io(seg(tl, 0.9, 1.5)))
        body += cv.warm_court(p, 99, 0, 0)
        hook_a = oc(seg(tl, 0.05, 0.45)) * (1 - io(seg(tl, 0.9, 1.3)))
        body += head(p, [HOOKS["court"]], 230, 92, hook_a, settle=oc(seg(tl, 0.05, 0.45)))
        ai, ao = sched_claim(tl)
        body += cv.claim_card_t(ai, ao)
    elif tl < 6.0:
        p = lerp_pal(COOL, INV, io(seg(tl, 4.5, 4.65)))
        body += cv.walls(p) + cv.paneling(p)
        gang = 0.0
        for tb in (4.62, 5.12):
            rp_, sp_ = seg(tl, tb - 0.22, tb - 0.06), seg(tl, tb - 0.06, tb)
            if rp_ > 0 and sp_ < 1:
                gang = min(gang, -44 * io(rp_) * (1 - sp_))
            bn = seg(tl, tb, tb + 0.14)
            if 0 < bn < 1:
                gang = min(gang, -9 * math.sin(math.pi * bn))
        body += cv.bench_t(p, gavel_ang=gang)
        body += cv.flag_t(p, sway=2.4 * math.sin(2 * math.pi * 1.8 * (tl - 4.5)) * math.exp(-(tl - 4.5) * 1.4))
        body += cv.lamps_t(p, stutter=(0.4 + 0.6 * abs(math.sin(2 * math.pi * 7 * tl))))
        tilt = 0.0
        for tb in (4.62, 5.12):
            if tl >= tb:
                tilt += 6 * math.sin(2 * math.pi * 3.5 * (tl - tb)) * math.exp(-(tl - tb) * 2.2)
        body += cv.pedestal_tub(p, tilt=tilt)
        body += cv.rail_t(p)
        body += cv.wobble_marks(p, cl(1.5 - (tl - 4.62)) if tl >= 4.62 else 0)
        ha = io(seg(tl, 4.55, 4.85)) * (1 - io(seg(tl, 5.8, 6.0)))
        body += head(p, IHEAD["court"], 280, 120, ha, settle=ob(seg(tl, 4.55, 4.9)))
    else:
        p = lerp_pal(INV, LES, io(seg(tl, 6.0, 6.8)))
        body += cv.walls(p)
        L = sched_lesson(tl)
        if L["dp"] < 1:
            body += cv.paneling(p, a=1 - L["dp"])
            body += cv.bench_t(p, dx=L["dp"], fade=1 - L["dp"])
            body += cv.flag_t(p, dx=L["dp"], fade=1 - L["dp"])
            body += cv.lamps_t(p, rise=L["dp"])
            body += cv.rail_t(p, sink=L["dp"], fade=1 - L["dp"])
        if io(seg(tl, 6.6, 7.2)) > 0:
            body += (f'<g opacity="{io(seg(tl, 6.6, 7.2)):.3f}"><path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" '
                     f'fill="{p["spot"]}" opacity="0.07"/></g>')
        tx, ty, sc = lerp(0, -5, L["mp"]), lerp(0, 795, L["mp"]), lerp(1.0, 0.62, L["mp"])
        body += cv.pedestal_tub(p, spin=L["spin"], land=L["land"], xform=(tx, ty, sc))
        body += head(p, ["Attack the leap."], 320, 96, L["head_a"], settle=L["head_s"])
        body += cv.lesson_block(p, L["prem"], L["arrow"], L["slash"], L["label"], L["ghost"], L["take"])
    return body

def desk_seg(t):
    tl = t - T_DSK
    body = ""
    if tl < 4.5:
        p = lerp_pal(WARM, COOL, io(seg(tl, 0.9, 1.5)))
        body += dv.warm_desk(p, 99, 0, 0, zt=t)
        hook_a = oc(seg(tl, 0.05, 0.45)) * (1 - io(seg(tl, 0.9, 1.3)))
        body += head(p, [HOOKS["desk"]], 230, 92, hook_a, settle=oc(seg(tl, 0.05, 0.45)))
        ai, ao = sched_claim(tl)
        body += dv.claim_card_t(ai, ao)
    elif tl < 6.0:
        p = lerp_pal(COOL, INV, io(seg(tl, 4.5, 4.65)))
        body += dv.walls(p)
        body += dv.window_t(p, moon_glow=0.4)
        body += dv.poster_t(p)
        body += dv.lamp_t(p, stutter=(0.4 + 0.6 * abs(math.sin(2 * math.pi * 7 * tl))))
        ring_t = tl - 4.5
        jump = -30 * abs(math.sin(2 * math.pi * 5.5 * ring_t)) * math.exp(-ring_t * 0.9)
        ang = 7 * math.sin(2 * math.pi * 11 * ring_t) * math.exp(-ring_t * 0.7)
        spring = seg(tl, 4.75, 5.15)
        body += dv.desk_group(p, t, clock_ang=ang, clock_jump=jump, hands_spin=io(seg(tl, 4.5, 5.5)),
                              awake=tl > 4.85, spring=spring, zzz_a=cl(1 - seg(tl, 4.5, 4.8)), zzz_t=t)
        import desk_scene as _ds
        body += _ds.clock_rings(cl(1.6 - ring_t) * (0.5 + 0.5 * abs(math.sin(2 * math.pi * 6 * ring_t))))
        body += dv.papers_t(p)
        ha = io(seg(tl, 4.55, 4.85)) * (1 - io(seg(tl, 5.8, 6.0)))
        body += head(p, IHEAD["desk"], 280, 120, ha, settle=ob(seg(tl, 4.55, 4.9)))
    else:
        p = lerp_pal(INV, LES, io(seg(tl, 6.0, 6.8)))
        body += dv.walls(p)
        L = sched_lesson(tl)
        if L["dp"] < 1:
            body += dv.window_t(p, dx=L["dp"], fade=1 - L["dp"], moon_glow=0.4)
            body += dv.poster_t(p, dx=L["dp"], fade=1 - L["dp"])
            body += dv.lamp_t(p, rise=L["dp"])
            body += dv.papers_t(p, sink=L["dp"], fade=1 - L["dp"])
        if io(seg(tl, 6.6, 7.2)) > 0:
            body += (f'<g opacity="{io(seg(tl, 6.6, 7.2)):.3f}"><path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" '
                     f'fill="{p["spot"]}" opacity="0.07"/></g>')
        mp = L["mp"]
        tx, ty, sc = lerp(0, 60, mp), lerp(0, 1050, mp), lerp(1.0, 0.52, mp)
        rot = -5 * math.sin(math.pi * mp)
        body += dv.desk_group(p, t, awake=False, zzz_a=io(seg(tl, 7.2, 7.8)) * 0.8, zzz_t=t,
                              xform=(tx, ty, sc, rot))
        body += head(p, ["Attack the leap."], 320, 96, L["head_a"], settle=L["head_s"])
        body += dv.lesson_block(p, L["prem"], L["arrow"], L["slash"], L["label"], L["ghost"], L["take"])
    return body

# lesson-final states for the outgoing half of each cross-slide
def museum_lesson_final(t):
    return (mv.walls(LES) + mv.spot(LES, 0.07, pool=False) + mv.pedestal_urn(LES, xform=(-5, 795, 0.62)) +
            head(LES, ["Attack the leap."], 320, 96, 1.0) + mv.lesson_block(LES, 1, 1, 1, 1, 1, 1))
def court_lesson_final(t):
    return (cv.walls(LES) + f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{LES["spot"]}" opacity="0.07"/>' +
            cv.pedestal_tub(LES, xform=(-5, 795, 0.62)) +
            head(LES, ["Attack the leap."], 320, 96, 1.0) + cv.lesson_block(LES, 1, 1, 1, 1, 1, 1))
def desk_lesson_final(t):
    return (dv.walls(LES) + f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{LES["spot"]}" opacity="0.07"/>' +
            dv.desk_group(LES, t, awake=False, zzz_a=0.8, zzz_t=t, xform=(60, 1050, 0.52, 0)) +
            head(LES, ["Attack the leap."], 320, 96, 1.0) + dv.lesson_block(LES, 1, 1, 1, 1, 1, 1))

def cross_slide(t, t0, out_fn, in_fn):
    sp = io(seg(t, t0, t0 + 1.5))
    body = f'<g transform="translate(0,{sp*H:.1f})">{out_fn(t)}</g>'
    lag_m, lag_f = 90 * (1 - sp), 170 * (1 - sp)
    body += f'<g transform="translate(0,{(sp-1)*H:.1f})">{in_fn(t, (0, -lag_m, -lag_f))}</g>'
    return body

# ---------------- finale ----------------
TAKES = [("THE MUSEUM", "after is not because."), ("THE COURTROOM", "gone is not guilty."), ("THE DESK", "time is not focus.")]

def finale(t):
    tf = t - T_FIN
    body = finale_wall(LES)
    h1 = io(seg(tf, 0.4, 0.9)) * (1 - io(seg(tf, 5.7, 6.1)))
    body += head(LES, ["Every bad argument", "leaps."], 260, 92, h1, settle=oc(seg(tf, 0.4, 1.0)))
    body += head(LES, ["Attack the leap."], 300, 96, io(seg(tf, 6.1, 6.5)), settle=oc(seg(tf, 6.1, 6.6)))
    fade_l = 1 - 0.62 * io(seg(tf, 9.0, 9.5))
    for i, (label, take) in enumerate(TAKES):
        a = io(seg(tf, 0.9 + i * 0.8, 1.4 + i * 0.8)) * fade_l
        if a <= 0: continue
        y = 620 + i * 190
        body += (f'<g opacity="{a:.3f}">'
                 f'<text x="230" y="{y}" font-size="30" letter-spacing="7" fill="{LES["text"]}" opacity="0.45" {TXT}>{label}</text>'
                 f'<g transform="translate(230,{y+66}) skewX(-8)">'
                 f'<text x="0" y="0" font-size="54" fill="{LES["accent"]}" {TXT}>{take}</text></g></g>')
    # the big leap arrow + one red slash
    ad = io(seg(tf, 4.2, 4.9))
    if ad > 0:
        L = 260
        body += (f'<g opacity="0.55"><line x1="540" y1="1290" x2="540" y2="1510" stroke="{LES["text"]}" stroke-width="10" '
                 f'stroke-dasharray="{L}" stroke-dashoffset="{L*(1-ad):.1f}"/>')
        if ad >= 1:
            body += f'<path d="M 512,1498 L 540,1546 L 568,1498 Z" fill="{LES["text"]}"/>'
        body += '</g>'
    sl = seg(tf, 5.3, 5.5)
    if sl > 0:
        sc = ob(sl)
        body += (f'<g transform="translate(540,1400) scale({sc:.3f}) translate(-540,-1400)">'
                 f'<line x1="465" y1="1472" x2="615" y2="1328" stroke="{RED}" stroke-width="16" stroke-linecap="round"/></g>')
        body += f'<text x="230" y="1420" font-size="30" letter-spacing="7" fill="{RED}" opacity="{io(seg(tf, 5.6, 5.9)):.3f}" {TXT}>THE LEAP</text>'
    # CTA
    cta = io(seg(tf, 9.2, 9.7)) * (1 - io(seg(t, T_OUT, T_OUT + 0.5)))
    if cta > 0:
        body += (f'<g opacity="{cta:.3f}">'
                 f'<text x="540" y="1680" text-anchor="middle" font-size="64" font-weight="bold" fill="{LES["text"]}" {TXT}>Which one fooled you?</text>'
                 f'<text x="540" y="1744" text-anchor="middle" font-size="42" font-style="italic" fill="{LES["accent"]}" {TXT}>comment below</text></g>')
    return body

# ---------------- Burt across the whole video ----------------
def burt_long(t):
    bob = 9 * math.sin(2 * math.pi * t / 2.6)
    hover = (850, 760)
    if T_DSK - 1.5 <= t < T_S3 + 0.9:
        hover = (880, 1095)   # desk scene: stay clear of the window
    def seg_pose(tl, hx, hy):
        if tl < 1.3:  return (hx, hy + bob, -8, "deadpan", "idle", False)
        if tl < 4.3:  return (hx, hy + bob, -8, "shocked", "up", False)
        if tl < 6.2:  return (hx, hy + 40 + bob, -4, "facepalm_face", "facepalm", False)
        if tl < 6.9:
            fp = io(seg(tl, 6.2, 6.9))
            return (lerp(hx, 880, fp), lerp(hy + 40, 1600, fp) + bob * (1 - fp), -4 * (1 - fp), "deadpan", "point", True)
        if tl < 9.4:  return (880, 1600 + 4 * math.sin(2 * math.pi * t / 2.6), 0, "deadpan", "point", True)
        fp = oc(seg(tl, 9.4, 9.8))
        return (lerp(880, hx, fp), lerp(1600, hy, fp), -8 * fp, "deadpan", "idle", False)
    if t < T_MUS:
        fp = oc(seg(t, 0.6, 1.5))
        if t < 0.6: return (-200, 320, -14, "deadpan", "idle", False)
        return (lerp(-160, 850, fp), lerp(380, 760, fp), -14 * (1 - fp) - 8, "deadpan", "idle", False)
    if t < T_S1:
        tl = t - T_MUS - 2.0
        if tl < 0: return (850, 760 + bob, -8, "deadpan", "idle", False)
        return seg_pose(tl, 850, 760)
    if t < T_CRT:   # slide 1: fixed, world moves under him
        wob = 4 * math.sin(2 * math.pi * (t - T_S1) / 0.9)
        return (850, 760 + bob, -8 + wob, "deadpan", "idle", False)
    if t < T_S2:
        return seg_pose(t - T_CRT, 850, 760)
    if t < T_DSK:   # slide 2: drift toward the desk hover point
        wob = 4 * math.sin(2 * math.pi * (t - T_S2) / 0.9)
        dp = io(seg(t, T_S2, T_S2 + 1.5))
        return (lerp(850, 880, dp), lerp(760, 1095, dp) + bob, -8 + wob, "deadpan", "idle", False)
    if t < T_S3:
        return seg_pose(t - T_DSK, 880, 1095)
    if t < T_FIN:   # slide 3: drift back up
        wob = 4 * math.sin(2 * math.pi * (t - T_S3) / 0.9)
        dp = io(seg(t, T_S3, T_S3 + 1.5))
        return (lerp(880, 850, dp), lerp(1095, 760, dp) + bob, -8 + wob, "deadpan", "idle", False)
    if t < T_OUT:
        tf = t - T_FIN
        if tf < 4.4:  return (850, 760 + bob, -8, "deadpan", "idle", False)
        if tf < 5.1:
            fp = io(seg(tf, 4.4, 5.1))
            return (lerp(850, 860, fp), lerp(760, 1420, fp) + bob * (1 - fp), -4 * (1 - fp), "deadpan", "point", True)
        if tf < 8.8:  return (860, 1420 + 4 * math.sin(2 * math.pi * t / 2.6), 0, "deadpan", "point", True)
        fp = oc(seg(tf, 8.8, 9.3))
        return (lerp(860, 850, fp), lerp(1420, 900, fp) + bob * fp, -6 * fp, "smug", "idle", False)
    # exit right during the outro
    fp = io(seg(t, T_OUT + 0.2, T_OUT + 1.0))
    if fp >= 1: return None
    return (lerp(850, 1360, fp), 900 + bob - 260 * fp, -8 - 14 * fp, "smug", "idle", False)

# ---------------- master frame ----------------
def frame(t):
    body = ""
    if t < T_MUS:
        body += finale_wall(LES)
        body += title_card(oc(seg(t, 0.05, 0.5)) * (1 - io(seg(t, T_MUS - 0.35, T_MUS))), sub_a=oc(seg(t, 0.5, 0.9)))
    elif t < T_S1:
        body += museum_seg(t)
    elif t < T_CRT:
        body += cross_slide(t, T_S1, museum_lesson_final, lambda tt, par: cv.warm_court(WARM, 99, 0, 0, parallax=par))
    elif t < T_S2:
        body += court_seg(t)
    elif t < T_DSK:
        body += cross_slide(t, T_S2, court_lesson_final, lambda tt, par: dv.warm_desk(WARM, 99, 0, 0, parallax=par, zt=tt))
    elif t < T_S3:
        body += desk_seg(t)
    elif t < T_FIN:
        body += cross_slide(t, T_S3, desk_lesson_final, lambda tt, par: f'<g transform="translate(0,{par[0]})">{finale_wall(LES)}</g>')
    elif t < T_OUT:
        body += finale(t)
    else:
        body += finale_wall(LES)
        fade = 1 - io(seg(t, T_OUT, T_OUT + 1.0))
        body += f'<g opacity="{fade:.3f}">{finale(T_OUT - 0.01 - T_FIN + T_FIN)}</g>' if False else ""
        body += title_card(io(seg(t, T_OUT + 1.2, T_OUT + 2.2)))
    bs = burt_long(t)
    if bs:
        x, y, rot, face, arms, mirror = bs
        wang = 13 * math.sin(2 * math.pi * 11 * t)
        clip, bee = burt(face, arms, "lv", wing_ang=wang)
        sx = -1.05 if mirror else 1.05
        body += f'<defs>{clip}</defs><g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sx},1.05)">{bee}</g>'
    return f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg"><rect width="{W}" height="{H}" fill="{LES["floor"]}"/>{body}</svg>'

if __name__ == "__main__":
    import cairosvg
    os.makedirs(os.path.join(HERE, "vframes"), exist_ok=True)
    a, b = int(sys.argv[1]), int(sys.argv[2])
    width = int(sys.argv[3]) if len(sys.argv) > 3 else 1080
    for i in range(a, b):
        cairosvg.svg2png(bytestring=frame(i / FPS).encode(), write_to=os.path.join(HERE, "vframes", f"f{i:04d}.png"), output_width=width)
    print(f"rendered {a}..{b-1} @{width}")
