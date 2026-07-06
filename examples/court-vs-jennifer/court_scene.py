#!/usr/bin/env python3
"""Burton Method — Courtroom 'The People vs. Jennifer' scene generator.
Same architecture as museum_scene.py: every element is a function of palette/params,
so approval stills and animation frames come from the same code. 9:16, 1080x1920.

The argument (course franchise example): "The ice cream is gone… so Jennifer must
have eaten it." Flaw family: ignoring alternatives. Takeaway: gone is not guilty.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "burton-motion-videos", "scripts"))
import museum_scene as ms
from burt_poses_ext import burt

W, H = 1080, 1920
PAL, RED_MUTED = ms.PAL, ms.RED_MUTED

# court prop constants (fixed like URN/PED — props don't ride the palette lerp)
WOOD, WOOD_D = "#8A5E3C", "#6E4527"
TUB, TUB_BAND, TUB_IN = "#F5A9A0", "#FFF6E5", "#6E4527"
BRASS = ms.BRASS
FLAG, FLAG_GOLD = "#3D4E6C", "#D9B36A"

# ---------------- scene layers ----------------
def bg_layer(p, interior=True):
    """Paneled wall, judge bench (left), flag (right), pendant lamps, haze."""
    s = f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
    s += f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
    s += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/>'
    s += f'<rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
    if not interior:
        return s
    # wall paneling (vertical strips between wainscot and cornice)
    for px_ in (120, 360, 600, 840):
        s += f'<rect x="{px_}" y="560" width="14" height="520" rx="7" fill="{p["wall2"]}" opacity="0.75"/>'
    s += bench(p)
    s += flag(p)
    # pendant lamps + glow blooms (courtroom globes)
    for lx in (330, 750):
        s += f'<line x1="{lx}" y1="100" x2="{lx}" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
        s += f'<circle cx="{lx}" cy="440" r="26" fill="{p["accent"]}"/>'
        s += f'<circle cx="{lx}" cy="440" r="70" fill="{p["accent"]}" opacity="0.12"/>'
    # atmosphere haze bands
    s += f'<rect y="990" width="{W}" height="180" fill="{p["haze"]}" opacity="0.18"/>'
    s += f'<rect y="1240" width="{W}" height="120" fill="{p["haze"]}" opacity="0.10"/>'
    return s

def bench(p, gavel_ang=0.0, gavel_lift=0.0):
    """Judge bench, left-back, standing on the floor line. Gavel rests on the ledge;
    gavel_ang/lift animate the bang (rotation about the handle butt)."""
    s = (f'<rect x="30" y="900" width="400" height="560" fill="{WOOD}"/>'
         f'<rect x="30" y="900" width="400" height="26" fill="{WOOD_D}"/>'
         f'<rect x="14" y="856" width="432" height="52" rx="10" fill="{WOOD_D}"/>'   # ledge
         f'<rect x="66" y="980" width="150" height="200" rx="12" fill="{WOOD_D}" opacity="0.45"/>'
         f'<rect x="244" y="980" width="150" height="200" rx="12" fill="{WOOD_D}" opacity="0.45"/>'
         f'<circle cx="230" cy="1300" r="52" fill="{BRASS}" opacity="0.9"/>'          # seal
         f'<circle cx="230" cy="1300" r="36" fill="{WOOD}"/>'
         f'<circle cx="230" cy="1300" r="18" fill="{BRASS}"/>')
    # gavel: block on ledge + mallet (rotates about handle butt at (150,846))
    s += f'<rect x="270" y="830" width="90" height="18" rx="6" fill="{WOOD_D}"/>'     # sound block
    s += (f'<g transform="translate(150,846) rotate({gavel_ang:.1f}) translate(0,{-gavel_lift:.1f})">'
          f'<rect x="0" y="-10" width="130" height="14" rx="7" fill="{WOOD_D}"/>'      # handle
          f'<rect x="118" y="-38" width="44" height="66" rx="14" fill="{WOOD}"/>'      # head
          f'<rect x="118" y="-38" width="44" height="12" rx="6" fill="{BRASS}"/>'
          f'<rect x="118" y="16" width="44" height="12" rx="6" fill="{BRASS}"/></g>')
    return s

def flag(p, sway=0.0):
    """Flag on a pole, right side, resting on the floor."""
    return (f'<g transform="rotate({sway:.2f} 906 1460)">'
            f'<rect x="899" y="620" width="14" height="840" rx="7" fill="{WOOD_D}"/>'
            f'<circle cx="906" cy="606" r="16" fill="{BRASS}"/>'
            f'<path d="M 899,650 C 800,680 790,760 806,860 C 816,930 800,1010 786,1060 L 899,1040 Z" fill="{FLAG}"/>'
            f'<path d="M 806,860 C 816,930 800,1010 786,1060 L 899,1040 L 899,980 C 850,1000 820,940 806,860 Z" fill="{FLAG}" opacity="0.6"/>'
            f'<path d="M 786,1060 L 899,1040 L 899,1064 L 782,1086 Z" fill="{FLAG_GOLD}"/>'
            f'<ellipse cx="906" cy="1462" rx="60" ry="14" fill="#000000" opacity="0.18"/></g>')

def tub_shape(spoon=True):
    """The evidence: an empty ice-cream tub. Base at (540,1060), same footprint as the urn
    so it swaps cleanly onto museum_scene.pedestal_shape()."""
    s = (f'<path d="M 468,880 L 612,880 L 596,1060 L 484,1060 Z" fill="{TUB}"/>'
         f'<ellipse cx="540" cy="880" rx="72" ry="20" fill="{TUB_IN}"/>'              # open top (empty!)
         f'<ellipse cx="540" cy="880" rx="72" ry="20" fill="none" stroke="{TUB_BAND}" stroke-width="7"/>'
         f'<path d="M 474,922 L 606,922 L 600,986 L 480,986 Z" fill="{TUB_BAND}"/>'    # label band
         f'<text x="540" y="962" text-anchor="middle" font-size="26" letter-spacing="5" '
         f'fill="{TUB_IN}" font-family="Georgia, serif">ICE CREAM</text>'
         f'<ellipse cx="540" cy="1060" rx="58" ry="10" fill="{TUB_IN}" opacity="0.35"/>')
    if spoon:
        s += (f'<g transform="rotate(24 566 880)"><rect x="560" y="770" width="12" height="120" rx="6" fill="{BRASS}"/>'
              f'<ellipse cx="566" cy="762" rx="16" ry="22" fill="{BRASS}"/></g>')
    # one melted drip on the pedestal top, dried
    s += f'<path d="M 612,1082 q 14,4 10,22 q -4,14 -18,8 q -10,-6 -2,-18 Z" fill="{TUB}" opacity="0.8"/>'
    return s

def mid_layer(p, tub_tilt=0.0, shadow=True):
    """Midground: the museum pedestal (reused — it's the house evidence stand) + tub."""
    s = f'<ellipse cx="540" cy="1462" rx="240" ry="34" fill="#000000" opacity="0.25"/>' if shadow else \
        f'<ellipse cx="540" cy="1468" rx="190" ry="22" fill="#000000" opacity="0.18"/>'
    s += ms.pedestal_shape()
    s += (f'<rect x="474" y="1230" width="132" height="76" rx="8" fill="{BRASS}"/>'
          f'<text x="540" y="1276" text-anchor="middle" font-size="24" letter-spacing="5" fill="#8A6B34" '
          f'font-family="Georgia, serif">EXHIBIT A</text>')
    s += f'<g transform="rotate({tub_tilt:.2f} 540 1060)">{tub_shape()}</g>'
    return s

def fg_layer(p):
    """Foreground: the bar of the court — low rail with balusters."""
    s = ""
    for px_ in (140, 940):
        s += (f'<rect x="{px_-10}" y="1600" width="20" height="200" fill="{WOOD}"/>'
              f'<circle cx="{px_}" cy="1588" r="20" fill="{WOOD_D}"/>')
    for bx in (300, 460, 620, 780):
        s += f'<rect x="{bx-7}" y="1650" width="14" height="150" rx="7" fill="{WOOD}" opacity="0.9"/>'
    s += f'<rect x="130" y="1622" width="820" height="26" rx="13" fill="{WOOD_D}"/>'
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
    """The argument written on the courtroom wall. One red mark only."""
    s = (f'<text x="230" y="760" font-size="62" fill="{p["text"]}" '
         f'font-family="Georgia, serif">The ice cream is gone.</text>')
    s += (f'<line x1="266" y1="808" x2="266" y2="936" stroke="{p["text"]}" stroke-width="7" opacity="0.5"/>'
          f'<path d="M 248,928 L 266,958 L 284,928 Z" fill="{p["text"]}" opacity="0.5"/>'
          f'<line x1="222" y1="922" x2="312" y2="830" stroke="{RED_MUTED}" stroke-width="12" stroke-linecap="round"/>')
    s += (f'<text x="348" y="890" font-size="30" letter-spacing="7" fill="{RED_MUTED}" '
          f'font-family="Georgia, serif">THE LEAP</text>')
    s += (f'<text x="230" y="1046" font-size="62" fill="{p["text"]}" opacity="0.4" '
          f'font-family="Georgia, serif">…Jennifer ate it.</text>')
    s += (f'<g transform="translate(230,1180) skewX(-8)"><text x="0" y="0" font-size="46" fill="{p["accent"]}" '
          f'font-family="Georgia, serif">gone is not guilty.</text></g>')
    return s

def claim_card():
    return (f'<rect x="110" y="170" width="860" height="360" rx="28" fill="#FFF6E5" opacity="0.96"/>'
            f'<path d="M 430,530 L 480,530 L 430,600 Z" fill="#FFF6E5" opacity="0.96"/>'
            f'<text x="180" y="248" font-size="27" letter-spacing="6" fill="#9A8A6E" font-family="Georgia, serif">THE PROSECUTION’S CLAIM</text>'
            f'<text x="180" y="330" font-size="54" fill="#1B2740" font-family="Georgia, serif">“The ice cream is gone…</text>'
            f'<text x="180" y="404" font-size="54" fill="#1B2740" font-family="Georgia, serif">so Jennifer must have</text>'
            f'<text x="180" y="478" font-size="54" fill="#1B2740" font-family="Georgia, serif">eaten it.”</text>')

# ---------------- beats ----------------
def build_beat(n):
    if n == 1:  # HOOK
        p = PAL["warm"]
        clip, bee = burt("deadpan", "idle", "c1")
        body = (bg_layer(p) + ms.spotlight(p) + mid_layer(p) + fg_layer(p) +
                f'<g transform="translate(850,760) scale(1.05) rotate(-8)">{bee}</g>' +
                headline(["Can you spot", "the flaw?"], p, 210, 96))
        label = "Beat 1 · HOOK — courtroom assembles, Burt flies in"
    elif n == 2:  # CLAIM
        p = PAL["cool"]
        clip, bee = burt("shocked", "up", "c2")
        body = (bg_layer(p) + ms.spotlight(p, alpha=0.10) + mid_layer(p) + fg_layer(p) + claim_card() +
                f'<g transform="translate(860,820) scale(1.05)">{bee}</g>')
        label = "Beat 2 · CLAIM — the prosecution's leap, Burt jaw-drops"
    elif n == 3:  # INTERRUPT — gavel bang, OBJECTION.
        p = PAL["invert"]
        clip, bee = burt("facepalm_face", "facepalm", "c3")
        wob = ('<path d="M 420,840 L 396,804" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>'
               '<path d="M 540,816 L 540,772" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>'
               '<path d="M 660,840 L 684,804" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>')
        body = (bg_layer_flip(p, gavel_ang=-34, gavel_lift=26) + mid_layer(p, tub_tilt=-5) + wob + fg_layer(p) +
                f'<g transform="translate(850,820) scale(1.05)">{bee}</g>' +
                headline(["OBJECTION."], p, 280, 120))
        label = "Beat 3 · INTERRUPT — palette flip, gavel mid-bang, facepalm"
    elif n == 4:  # LESSON
        p = PAL["lesson"]
        clip, bee = burt("deadpan", "point", "c4")
        body = (bg_layer(p, interior=False) + ms.spotlight(p, alpha=0.07, pool=False) +
                f'<g transform="translate(-5,795) scale(0.62)">{mid_layer(p, shadow=False)}</g>' +
                argument_block(p) +
                headline(["Attack the leap."], p, 320, 96) +
                f'<g transform="translate(880,1600) scale(-1,1)">{bee}</g>')
        label = "Beat 4 · LESSON — the argument on the wall, one red slash"
    else:  # CTA
        p = PAL["warm"]
        clip, bee = burt("smug", "idle", "c5")
        body = (bg_layer(p) + ms.spotlight(p) + mid_layer(p) + fg_layer(p) +
                f'<g transform="translate(850,760) scale(1.05) rotate(-8)">{bee}</g>' +
                headline(["Comment your verdict."], p, 210, 78, sub="acquit or convict"))
        label = "Beat 5 · CTA — smug Burt, frame matches Beat 1"
    svg = (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
           f'<defs>{clip}</defs><rect width="{W}" height="{H}" fill="{PAL["warm"]["floor"]}"/>{body}</svg>')
    return svg, label

def bg_layer_flip(p, gavel_ang=0.0, gavel_lift=0.0):
    """bg with an animated gavel (interrupt beat)."""
    s = f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
    s += f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
    s += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/>'
    s += f'<rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
    for px_ in (120, 360, 600, 840):
        s += f'<rect x="{px_}" y="560" width="14" height="520" rx="7" fill="{p["wall2"]}" opacity="0.75"/>'
    s += bench(p, gavel_ang=gavel_ang, gavel_lift=gavel_lift)
    s += flag(p, sway=2.0)
    for lx in (330, 750):
        s += f'<line x1="{lx}" y1="100" x2="{lx}" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
        s += f'<circle cx="{lx}" cy="440" r="26" fill="{p["accent"]}"/>'
        s += f'<circle cx="{lx}" cy="440" r="70" fill="{p["accent"]}" opacity="0.12"/>'
    s += f'<rect y="990" width="{W}" height="180" fill="{p["haze"]}" opacity="0.18"/>'
    s += f'<rect y="1240" width="{W}" height="120" fill="{p["haze"]}" opacity="0.10"/>'
    return s

if __name__ == "__main__":
    import cairosvg
    from PIL import Image, ImageDraw
    here = os.path.dirname(os.path.abspath(__file__))
    labels = []
    for i in range(1, 6):
        svg, label = build_beat(i)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(here, f"beat{i}.png"), output_width=540)
        labels.append(label)
        print("built", i, "-", label)
    thumbs = [Image.open(os.path.join(here, f"beat{i}.png")) for i in range(1, 6)]
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (tw*5 + 120, th + 150), "#FDF8EE")
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(thumbs):
        sheet.paste(im, (20 + i*(tw+20), 20))
        d.text((20 + i*(tw+20), th + 40), f"Beat {i+1}", fill="#3D4E6C")
    sheet.save(os.path.join(here, "court-beat-boards.png"))
    print("contact sheet saved")
