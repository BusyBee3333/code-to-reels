#!/usr/bin/env python3
"""Burt rig extension — sleeping Burt (the desk-video pose flagged as an open item)
plus the extra faces/arms the court & desk videos need.

Same construction rules as the canonical rig in museum_scene.burt():
lens fills UNDER the eyes, frames OVER; expression = swappable face layer on the
one shared body; wings/limbs take params, no baked transforms; flat matte only.
"""
import math

def burt(face="deadpan", arms="idle", uid="b", wing_ang=0.0, wings_folded=False):
    """Superset of museum_scene.burt(): adds 'sleepy' + 'happy' faces, 'rest' arms,
    drooped antennae for sleep, and folded wings (a sleeping bee doesn't hover)."""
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
    # closed eyes: soft downward arcs (lash-line), drawn where open eyes sit
    eyes_closed = ('<path d="M -40,-26 Q -31,-19 -22,-26" stroke="#3A342C" stroke-width="4.5" fill="none" stroke-linecap="round"/>'
                   '<path d="M 22,-26 Q 31,-19 40,-26" stroke="#3A342C" stroke-width="4.5" fill="none" stroke-linecap="round"/>')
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
        # sleeping: closed eyes, relaxed high brows, tiny open mouth (soft snore)
        "sleepy": lens + eyes_closed + frames +
            '<path d="M -42,-58 Q -31,-62 -20,-58" stroke="#E8B96F" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            '<path d="M 20,-58 Q 31,-62 42,-58" stroke="#E8B96F" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            '<ellipse cx="0" cy="-4" rx="4.5" ry="5.5" fill="#3A342C" opacity="0.85"/>' + blush,
        "happy": lens + eyes_open + frames +
            '<path d="M -42,-62 Q -31,-66 -20,-62" stroke="#E8B96F" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            '<path d="M 20,-62 Q 31,-66 42,-62" stroke="#E8B96F" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            '<path d="M -10,-8 Q 0,2 10,-8" stroke="#3A342C" stroke-width="3.5" fill="none" stroke-linecap="round"/>' + blush,
    }
    ant = {
        "default": ('<path d="M -24,-84 C -30,-104 -44,-110 -50,-118" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<path d="M 24,-84 C 30,-104 44,-110 50,-118" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<circle cx="-52" cy="-121" r="7.5" fill="#F5B95F"/><circle cx="52" cy="-121" r="7.5" fill="#F5B95F"/>'),
        "sprung":  ('<path d="M -22,-84 C -26,-106 -28,-116 -30,-128" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<path d="M 22,-84 C 26,-106 28,-116 30,-128" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<circle cx="-31" cy="-131" r="7.5" fill="#F5B95F"/><circle cx="31" cy="-131" r="7.5" fill="#F5B95F"/>'),
        # drooped: antennae hang outward and down — asleep
        "droop":   ('<path d="M -24,-84 C -36,-96 -56,-92 -64,-78" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<path d="M 24,-84 C 36,-96 56,-92 64,-78" stroke="#C9A05C" stroke-width="5" fill="none" stroke-linecap="round"/>'
                    '<circle cx="-66" cy="-74" r="7.5" fill="#F5B95F"/><circle cx="66" cy="-74" r="7.5" fill="#F5B95F"/>'),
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
        # rest: both stubby arms draped forward-down (onto a desk edge)
        "rest":     '<ellipse cx="-58" cy="52" rx="11" ry="19" fill="#F2C87E" transform="rotate(38 -58 52)"/>'
                    '<ellipse cx="58" cy="52" rx="11" ry="19" fill="#F2C87E" transform="rotate(-38 58 52)"/>',
    }
    if face == "sleepy":
        a = ant["droop"]
    elif face == "shocked":
        a = ant["sprung"]
    else:
        a = ant["default"]
    if wings_folded:
        # wings tucked flat against the back — small, low, near-still
        wings = ('<ellipse cx="-46" cy="-52" rx="28" ry="13" fill="#FFFFFF" opacity="0.6" stroke="#E8DFD0" stroke-width="2" transform="rotate(-12 -46 -52)"/>'
                 '<ellipse cx="46" cy="-52" rx="28" ry="13" fill="#FFFFFF" opacity="0.6" stroke="#E8DFD0" stroke-width="2" transform="rotate(12 46 -52)"/>')
    else:
        wings = (f'<ellipse cx="-58" cy="-70" rx="36" ry="19" fill="#FFFFFF" opacity="0.7" stroke="#E8DFD0" stroke-width="2" transform="rotate({-32 - wing_ang} -58 -70)"/>'
                 f'<ellipse cx="58" cy="-70" rx="36" ry="19" fill="#FFFFFF" opacity="0.7" stroke="#E8DFD0" stroke-width="2" transform="rotate({32 + wing_ang} 58 -70)"/>')
    body = (f'<ellipse cx="0" cy="0" rx="78" ry="88" fill="#FFE3A8"/>'
            f'<g clip-path="url(#bc{uid})"><rect x="-90" y="26" width="180" height="24" rx="12" fill="#5E6C88" opacity="0.9"/>'
            f'<rect x="-90" y="62" width="180" height="24" rx="12" fill="#5E6C88" opacity="0.9"/></g>'
            f'<path d="M 0,32 L -20,22 L -20,42 Z" fill="#3D4E6C"/><path d="M 0,32 L 20,22 L 20,42 Z" fill="#3D4E6C"/>'
            f'<circle cx="0" cy="32" r="5" fill="#5E6C88"/>')
    clip = f'<clipPath id="bc{uid}"><ellipse cx="0" cy="0" rx="78" ry="88"/></clipPath>'
    fkey = face if face in faces else "deadpan"
    if face == "facepalm_face":
        fkey = "deadpan"
    return clip, wings + a + body + armsets[arms] + faces[fkey]


def zzz(t, x=0, y=0, color="#8FA3C8", a=1.0):
    """Three Z's rising on a slow loop. Place the group at the sleeper's head.
    t drives the drift; each Z is offset a third of the loop."""
    if a <= 0:
        return ""
    s = f'<g transform="translate({x},{y})" opacity="{a:.3f}">'
    for i in range(3):
        ph = ((t * 0.45 + i / 3.0) % 1.0)
        zy = -ph * 150
        zx = 26 * math.sin(2 * math.pi * (ph * 0.9 + i * 0.33))
        size = 30 + 26 * ph
        op = (1 - ph) * 0.85
        s += (f'<text x="{zx:.1f}" y="{zy:.1f}" font-size="{size:.0f}" font-weight="bold" '
              f'fill="{color}" opacity="{op:.3f}" font-family="Georgia, serif" '
              f'transform="rotate({-12 + 10 * ph:.1f} {zx:.1f} {zy:.1f})">z</text>')
    return s + '</g>'
