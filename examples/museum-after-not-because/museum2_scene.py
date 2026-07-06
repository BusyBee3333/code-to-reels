#!/usr/bin/env python3
"""Burton Method — Museum #2 'After, Not Because' scene generator.
Reuses the approved museum scene wholesale (zero new assets); only the argument
changes. Claim: "Attendance doubled after this urn arrived… so the urn did it."
Flaw family: correlation/causation (post hoc). Takeaway: after is not because.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "burton-motion-videos", "scripts"))
import museum_scene as ms
from burt_poses_ext import burt

W, H = 1080, 1920
PAL, RED_MUTED = ms.PAL, ms.RED_MUTED

def headline(lines, p, y0=200, size=86, sub=None):
    s = ""
    for i, ln in enumerate(lines):
        s += (f'<text x="540" y="{y0 + i*(size+18)}" text-anchor="middle" font-size="{size}" '
              f'font-weight="bold" fill="{p["text"]}" font-family="Georgia, serif">{ln}</text>')
    if sub:
        s += (f'<text x="540" y="{y0 + len(lines)*(size+18) + 6}" text-anchor="middle" font-size="44" '
              f'fill="{p["accent"]}" font-family="Georgia, serif" font-style="italic">{sub}</text>')
    return s

def claim_card():
    return (f'<rect x="110" y="170" width="860" height="360" rx="28" fill="#FFF6E5" opacity="0.96"/>'
            f'<path d="M 430,530 L 480,530 L 430,600 Z" fill="#FFF6E5" opacity="0.96"/>'
            f'<text x="180" y="248" font-size="27" letter-spacing="6" fill="#9A8A6E" font-family="Georgia, serif">THE CURATOR’S CLAIM</text>'
            f'<text x="180" y="330" font-size="54" fill="#1B2740" font-family="Georgia, serif">“Attendance doubled after</text>'
            f'<text x="180" y="404" font-size="54" fill="#1B2740" font-family="Georgia, serif">this urn arrived… so the</text>'
            f'<text x="180" y="478" font-size="54" fill="#1B2740" font-family="Georgia, serif">urn doubled attendance.”</text>')

def argument_block(p):
    s = (f'<text x="230" y="760" font-size="62" fill="{p["text"]}" '
         f'font-family="Georgia, serif">Attendance doubled after.</text>')
    s += (f'<line x1="266" y1="808" x2="266" y2="936" stroke="{p["text"]}" stroke-width="7" opacity="0.5"/>'
          f'<path d="M 248,928 L 266,958 L 284,928 Z" fill="{p["text"]}" opacity="0.5"/>'
          f'<line x1="222" y1="922" x2="312" y2="830" stroke="{RED_MUTED}" stroke-width="12" stroke-linecap="round"/>')
    s += (f'<text x="348" y="890" font-size="30" letter-spacing="7" fill="{RED_MUTED}" '
          f'font-family="Georgia, serif">THE LEAP</text>')
    s += (f'<text x="230" y="1046" font-size="62" fill="{p["text"]}" opacity="0.4" '
          f'font-family="Georgia, serif">…doubled because of it.</text>')
    s += (f'<g transform="translate(230,1180) skewX(-8)"><text x="0" y="0" font-size="46" fill="{p["accent"]}" '
          f'font-family="Georgia, serif">after is not because.</text></g>')
    return s

def build_beat(n):
    if n == 1:
        p = PAL["warm"]
        clip, bee = burt("deadpan", "idle", "m1")
        body = (ms.bg_layer(p) + ms.spotlight(p) + ms.mid_layer(p) + ms.fg_layer(p) +
                f'<g transform="translate(850,760) scale(1.05) rotate(-8)">{bee}</g>' +
                headline(["Can you spot", "the flaw?"], p, 210, 96))
        label = "Beat 1 · HOOK — the approved museum, Burt flies in"
    elif n == 2:
        p = PAL["cool"]
        clip, bee = burt("shocked", "up", "m2")
        body = (ms.bg_layer(p) + ms.spotlight(p, alpha=0.10) + ms.mid_layer(p) + ms.fg_layer(p) + claim_card() +
                f'<g transform="translate(860,820) scale(1.05)">{bee}</g>')
        label = "Beat 2 · CLAIM — the curator's post hoc, Burt jaw-drops"
    elif n == 3:
        p = PAL["invert"]
        clip, bee = burt("facepalm_face", "facepalm", "m3")
        wob = ('<path d="M 420,660 L 396,624" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>'
               '<path d="M 540,636 L 540,592" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>'
               '<path d="M 660,660 L 684,624" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>')
        body = (ms.bg_layer(p) + ms.mid_layer(p, urn_tilt=-5) + wob + ms.fg_layer(p) +
                f'<g transform="translate(850,820) scale(1.05)">{bee}</g>' +
                headline(["SOMETHING’S", "WRONG."], p, 250, 110))
        label = "Beat 3 · INTERRUPT — flip, urn wobble, facepalm"
    elif n == 4:
        p = PAL["lesson"]
        clip, bee = burt("deadpan", "point", "m4")
        body = (ms.bg_layer(p, interior=False) + ms.spotlight(p, alpha=0.07, pool=False) +
                f'<g transform="translate(-5,795) scale(0.62)">{ms.mid_layer(p, shadow=False)}</g>' +
                argument_block(p) +
                headline(["Attack the leap."], p, 320, 96) +
                f'<g transform="translate(880,1600) scale(-1,1)">{bee}</g>')
        label = "Beat 4 · LESSON — post hoc slashed on the wall"
    else:
        p = PAL["warm"]
        clip, bee = burt("smug", "idle", "m5")
        body = (ms.bg_layer(p) + ms.spotlight(p) + ms.mid_layer(p) + ms.fg_layer(p) +
                f'<g transform="translate(850,760) scale(1.05) rotate(-8)">{bee}</g>' +
                headline(["Comment a real reason."], p, 210, 74, sub="what else doubled it?"))
        label = "Beat 5 · CTA — smug Burt, loop frame"
    svg = (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
           f'<defs>{clip}</defs><rect width="{W}" height="{H}" fill="{PAL["warm"]["floor"]}"/>{body}</svg>')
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
    sheet.save(os.path.join(here, "museum2-beat-boards.png"))
    print("contact sheet saved")
