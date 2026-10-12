#!/usr/bin/env python3
"""
Renders the parameters from pattern_engine.py into an actual print-ready SVG:
a classical interlocking star-rosette (n-fold, layered per the derivation),
gold-on-deep-ground, verse text set in the center, and a certificate strip
along the bottom stating exactly how the pattern was derived — the
authenticity claim has to be checkable by the buyer, not just asserted.

Usage: python3 render_svg.py 2:255 > out.svg
"""
import math
import sys

from pattern_engine import derive_params


def _star_points(cx, cy, n, r_outer, r_inner, rotation=0.0):
    pts = []
    for i in range(n * 2):
        r = r_outer if i % 2 == 0 else r_inner
        theta = rotation + i * math.pi / n
        pts.append((cx + r * math.sin(theta), cy - r * math.cos(theta)))
    return pts


def _polygon(pts):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def render(verse_key, size=900):
    p = derive_params(verse_key)
    cx = cy = size / 2
    max_r = size * 0.34

    layers_svg = []
    gold_shades = ["#D4AF37", "#C9A227", "#BE9A2D", "#E8C766", "#F4D98A"]
    for layer in range(p["layer_count"]):
        r_outer = max_r * (1 - layer * 0.14)
        r_inner = r_outer * p["inner_ratio"]
        rotation = layer * (math.pi / p["fold_symmetry"]) * 0.5
        pts = _star_points(cx, cy, p["fold_symmetry"], r_outer, r_inner, rotation)
        color = gold_shades[layer % len(gold_shades)]
        opacity = 0.9 - layer * 0.12
        layers_svg.append(
            f'<polygon points="{_polygon(pts)}" fill="none" stroke="{color}" '
            f'stroke-width="{2.5 - layer*0.3:.2f}" opacity="{opacity:.2f}"/>'
        )

    # thin ring markers between layers — reads as engraved linework
    rings = []
    for i in range(3):
        rings.append(
            f'<circle cx="{cx}" cy="{cy}" r="{max_r*(0.7+i*0.12):.1f}" fill="none" '
            f'stroke="#D4AF37" stroke-width="0.75" opacity="0.35"/>'
        )

    svg = f'''<svg viewBox="0 0 {size} {size+180}" xmlns="http://www.w3.org/2000/svg" role="img">
<title>Ayah Pattern — {verse_key}</title>
<desc>Generative Islamic geometric star rosette derived from the letter, word, and root structure of Quran verse {verse_key}, rendered in gold linework on a deep ground, with the verse text at center and a derivation certificate below.</desc>
<defs>
  <radialGradient id="bg" cx="50%" cy="45%" r="70%">
    <stop offset="0%" stop-color="#0d1b2a"/>
    <stop offset="100%" stop-color="#050a12"/>
  </radialGradient>
</defs>
<rect x="0" y="0" width="{size}" height="{size+180}" fill="url(#bg)"/>
<rect x="18" y="18" width="{size-36}" height="{size-36}" fill="none" stroke="#D4AF37" stroke-width="1.5" opacity="0.5"/>

{"".join(rings)}
{"".join(layers_svg)}

<circle cx="{cx}" cy="{cy}" r="{max_r*0.28:.1f}" fill="#0d1b2a" stroke="#D4AF37" stroke-width="1.5"/>
<foreignObject x="{cx-max_r*0.24}" y="{cy-max_r*0.24}" width="{max_r*0.48}" height="{max_r*0.48}">
  <div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;text-align:center;font-family:'Traditional Arabic','Amiri','Scheherazade New',serif;color:#F4D98A;font-size:{max(11, 26 - p["word_count"]//3)}px;line-height:1.6;direction:rtl;">
    {p["verse_text"]}
  </div>
</foreignObject>

<text x="{cx}" y="{size+45}" text-anchor="middle" fill="#D4AF37" font-family="Georgia, serif" font-size="16" letter-spacing="2">AYAH PATTERN · {verse_key}</text>
<line x1="{size*0.15}" y1="{size+65}" x2="{size*0.85}" y2="{size+65}" stroke="#D4AF37" stroke-width="0.5" opacity="0.4"/>
<foreignObject x="{size*0.1}" y="{size+75}" width="{size*0.8}" height="90">
  <div xmlns="http://www.w3.org/1999/xhtml" style="font-family:Georgia,serif;color:#9fb3c8;font-size:11.5px;text-align:center;line-height:1.5;">
    {p["derivation_note"]}<br/>Dominant root: {p["dominant_root"]} — "{p["dominant_root_gloss"]}"
  </div>
</foreignObject>
</svg>'''
    return svg


if __name__ == "__main__":
    vk = sys.argv[1] if len(sys.argv) > 1 else "2:255"
    print(render(vk))
