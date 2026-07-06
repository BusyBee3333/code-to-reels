#!/usr/bin/env python3
"""Burton Method — Study desk 'Six Hours' scene generator.
Same architecture as museum_scene.py. 9:16, 1080x1920. Night study room:
window with moon, poster, hanging lamp, a desk piled with books — and a second,
SLEEPING Burt at the desk (the pose the skill flagged as not-yet-designed).

The argument (from the feasibility lesson): "I studied for six hours… so I'm
definitely improving." Flaw family: equivocation (time at desk ≠ studying).
Takeaway: time is not focus.
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "burton-motion-videos", "scripts"))
import museum_scene as ms
from burt_poses_ext import burt, zzz

W, H = 1080, 1920
PAL, RED_MUTED = ms.PAL, ms.RED_MUTED

# desk prop constants (fixed — props don't ride the palette lerp)
DESK, DESK_D = "#8A5E3C", "#6E4527"
BOOK1, BOOK2, BOOK3 = "#B23A48", "#5E6C88", "#D9B36A"
CLOCK_FACE, CLOCK_BODY = "#FFF6E5", "#CC6B52"
MUG = "#F5B95F"
PAPER = "#FFF6E5"

DESK_TOP = 1290          # y of the desk surface
DESK_FRONT_H = 160       # front panel height

# ---------------- scene layers ----------------
def bg_layer(p, interior=True, moon_glow=1.0):
    """Night wall: window with moon (right), study poster (left), one pendant lamp."""
    s = f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
    s += f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
    s += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/>'
    s += f'<rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
    if not interior:
        return s
    # window, right: night sky + moon + stars
    s += (f'<rect x="620" y="560" width="360" height="440" rx="24" fill="#141D33"/>'
          f'<rect x="620" y="560" width="360" height="440" rx="24" fill="none" stroke="{p["wall2"]}" stroke-width="12"/>'
          f'<line x1="800" y1="566" x2="800" y2="994" stroke="{p["wall2"]}" stroke-width="8"/>'
          f'<line x1="626" y1="780" x2="974" y2="780" stroke="{p["wall2"]}" stroke-width="8"/>')
    s += (f'<circle cx="900" cy="660" r="42" fill="#FFF6E5" opacity="{0.95*moon_glow:.3f}"/>'
          f'<circle cx="884" cy="648" r="34" fill="#141D33"/>'   # crescent bite
          f'<circle cx="900" cy="660" r="70" fill="#FFF6E5" opacity="{0.10*moon_glow:.3f}"/>')
    for (sx, sy, sr) in ((680, 620, 4), (740, 700, 3), (700, 850, 3.5), (930, 880, 4), (860, 940, 3)):
        s += f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#FFF6E5" opacity="0.7"/>'
    # study poster, left: a score chart going up
    s += (f'<rect x="120" y="600" width="300" height="380" rx="14" fill="{p["wall2"]}"/>'
          f'<rect x="120" y="600" width="300" height="380" rx="14" fill="none" stroke="{p["haze"]}" stroke-width="6"/>'
          f'<text x="270" y="668" text-anchor="middle" font-size="30" letter-spacing="7" fill="{p["haze"]}" '
          f'font-family="Georgia, serif">THE PLAN</text>'
          f'<polyline points="170,900 240,860 300,880 370,760" fill="none" stroke="{p["accent"]}" stroke-width="9" '
          f'stroke-linecap="round" stroke-linejoin="round"/>'
          f'<circle cx="370" cy="760" r="12" fill="{p["accent"]}"/>')
    # one pendant lamp, left of center
    s += (f'<line x1="330" y1="100" x2="330" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
          f'<circle cx="330" cy="440" r="26" fill="{p["accent"]}"/>'
          f'<circle cx="330" cy="440" r="70" fill="{p["accent"]}" opacity="0.12"/>')
    # haze bands
    s += f'<rect y="990" width="{W}" height="180" fill="{p["haze"]}" opacity="0.18"/>'
    s += f'<rect y="1240" width="{W}" height="120" fill="{p["haze"]}" opacity="0.10"/>'
    return s

def sleeper(t=0.0, awake=False, spring=0.0):
    """Sleeping Burt behind the desk. Draw AFTER bg, BEFORE desk_layer (desk occludes
    his lower body). awake+spring animate the alarm startle (hop + shocked face)."""
    breathe = 1 + 0.018 * math.sin(2 * math.pi * t / 3.2)
    if awake:
        clip, bee = burt("shocked", "up", "ds", wing_ang=13 * math.sin(2 * math.pi * 11 * t))
        hop = -70 * math.sin(math.pi * min(1.0, spring))
        return (f'<defs>{clip}</defs>'
                f'<g transform="translate(500,{1210 + hop:.1f}) scale(1.1)">{bee}</g>')
    clip, bee = burt("sleepy", "rest", "ds", wings_folded=True)
    return (f'<defs>{clip}</defs>'
            f'<g transform="translate(500,1218) rotate(9) scale(1.1,{1.1*breathe:.4f})">{bee}</g>')

def desk_layer(p, clock_ang=0.0, clock_jump=0.0, hands_spin=0.0, phone_on=False):
    """Desk + everything on it. The clock is the hero prop (alarm = interrupt)."""
    s = f'<ellipse cx="540" cy="1478" rx="330" ry="30" fill="#000000" opacity="0.22"/>'
    # desk: top slab + front panel + legs
    s += (f'<rect x="70" y="{DESK_TOP}" width="940" height="34" rx="10" fill="{DESK}"/>'
          f'<rect x="90" y="{DESK_TOP+34}" width="900" height="{DESK_FRONT_H}" fill="{DESK_D}"/>'
          f'<rect x="120" y="{DESK_TOP+34+DESK_FRONT_H}" width="34" height="{1460-DESK_TOP-34-DESK_FRONT_H}" fill="{DESK}"/>'
          f'<rect x="926" y="{DESK_TOP+34+DESK_FRONT_H}" width="34" height="{1460-DESK_TOP-34-DESK_FRONT_H}" fill="{DESK}"/>'
          f'<rect x="330" y="{DESK_TOP+70}" width="420" height="88" rx="10" fill="{DESK}" opacity="0.55"/>'  # drawer
          f'<circle cx="540" cy="{DESK_TOP+114}" r="10" fill="{ms.BRASS}"/>')
    # book stack, left
    bx, by = 150, DESK_TOP - 26
    s += (f'<rect x="{bx}" y="{by}" width="200" height="26" rx="8" fill="{BOOK1}"/>'
          f'<rect x="{bx+14}" y="{by-26}" width="186" height="26" rx="8" fill="{BOOK2}"/>'
          f'<rect x="{bx+4}" y="{by-52}" width="176" height="26" rx="8" fill="{BOOK3}"/>'
          f'<text x="{bx+96}" y="{by-58}" text-anchor="middle" font-size="22" letter-spacing="5" fill="{PAPER}" '
          f'font-family="Georgia, serif" opacity="0"> </text>')
    # open book in front of the sleeper
    s += (f'<path d="M 400,{DESK_TOP-4} Q 470,{DESK_TOP-30} 540,{DESK_TOP-6} Q 610,{DESK_TOP-30} 680,{DESK_TOP-4} '
          f'L 680,{DESK_TOP+2} Q 610,{DESK_TOP-18} 540,{DESK_TOP+4} Q 470,{DESK_TOP-18} 400,{DESK_TOP+2} Z" fill="{PAPER}"/>'
          f'<line x1="540" y1="{DESK_TOP-6}" x2="540" y2="{DESK_TOP+4}" stroke="#CBBA96" stroke-width="4"/>')
    # mug, right
    s += (f'<rect x="840" y="{DESK_TOP-62}" width="70" height="62" rx="12" fill="{MUG}"/>'
          f'<path d="M 910,{DESK_TOP-48} q 34,4 0,34" fill="none" stroke="{MUG}" stroke-width="12"/>'
          f'<ellipse cx="875" cy="{DESK_TOP-62}" rx="35" ry="9" fill="{DESK_D}" opacity="0.5"/>')
    # phone, face-down near the mug (a small temptation)
    ph_glow = f'<rect x="742" y="{DESK_TOP-16}" width="74" height="8" rx="4" fill="{PAL["warm"]["accent"]}" opacity="0.9"/>' if phone_on else ""
    s += f'<rect x="738" y="{DESK_TOP-20}" width="82" height="20" rx="8" fill="#3D4E6C"/>' + ph_glow
    # alarm clock, right-of-center — the hero prop
    cx_, cy_ = 700, DESK_TOP - 78
    hr = 34 + hands_spin * 360 * 2.0
    mn = 120 + hands_spin * 360 * 6.0
    s += (f'<g transform="translate({cx_},{cy_ + clock_jump:.1f}) rotate({clock_ang:.1f})">'
          f'<circle cx="0" cy="0" r="52" fill="{CLOCK_BODY}"/>'
          f'<circle cx="0" cy="0" r="40" fill="{CLOCK_FACE}"/>'
          f'<circle cx="-30" cy="-40" r="12" fill="{CLOCK_BODY}"/><circle cx="30" cy="-40" r="12" fill="{CLOCK_BODY}"/>'
          f'<rect x="-4" y="-58" width="8" height="12" rx="4" fill="{DESK_D}"/>'
          f'<line x1="0" y1="0" x2="{18*math.sin(math.radians(hr)):.1f}" y2="{-18*math.cos(math.radians(hr)):.1f}" '
          f'stroke="#3D4E6C" stroke-width="6" stroke-linecap="round"/>'
          f'<line x1="0" y1="0" x2="{28*math.sin(math.radians(mn)):.1f}" y2="{-28*math.cos(math.radians(mn)):.1f}" '
          f'stroke="#3D4E6C" stroke-width="4" stroke-linecap="round"/>'
          f'<circle cx="0" cy="0" r="4" fill="{CLOCK_BODY}"/>'
          f'<rect x="-10" y="46" width="20" height="10" rx="5" fill="{DESK_D}"/></g>')
    return s

def clock_rings(a):
    """Ring arcs around the clock during the alarm."""
    if a <= 0:
        return ""
    cx_, cy_ = 700, DESK_TOP - 78
    return (f'<g opacity="{a:.3f}" stroke="#1B2740" stroke-width="9" fill="none" stroke-linecap="round">'
            f'<path d="M {cx_-84},{cy_-56} a 90,90 0 0 1 24,-34"/>'
            f'<path d="M {cx_+60},{cy_-90} a 90,90 0 0 1 24,34"/>'
            f'<path d="M {cx_-108},{cy_-20} a 120,120 0 0 1 14,-44"/>'
            f'<path d="M {cx_+94},{cy_-64} a 120,120 0 0 1 14,44"/></g>')

def fg_layer(p):
    """Foreground: crumpled paper balls on the floor (the study casualties)."""
    s = ""
    for (px_, py_, pr_) in ((220, 1610, 34), (330, 1680, 26), (860, 1650, 30)):
        s += (f'<circle cx="{px_}" cy="{py_}" r="{pr_}" fill="{PAPER}"/>'
              f'<path d="M {px_-pr_*0.5},{py_-pr_*0.2} q {pr_*0.4},{-pr_*0.5} {pr_},0 q {-pr_*0.3},{pr_*0.5} {-pr_},0 Z" '
              f'fill="#CBBA96" opacity="0.6"/>'
              f'<ellipse cx="{px_}" cy="{py_+pr_+6}" rx="{pr_*1.1}" ry="8" fill="#000000" opacity="0.15"/>')
    return s

def headline(lines, p, y0=200, size=86, sub=None):
    s = ""
    for i, ln in enumerate(lines):
        s += (f'<text x="540" y="{y0 + i*(size+18)}" text-anchor="middle" font-size="{size}" '
              f'font-weight="bold" fill="{p["text"]}" font-family="Georgia, serif">{ln}</text>')
    if sub:
        s += (f'<text x="540" y="{y0 + len(lines)*(size+18) + 6}" text-anchor="middle" font-size="44" '
              f'fill="{p["accent"]}" font-family="Georgia, serif" font-style="italic">{sub}</text>')
    return s

def argument_block(p):
    """The argument written on the wall. One red mark only."""
    s = (f'<text x="230" y="760" font-size="62" fill="{p["text"]}" '
         f'font-family="Georgia, serif">Six hours at the desk.</text>')
    s += (f'<line x1="266" y1="808" x2="266" y2="936" stroke="{p["text"]}" stroke-width="7" opacity="0.5"/>'
          f'<path d="M 248,928 L 266,958 L 284,928 Z" fill="{p["text"]}" opacity="0.5"/>'
          f'<line x1="222" y1="922" x2="312" y2="830" stroke="{RED_MUTED}" stroke-width="12" stroke-linecap="round"/>')
    s += (f'<text x="348" y="890" font-size="30" letter-spacing="7" fill="{RED_MUTED}" '
          f'font-family="Georgia, serif">THE LEAP</text>')
    s += (f'<text x="230" y="1046" font-size="62" fill="{p["text"]}" opacity="0.4" '
          f'font-family="Georgia, serif">…six hours of studying.</text>')
    s += (f'<g transform="translate(230,1180) skewX(-8)"><text x="0" y="0" font-size="46" fill="{p["accent"]}" '
          f'font-family="Georgia, serif">time is not focus.</text></g>')
    return s

def claim_card():
    return (f'<rect x="110" y="170" width="860" height="360" rx="28" fill="#FFF6E5" opacity="0.96"/>'
            f'<path d="M 430,530 L 480,530 L 430,600 Z" fill="#FFF6E5" opacity="0.96"/>'
            f'<text x="180" y="248" font-size="27" letter-spacing="6" fill="#9A8A6E" font-family="Georgia, serif">THE STUDENT’S CLAIM</text>'
            f'<text x="180" y="330" font-size="54" fill="#1B2740" font-family="Georgia, serif">“I studied for six hours…</text>'
            f'<text x="180" y="404" font-size="54" fill="#1B2740" font-family="Georgia, serif">so I’m definitely</text>'
            f'<text x="180" y="478" font-size="54" fill="#1B2740" font-family="Georgia, serif">improving.”</text>')

# ---------------- beats ----------------
def build_beat(n):
    if n == 1:  # HOOK
        p = PAL["warm"]
        clip, bee = burt("deadpan", "idle", "d1")
        body = (bg_layer(p) + sleeper(t=0.8) + desk_layer(p) + zzz(0.55, 565, 1030) + fg_layer(p) +
                f'<defs>{clip}</defs><g transform="translate(880,1095) scale(1.0) rotate(-8)">{bee}</g>' +
                headline(["Can you spot", "the flaw?"], p, 210, 96))
        label = "Beat 1 · HOOK — night desk, Burt asleep mid-'study session'"
    elif n == 2:  # CLAIM
        p = PAL["cool"]
        clip, bee = burt("shocked", "up", "d2")
        body = (bg_layer(p) + sleeper(t=2.9) + desk_layer(p) + zzz(2.6, 565, 1030) + fg_layer(p) + claim_card() +
                f'<defs>{clip}</defs><g transform="translate(890,1100) scale(1.0)">{bee}</g>')
        label = "Beat 2 · CLAIM — 'six hours', Zzz still rising, Burt jaw-drops"
    elif n == 3:  # INTERRUPT — the alarm goes off
        p = PAL["invert"]
        clip, bee = burt("facepalm_face", "facepalm", "d3")
        body = (bg_layer(p, moon_glow=0.4) + sleeper(t=6.0, awake=True, spring=0.6) +
                desk_layer(p, clock_ang=-8, clock_jump=-26, hands_spin=0.35) + clock_rings(1.0) + fg_layer(p) +
                f'<defs>{clip}</defs><g transform="translate(880,1100) scale(1.0)">{bee}</g>' +
                headline(["WAKE UP."], p, 280, 120))
        label = "Beat 3 · INTERRUPT — alarm rings, sleeper springs awake, facepalm"
    elif n == 4:  # LESSON
        p = PAL["lesson"]
        clip, bee = burt("deadpan", "point", "d4")
        mini = (sleeper(t=0.0) + desk_layer(p) )
        body = (bg_layer(p, interior=False) + ms.spotlight(p, alpha=0.07, pool=False) +
                f'<g transform="translate(60,1050) scale(0.52)">{mini}</g>' +
                argument_block(p) +
                headline(["Attack the leap."], p, 320, 96) +
                f'<defs>{clip}</defs><g transform="translate(880,1600) scale(-1,1)">{bee}</g>')
        label = "Beat 4 · LESSON — the argument on the wall, one red slash"
    else:  # CTA
        p = PAL["warm"]
        clip, bee = burt("smug", "idle", "d5")
        body = (bg_layer(p) + sleeper(t=0.8) + desk_layer(p) + zzz(0.55, 565, 1030) + fg_layer(p) +
                f'<defs>{clip}</defs><g transform="translate(880,1095) scale(1.0) rotate(-8)">{bee}</g>' +
                headline(["Comment your real hours."], p, 210, 74, sub="be honest"))
        label = "Beat 5 · CTA — smug Burt, frame matches Beat 1"
    svg = (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
           f'<rect width="{W}" height="{H}" fill="{PAL["warm"]["floor"]}"/>{body}</svg>')
    return svg, label

if __name__ == "__main__":
    import cairosvg
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    for i in range(1, 6):
        svg, label = build_beat(i)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(here, f"beat{i}.png"), output_width=540)
        print("built", i, "-", label)
    thumbs = [Image.open(os.path.join(here, f"beat{i}.png")) for i in range(1, 6)]
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (tw*5 + 120, th + 150), "#FDF8EE")
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(thumbs):
        sheet.paste(im, (20 + i*(tw+20), 20))
        d.text((20 + i*(tw+20), th + 40), f"Beat {i+1}", fill="#3D4E6C")
    sheet.save(os.path.join(here, "desk-beat-boards.png"))
    print("contact sheet saved")
