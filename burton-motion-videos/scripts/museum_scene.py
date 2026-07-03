#!/usr/bin/env python3
"""Burton Method — Museum 'Spot the Flaw' scene generator.
Python-driven SVG: every element is a function of beat/time, so the same code
that makes approval stills later makes every animation frame. 9:16, 1080x1920.
"""
W, H = 1080, 1920

# ---------------- palettes: the color journey ----------------
PAL = {
    "warm":   dict(wall="#2A3A5C", wall2="#243352", floor="#1F2C48", text="#FFF6E5",
                   accent="#F5B95F", spot="#FFD98E", haze="#3A4C74"),
    "cool":   dict(wall="#22304E", wall2="#1D2A46", floor="#182440", text="#DCE4F2",
                   accent="#8FA3C8", spot="#B8C6E2", haze="#2C3C60"),
    "invert": dict(wall="#F7EDD8", wall2="#EFE2C8", floor="#E8DCC0", text="#1B2740",
                   accent="#C2452D", spot="#FFFFFF", haze="#EFE2C8"),
    "lesson": dict(wall="#1B2740", wall2="#162036", floor="#131C30", text="#FFF6E5",
                   accent="#F5B95F", spot="#FFD98E", haze="#243352"),
}

URN, URN_D = "#E8833A", "#C4632A"
PED, PED_D = "#EADDC2", "#CBBA96"
ROPE, BRASS = "#B23A48", "#D9B36A"

# ---------------- Burt (inline rig, from approved character sheet v2) ----------------
def burt(face="deadpan", arms="idle", uid="b", wing_ang=0.0):
    lens = ('<rect x="-56" y="-52" width="50" height="44" rx="16" fill="#FFFFFF" opacity="0.55"/>'
            '<rect x="6" y="-52" width="50" height="44" rx="16" fill="#FFFFFF" opacity="0.55"/>')
    frames = ('<rect x="-56" y="-52" width="50" height="44" rx="16" fill="none" stroke="#3D4E6C" stroke-width="4.5"/>'
              '<rect x="6" y="-52" width="50" height="44" rx="16" fill="none" stroke="#3D4E6C" stroke-width="4.5"/>'
              '<path d="M -6,-32 L 6,-32" stroke="#3D4E6C" stroke-width="4.5" stroke-linecap="round"/>')
    blush = ('<circle cx="-52" cy="-8" r="8" fill="#F5A9A0" opacity="0.5"/>'
             '<circle cx="52" cy="-8" r="8" fill="#F5A9A0" opacity="0.5"/>')
    eyes_open = ('<ellipse cx="-31" cy="-28" rx="8.5" ry="10" fill="#3A342C"/>'
                 '<ellipse cx="31" cy="-28" rx="8.5" ry="10" fill="#3A342C"/>'
                 '<circle cx="-28" cy="-32" r="2.8" fill="#FFFFFF"/><circle cx="34" cy="-32" r="2.8" fill="#FFFFFF"/>')
    faces = {
        "deadpan": lens + eyes_open + frames +
            '<path d="M -42,-60 L -20,-60" stroke="#E8B96F" stroke-width="3.5" stroke-linecap="round"/>'
            '<path d="M 20,-60 L 42,-60" stroke="#E8B96F" stroke-width="3.5" stroke-linecap="round"/>'
            '<path d="M -8,-6 L 8,-6" stroke="#3A342C" stroke-width="3.5" stroke-linecap="round"/>' + blush,
        "shocked": lens +
            '<circle cx="-31" cy="-29" r="11.5" fill="#3A342C"/><circle cx="31" cy="-29" r="11.5" fill="#3A342C"/>'
            '<circle cx="-27" cy="-33" r="3.8" fill="#FFFFFF"/><circle cx="35" cy="-33" r="3.8" fill="#FFFFFF"/>' + frames +
            '<path d="M -42,-64 Q -31,-70 -20,-64" stroke="#E8B96F" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            '<path d="M 20,-64 Q 31,-70 42,-64" stroke="#E8B96F" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            '<ellipse cx="0" cy="-2" rx="5.5" ry="7" fill="#3A342C"/>' + blush,
        "smug": lens +
            '<path d="M -40,-26 A 9,9 0 0 0 -22,-26 Z" fill="#3A342C"/><path d="M 22,-26 A 9,9 0 0 0 40,-26 Z" fill="#3A342C"/>' + frames +
            '<path d="M -42,-60 L -20,-60" stroke="#E8B96F" stroke-width="3.5" stroke-linecap="round"/>'
            '<path d="M 20,-64 L 42,-58" stroke="#E8B96F" stroke-width="3.5" stroke-linecap="round"/>'
            '<path d="M -6,-6 Q 4,0 13,-10" stroke="#3A342C" stroke-width="3.5" fill="none" stroke-linecap="round"/>' + blush,
    }
    ant = {
        "default": ('<path d="M -24,-84 C -30,-104 -44,-110 -50,-118" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<path d="M 24,-84 C 30,-104 44,-110 50,-118" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<circle cx="-52" cy="-121" r="7.5" fill="#F5B95F"/><circle cx="52" cy="-121" r="7.5" fill="#F5B95F"/>'),
        "sprung":  ('<path d="M -22,-84 C -26,-106 -28,-116 -30,-128" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<path d="M 22,-84 C 26,-106 28,-116 30,-128" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<circle cx="-31" cy="-131" r="7.5" fill="#F5B95F"/><circle cx="31" cy="-131" r="7.5" fill="#F5B95F"/>'),
    }
    armsets = {
        "idle":     '<ellipse cx="-76" cy="24" rx="11" ry="17" fill="#F2C87E" transform="rotate(16 -76 24)"/>'
                    '<ellipse cx="76" cy="24" rx="11" ry="17" fill="#F2C87E" transform="rotate(-16 76 24)"/>',
        "point":    '<ellipse cx="-76" cy="24" rx="11" ry="17" fill="#F2C87E" transform="rotate(16 -76 24)"/>'
                    '<g transform="translate(58,14) rotate(-38)"><rect x="0" y="-9" width="62" height="18" rx="9" fill="#F2C87E"/>'
                    '<circle cx="66" cy="0" r="11" fill="#F2C87E"/><rect x="70" y="-4" width="14" height="8" rx="4" fill="#F2C87E"/></g>',
        "facepalm": '<ellipse cx="-76" cy="24" rx="11" ry="17" fill="#F2C87E" transform="rotate(16 -76 24)"/>'
                    '<g transform="translate(50,22) rotate(-110)">'
                    '<rect x="0" y="-9" width="58" height="18" rx="9" fill="#F2C87E" stroke="#C9A05C" stroke-width="3"/>'
                    '<circle cx="60" cy="0" r="12" fill="#F2C87E" stroke="#C9A05C" stroke-width="3"/></g>',
        "up":       '<ellipse cx="-78" cy="10" rx="11" ry="17" fill="#F2C87E" transform="rotate(40 -78 10)"/>'
                    '<ellipse cx="78" cy="10" rx="11" ry="17" fill="#F2C87E" transform="rotate(-40 78 10)"/>',
    }
    a = ant["sprung"] if face == "shocked" else ant["default"]
    wings = (f'<ellipse cx="-58" cy="-70" rx="36" ry="19" fill="#FFFFFF" opacity="0.7" stroke="#E8DFD0" stroke-width="2" transform="rotate({-32 - wing_ang} -58 -70)"/>'
             f'<ellipse cx="58" cy="-70" rx="36" ry="19" fill="#FFFFFF" opacity="0.7" stroke="#E8DFD0" stroke-width="2" transform="rotate({32 + wing_ang} 58 -70)"/>')
    body = (f'<ellipse cx="0" cy="0" rx="78" ry="88" fill="#FFE3A8"/>'
            f'<g clip-path="url(#bc{uid})"><rect x="-90" y="26" width="180" height="24" rx="12" fill="#5E6C88" opacity="0.9"/>'
            f'<rect x="-90" y="62" width="180" height="24" rx="12" fill="#5E6C88" opacity="0.9"/></g>'
            f'<path d="M 0,32 L -20,22 L -20,42 Z" fill="#3D4E6C"/><path d="M 0,32 L 20,22 L 20,42 Z" fill="#3D4E6C"/>'
            f'<circle cx="0" cy="32" r="5" fill="#5E6C88"/>')
    clip = f'<clipPath id="bc{uid}"><ellipse cx="0" cy="0" rx="78" ry="88"/></clipPath>'
    palm_face = faces["deadpan"] if face == "facepalm_face" else faces.get(face, faces["deadpan"])
    return clip, wings + a + body + armsets[arms] + palm_face

# ---------------- scene layers ----------------
def bg_layer(p, interior=True):
    """Background: wall, arches, paintings, atmosphere. interior=False = pushed-in wall shot."""
    s = f'<rect width="{W}" height="1450" fill="{p["wall"]}"/>'
    s += f'<rect y="1450" width="{W}" height="{H-1450}" fill="{p["floor"]}"/>'
    # wainscot + cornice
    s += f'<rect y="1160" width="{W}" height="14" fill="{p["wall2"]}"/>'
    s += f'<rect y="90" width="{W}" height="10" fill="{p["wall2"]}"/>'
    if not interior:
        return s
    # arched paintings
    for cx, pw in ((190, 200), (890, 200)):
        x0 = cx - pw//2
        s += (f'<path d="M {x0},980 L {x0},640 A {pw//2},{pw//2} 0 0 1 {x0+pw},640 L {x0+pw},980 Z" '
              f'fill="{p["wall2"]}" stroke="{p["haze"]}" stroke-width="6"/>')
        s += f'<circle cx="{cx}" cy="720" r="44" fill="{p["haze"]}" opacity="0.8"/>'
        s += f'<rect x="{x0+34}" y="800" width="{pw-68}" height="110" rx="8" fill="{p["haze"]}" opacity="0.55"/>'
    # pendant lamps + glow blooms (long cords keep the top text zone clear)
    for lx in (330, 750):
        s += f'<line x1="{lx}" y1="100" x2="{lx}" y2="420" stroke="{p["wall2"]}" stroke-width="6"/>'
        s += f'<circle cx="{lx}" cy="440" r="26" fill="{p["accent"]}"/>'
        s += f'<circle cx="{lx}" cy="440" r="70" fill="{p["accent"]}" opacity="0.12"/>'
    # atmosphere haze bands (depth)
    s += f'<rect y="990" width="{W}" height="180" fill="{p["haze"]}" opacity="0.18"/>'
    s += f'<rect y="1240" width="{W}" height="120" fill="{p["haze"]}" opacity="0.10"/>'
    return s

def spotlight(p, on=True, alpha=0.16, pool=True):
    if not on:
        return ""
    s = f'<path d="M 470,60 L 610,60 L 860,1470 L 220,1470 Z" fill="{p["spot"]}" opacity="{alpha}"/>'
    if pool:
        s += f'<ellipse cx="540" cy="1470" rx="330" ry="56" fill="{p["spot"]}" opacity="{alpha+0.06}"/>'
    return s

def urn_shape():
    """The amphora alone, base at (540,1060), visual center ~(540,880)."""
    return (f'<path d="M 540,700 C 460,715 450,775 480,820 C 505,858 520,900 512,960 '
            f'C 506,1010 468,1044 440,1060 L 640,1060 C 612,1044 574,1010 568,960 '
            f'C 560,900 575,858 600,820 C 630,775 620,715 540,700 Z" fill="{URN}"/>'
            f'<path d="M 470,760 C 430,755 415,800 445,830 C 458,842 470,835 466,818 C 462,800 462,780 470,760 Z" fill="{URN}"/>'
            f'<path d="M 610,760 C 650,755 665,800 635,830 C 622,842 610,835 614,818 C 618,800 618,780 610,760 Z" fill="{URN}"/>'
            f'<rect x="500" y="688" width="80" height="26" rx="10" fill="{URN_D}"/>'
            f'<ellipse cx="540" cy="905" rx="58" ry="40" fill="{URN_D}" opacity="0.5"/>'
            f'<path d="M 505,890 Q 540,870 575,890" stroke="{URN_D}" stroke-width="7" fill="none"/>'
            f'<path d="M 505,925 Q 540,945 575,925" stroke="{URN_D}" stroke-width="7" fill="none"/>'
            f'<rect x="452" y="1060" width="176" height="36" rx="8" fill="{URN_D}"/>')

def pedestal_shape():
    """Pedestal + plaque, no urn."""
    return (f'<rect x="400" y="1130" width="280" height="330" fill="{PED}"/>'
            f'<rect x="384" y="1096" width="312" height="44" rx="8" fill="{PED}"/>'
            f'<rect x="384" y="1440" width="312" height="30" rx="6" fill="{PED_D}"/>'
            f'<rect x="400" y="1130" width="26" height="330" fill="{PED_D}" opacity="0.5"/>'
            f'<rect x="474" y="1230" width="132" height="76" rx="8" fill="{BRASS}"/>'
            f'<line x1="494" y1="1256" x2="586" y2="1256" stroke="#8A6B34" stroke-width="6"/>'
            f'<line x1="494" y1="1276" x2="586" y2="1276" stroke="#8A6B34" stroke-width="5" opacity="0.7"/>'
            f'<line x1="494" y1="1294" x2="566" y2="1294" stroke="#8A6B34" stroke-width="5" opacity="0.5"/>')

def mid_layer(p, urn_tilt=0.0, shadow=True):
    """Midground: pedestal, urn, plaque."""
    s = f'<ellipse cx="540" cy="1462" rx="240" ry="34" fill="#000000" opacity="0.25"/>' if shadow else \
        f'<ellipse cx="540" cy="1468" rx="190" ry="22" fill="#000000" opacity="0.18"/>'
    s += pedestal_shape()
    s += f'<g transform="rotate({urn_tilt} 540 1060)">{urn_shape()}</g>'
    return s

def fg_layer(p):
    """Foreground: velvet rope + vignette floor shadow."""
    s = ""
    for px_ in (140, 940):
        s += (f'<rect x="{px_-10}" y="1560" width="20" height="240" fill="{BRASS}"/>'
              f'<circle cx="{px_}" cy="1548" r="22" fill="{BRASS}"/>'
              f'<ellipse cx="{px_}" cy="1806" rx="42" ry="12" fill="{BRASS}"/>')
    s += f'<path d="M 150,1590 C 340,1700 740,1700 930,1590" stroke="{ROPE}" stroke-width="26" fill="none" stroke-linecap="round"/>'
    s += f'<path d="M 150,1590 C 340,1700 740,1700 930,1590" stroke="#8A2734" stroke-width="26" fill="none" stroke-linecap="round" stroke-dasharray="4 34" opacity="0.6"/>'
    return s

def headline(lines, p, y0=200, size=86, weight="bold", sub=None):
    s = ""
    for i, ln in enumerate(lines):
        s += (f'<text x="540" y="{y0 + i*(size+18)}" text-anchor="middle" font-size="{size}" '
              f'font-weight="{weight}" fill="{p["text"]}" font-family="Georgia, serif">{ln}</text>')
    if sub:
        s += (f'<text x="540" y="{y0 + len(lines)*(size+18) + 6}" text-anchor="middle" font-size="44" '
              f'fill="{p["accent"]}" font-family="Georgia, serif" font-style="italic">{sub}</text>')
    return s

RED_MUTED = "#CC6B52"

def argument_block(p):
    """The argument written on the wall itself — no card. Left-aligned, one accent,
    red appears exactly once (the slash). The explanation lives in the VO, not on screen."""
    s = ""
    # premise — full presence
    s += (f'<text x="230" y="760" font-size="62" fill="{p["text"]}" '
          f'font-family="Georgia, serif">The urn is orange.</text>')
    # the leap: a thin arrow between the two lines, slashed once in red
    s += (f'<line x1="266" y1="808" x2="266" y2="936" stroke="{p["text"]}" stroke-width="7" opacity="0.5"/>'
          f'<path d="M 248,928 L 266,958 L 284,928 Z" fill="{p["text"]}" opacity="0.5"/>'
          f'<line x1="222" y1="922" x2="312" y2="830" stroke="{RED_MUTED}" stroke-width="12" stroke-linecap="round"/>')
    s += (f'<text x="348" y="890" font-size="30" letter-spacing="7" fill="{RED_MUTED}" '
          f'font-family="Georgia, serif">THE LEAP</text>')
    # conclusion — ghosted: it doesn't follow
    s += (f'<text x="230" y="1046" font-size="62" fill="{p["text"]}" opacity="0.4" '
          f'font-family="Georgia, serif">…their favorite color.</text>')
    # the takeaway, four words
    s += (f'<text x="230" y="1180" font-size="46" font-style="italic" fill="{p["accent"]}" '
          f'font-family="Georgia, serif">might is not must.</text>')
    return s

# ---------------- beats ----------------
def build_beat(n):
    if n == 1:  # HOOK — warm, spotlight, Burt flying in
        p = PAL["warm"]
        clip, bee = burt("deadpan", "idle", "b1")
        body = (bg_layer(p) + spotlight(p) + mid_layer(p) + fg_layer(p) +
                f'<g transform="translate(850,760) scale(1.05) rotate(-8)">{bee}</g>' +
                headline(["Can you spot", "the flaw?"], p, 210, 96))
        label = "Beat 1 · HOOK (0–2s) — frame-one question, Burt flies in"
    elif n == 2:  # CLAIM — cool shift, plaque speaks, Burt shocked
        p = PAL["cool"]
        clip, bee = burt("shocked", "up", "b2")
        card = (f'<rect x="110" y="170" width="860" height="360" rx="28" fill="#FFF6E5" opacity="0.96"/>'
                f'<path d="M 430,530 L 480,530 L 430,600 Z" fill="#FFF6E5" opacity="0.96"/>'
                f'<text x="180" y="248" font-size="27" letter-spacing="6" fill="#9A8A6E" font-family="Georgia, serif">THE MUSEUM’S CLAIM</text>'
                f'<text x="180" y="330" font-size="54" fill="#1B2740" font-family="Georgia, serif">“This urn is orange…</text>'
                f'<text x="180" y="404" font-size="54" fill="#1B2740" font-family="Georgia, serif">so orange must have been</text>'
                f'<text x="180" y="478" font-size="54" fill="#1B2740" font-family="Georgia, serif">their favorite color.”</text>')
        body = (bg_layer(p) + spotlight(p, alpha=0.10) + mid_layer(p) + fg_layer(p) + card +
                f'<g transform="translate(860,820) scale(1.05)">{bee}</g>')
        label = "Beat 2 · CLAIM (2–5.5s) — the museum's bad logic, Burt jaw-drops"
    elif n == 3:  # INTERRUPT — full palette flip, urn wobbles, Burt facepalm
        p = PAL["invert"]
        clip, bee = burt("facepalm_face", "facepalm", "b3")
        wob = ('<path d="M 420,660 L 396,624" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>'
               '<path d="M 540,636 L 540,592" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>'
               '<path d="M 660,660 L 684,624" stroke="#1B2740" stroke-width="10" stroke-linecap="round"/>')
        body = (bg_layer(p) + mid_layer(p, urn_tilt=-5) + wob + fg_layer(p) +
                f'<g transform="translate(850,820) scale(1.05)">{bee}</g>' +
                headline(["SOMETHING’S", "WRONG."], p, 250, 110))
        label = "Beat 3 · INTERRUPT (5.5–7s) — color flip, urn wobble, facepalm"
    elif n == 4:  # LESSON — pushed in on the wall, the argument written on it
        p = PAL["lesson"]
        clip, bee = burt("deadpan", "point", "b4")
        body = (bg_layer(p, interior=False) + spotlight(p, alpha=0.07, pool=False) +
                f'<g transform="translate(-5,795) scale(0.62)">{mid_layer(p, shadow=False)}</g>' +
                argument_block(p) +
                headline(["Attack the leap."], p, 320, 96) +
                f'<g transform="translate(880,1600) scale(-1,1)">{bee}</g>')
        label = "Beat 4 · LESSON (7–11.5s) — the argument on the wall, one red slash"
    else:  # 5: CTA — warm return (loop frame), Burt smug
        p = PAL["warm"]
        clip, bee = burt("smug", "idle", "b5")
        body = (bg_layer(p) + spotlight(p) + mid_layer(p) + fg_layer(p) +
                f'<g transform="translate(850,760) scale(1.05) rotate(-8)">{bee}</g>' +
                headline(["Comment your answer."], p, 210, 78,
                         sub="wrong answers only"))
        label = "Beat 5 · CTA (11.5–14s) — smug Burt, frame matches Beat 1 for the loop"
    svg = (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
           f'<defs>{clip}</defs><rect width="{W}" height="{H}" fill="{PAL["warm"]["floor"]}"/>{body}</svg>')
    return svg, label

if __name__ == "__main__":
    import cairosvg
    labels = []
    for i in range(1, 6):
        svg, label = build_beat(i)
        open(f"beat{i}.svg", "w").write(svg)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=f"beat{i}.png", output_width=540)
        labels.append(label)
        print("built", i, "-", label)
    # contact sheet
    from PIL import Image, ImageDraw
    thumbs = [Image.open(f"beat{i}.png") for i in range(1, 6)]
    tw, th = thumbs[0].size
    sheet = Image.new("RGB", (tw*5 + 120, th + 150), "#FDF8EE")
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(thumbs):
        sheet.paste(im, (20 + i*(tw+20), 20))
        d.text((20 + i*(tw+20), th + 40), f"Beat {i+1}", fill="#3D4E6C")
    sheet.save("museum-beat-boards.png")
    print("contact sheet saved")
