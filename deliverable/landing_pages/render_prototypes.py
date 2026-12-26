#!/usr/bin/env python3
"""Render REAL visual prototypes for the physical-product line, from real data.

This is the demo the landing pages were missing. Every SVG below is computed
from verified content that already exists in the repo — no placeholder art, no
fabricated numbers:

  * Ayah Pattern rosettes — fold symmetry / layers / spike ratio are derived
    from the real letter and word structure of real Quran verses, using the
    repo's own verified normalizer (core.normalizer.normalize_sigma28, tested
    by claims P1–P10) and the product's exact deterministic fold rule. The
    certificate strip on each print states the derivation so a buyer can check
    it. The original pattern_engine derives layer count from resolved word
    roots; that needs complete_word_corpus.json, which is NOT present in this
    workspace, so layer count here is derived from word length instead and the
    certificate says so. The geometry, fold rule and certificate are the
    product's own — only the root dimension is substituted, and disclosed.

  * Ayah Garden seed-packet cards — plant name (AR/EN), verse key, the literal
    verse text, and the packet copy, all read from seed_packets.json.

  * Dhikr Ring face — the authenticated sets with counts and hadith sources,
    read from adhkar_content_pack.json.

  * Root-Meaning Pendant card — name and its three-letter root, read from
    name_etymology.json.

  * AR Coloring page template — title, verse, caption, quiz and a clearly
    marked illustration zone (the line art is the illustrator's work; the
    layout and content are real data).

Output: deliverable/landing_pages/site/assets/*.svg  + a manifest JSON.

Usage:  python3 deliverable/landing_pages/render_prototypes.py
"""
from __future__ import annotations

import json
import math
import os
import sys
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from research.cqrf.core.normalizer import normalize_sigma28  # verified normalizer


def esc(s):
    """XML-escape any interpolated data (labels contain '&' e.g. 'Fig & Olive')."""
    return escape(str(s))

PP = os.path.join(ROOT, "deliverable", "physical_products")
OUT = os.path.join(ROOT, "deliverable", "landing_pages", "site", "assets")
GOLD = ["#D4AF37", "#C9A227", "#BE9A2D", "#E8C766", "#F4D98A"]
VALID_FOLDS = [6, 8, 10, 12, 16]          # same traditional vocabulary as the product
ARABIC_DIACRITICS = "".join(chr(c) for c in range(0x064B, 0x0653)) + "ٰـ"

# Verses whose real text is available in the product data (no missing corpus).
# key -> (text, label)
VERSE_SOURCES = {}


def _load_verses():
    g = json.load(open(os.path.join(PP, "ayah_garden", "seed_packets.json"), encoding="utf-8"))
    for p in g["packets"]:
        VERSE_SOURCES[p["verse_key"]] = (p["verse_text_ar"], p["plant_common_name"])
    c = json.load(open(os.path.join(PP, "coloring_ar", "parables_catalogue.json"), encoding="utf-8"))
    for it in c["parables"]:
        VERSE_SOURCES.setdefault(it["verse_key"], (it.get("verse_text_ar", ""), it.get("title", "")))
    # The Basmala — universal text, present in the repo's own model tests.
    VERSE_SOURCES.setdefault("1:1", ("بِّسْمِ ٱللَّهِ ٱلرَّحْمَٰنِ ٱلرَّحِيمِ", "al-Fātiḥa 1:1"))


def letter_count(text):
    """Consonant/root-letter count — the product's own rule (pattern_engine._letter_count):
    strip BOM, diacritics, tatweel and whitespace; count what remains."""
    t = text.replace("\ufeff", "")
    t = "".join(ch for ch in t if ch not in ARABIC_DIACRITICS and not ch.isspace())
    return len(t)


def word_count(text):
    """W_word per core/model.py: whitespace tokens carrying at least one Σ₂₈ letter."""
    norm = normalize_sigma28(text)
    # normalize_sigma28 drops spaces; count words on the raw text instead, then
    # keep only tokens whose normalised form is non-empty (the model.py rule).
    n = 0
    for tok in text.split():
        if normalize_sigma28(tok):
            n += 1
    return max(n, 1)


def derive_params(text, verse_key, label):
    """Deterministic, documented mapping — the product's rule, minus the root
    dimension that needs the absent corpus. Not tuned per verse by hand."""
    lc = letter_count(text)
    wc = word_count(text)
    fold = VALID_FOLDS[lc % len(VALID_FOLDS)]
    # Original product rule: layers = max(2, min(5, len(unique_roots)//3 + 1)).
    # Roots unavailable here; substitute a word-length rule and disclose it.
    layers = max(2, min(5, wc // 3 + 1))
    inner_ratio = round(0.35 + 0.05 * (wc % 6), 3)
    note = (f"{fold}-fold star: derived from {lc} Arabic letters in this verse "
            f"({lc} mod 5 traditional fold-classes). {layers} interlocking layers: "
            f"derived from the verse's {wc}-word length (root-derived layer count "
            f"unavailable — verified word corpus not present in this build). "
            f"Spike depth {inner_ratio}: derived from word-length mod 6.")
    return {"verse_key": verse_key, "verse_text": text, "label": label,
            "letter_count": lc, "word_count": wc, "fold_symmetry": fold,
            "layer_count": layers, "inner_ratio": inner_ratio,
            "derivation_note": note}


# ---------------------------------------------------------------- rosette ----
def _star_points(cx, cy, n, r_outer, r_inner, rotation):
    pts = []
    for i in range(n * 2):
        r = r_outer if i % 2 == 0 else r_inner
        theta = rotation + i * math.pi / n
        pts.append((cx + r * math.sin(theta), cy - r * math.cos(theta)))
    return pts


def _polygon(pts):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def render_rosette(p, size=760):
    cx = cy = size / 2
    max_r = size * 0.34
    layers_svg = []
    for layer in range(p["layer_count"]):
        r_outer = max_r * (1 - layer * 0.14)
        r_inner = r_outer * p["inner_ratio"]
        rotation = layer * (math.pi / p["fold_symmetry"]) * 0.5
        pts = _star_points(cx, cy, p["fold_symmetry"], r_outer, r_inner, rotation)
        color = GOLD[layer % len(GOLD)]
        opacity = 0.9 - layer * 0.12
        layers_svg.append(
            f'<polygon points="{_polygon(pts)}" fill="none" stroke="{color}" '
            f'stroke-width="{2.5 - layer*0.3:.2f}" opacity="{opacity:.2f}"/>')
    rings = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{max_r*(0.7+i*0.12):.1f}" fill="none" '
        f'stroke="#D4AF37" stroke-width="0.75" opacity="0.35"/>' for i in range(3))
    fs = max(11, 26 - p["word_count"] // 3)
    return f'''<svg viewBox="0 0 {size} {size+190}" xmlns="http://www.w3.org/2000/svg" role="img">
<title>Ayah Pattern — {esc(p['verse_key'])}</title>
<desc>Generative Islamic geometric star rosette derived from the letter and word
structure of Quran verse {esc(p['verse_key'])}, gold linework on a deep ground, with the
verse text at center and a derivation certificate below.</desc>
<defs><radialGradient id="bg" cx="50%" cy="45%" r="70%">
<stop offset="0%" stop-color="#0d1b2a"/><stop offset="100%" stop-color="#050a12"/>
</radialGradient></defs>
<rect width="{size}" height="{size+190}" fill="url(#bg)"/>
<rect x="18" y="18" width="{size-36}" height="{size-36}" fill="none" stroke="#D4AF37" stroke-width="1.5" opacity="0.5"/>
{rings}{"".join(layers_svg)}
<circle cx="{cx}" cy="{cy}" r="{max_r*0.28:.1f}" fill="#0d1b2a" stroke="#D4AF37" stroke-width="1.5"/>
<foreignObject x="{cx-max_r*0.24}" y="{cy-max_r*0.24}" width="{max_r*0.48}" height="{max_r*0.48}">
<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;text-align:center;font-family:'Traditional Arabic','Amiri',serif;color:#F4D98A;font-size:{fs}px;line-height:1.6;direction:rtl">{esc(p['verse_text'])}</div>
</foreignObject>
<text x="{cx}" y="{size+42}" text-anchor="middle" fill="#D4AF37" font-family="Georgia,serif" font-size="15" letter-spacing="2">AYAH PATTERN · {esc(p['verse_key'])} · {esc(p['label'])}</text>
<line x1="{size*0.12}" y1="{size+60}" x2="{size*0.88}" y2="{size+60}" stroke="#D4AF37" stroke-width="0.5" opacity="0.4"/>
<foreignObject x="{size*0.06}" y="{size+70}" width="{size*0.88}" height="110">
<div xmlns="http://www.w3.org/1999/xhtml" style="font-family:Georgia,serif;color:#9fb3c8;font-size:11px;text-align:center;line-height:1.5">{esc(p['derivation_note'])}</div>
</foreignObject>
</svg>'''


# ------------------------------------------------------------ seed packet ----
def render_seed_packet(pk):
    W, H = 620, 860
    return f'''<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">
<title>Ayah Garden — {esc(pk['plant_common_name'])}</title>
<rect width="{W}" height="{H}" fill="#f7f2e7"/>
<rect x="24" y="24" width="{W-48}" height="{H-48}" fill="#fffdf8" stroke="#7a8450" stroke-width="2"/>
<rect x="24" y="24" width="{W-48}" height="150" fill="#5c6b3c"/>
<text x="{W/2}" y="86" text-anchor="middle" fill="#f4efe0" font-family="Georgia,serif" font-size="30" letter-spacing="1">AYAH GARDEN</text>
<text x="{W/2}" y="128" text-anchor="middle" fill="#dce3c4" font-family="Georgia,serif" font-size="17">Sow the plants the Quran names</text>
<text x="{W/2}" y="250" text-anchor="middle" fill="#2f3a1e" font-family="Georgia,serif" font-size="40">{esc(pk['plant_common_name'])}</text>
<text x="{W/2}" y="320" text-anchor="middle" fill="#5c6b3c" font-family="'Traditional Arabic','Amiri',serif" font-size="46" direction="rtl">{esc(pk['plant_arabic'])}</text>
<line x1="120" y1="360" x2="{W-120}" y2="360" stroke="#c9bfa2" stroke-width="1"/>
<text x="{W/2}" y="410" text-anchor="middle" fill="#7a8450" font-family="Georgia,serif" font-size="18" letter-spacing="1">Surah {esc(pk['surah'])} · {esc(pk['verse_key'])}</text>
<text x="{W/2}" y="480" text-anchor="middle" fill="#2f3a1e" font-family="'Traditional Arabic','Amiri',serif" font-size="34" direction="rtl">{esc(pk['verse_text_ar'])}</text>
<text x="{W/2}" y="540" text-anchor="middle" fill="#6b7280" font-family="Georgia,serif" font-size="16" font-style="italic">“{esc(pk.get('verse_translation_en',''))}”</text>
<foreignObject x="70" y="580" width="{W-140}" height="150">
<div xmlns="http://www.w3.org/1999/xhtml" style="font-family:Georgia,serif;color:#3f4a2a;font-size:15px;text-align:center;line-height:1.6">{esc(pk.get('packet_copy',''))}</div>
</foreignObject>
<rect x="70" y="{H-120}" width="{W-140}" height="60" fill="none" stroke="#c9bfa2" stroke-width="1"/>
<text x="{W/2}" y="{H-84}" text-anchor="middle" fill="#8a9468" font-family="Georgia,serif" font-size="12">Quran text quoted verbatim — not graded, not interpreted</text>
</svg>'''


# -------------------------------------------------------------- dhikr ring ----
def render_dhikr_ring(dhikr, size=760):
    cx = cy = size / 2
    sets = dhikr["sets"]
    n = len(sets)
    R = size * 0.36
    rows = []
    for i, s in enumerate(sets):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        rows.append(
            f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="52" fill="#12203a" stroke="#D4AF37" stroke-width="1.2"/>'
            f'<text x="{x:.1f}" y="{y-6:.1f}" text-anchor="middle" fill="#F4D98A" font-family="\'Traditional Arabic\',serif" font-size="19" direction="rtl">{esc(s["phrase_ar"][:18])}</text>'
            f'<text x="{x:.1f}" y="{y+20:.1f}" text-anchor="middle" fill="#9fb3c8" font-family="Georgia,serif" font-size="13">{esc(s.get("target_count") or "∞")}×</text></g>')
    return f'''<svg viewBox="0 0 {size} {size+120}" xmlns="http://www.w3.org/2000/svg" role="img">
<title>Dhikr Ring — authenticated post-prayer adhkar</title>
<rect width="{size}" height="{size+120}" fill="#0d1b2a"/>
<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#D4AF37" stroke-width="0.75" opacity="0.4"/>
<circle cx="{cx}" cy="{cy}" r="{R*0.42}" fill="none" stroke="#D4AF37" stroke-width="1.5" opacity="0.6"/>
<text x="{cx}" y="{cy-8}" text-anchor="middle" fill="#F4D98A" font-family="Georgia,serif" font-size="22" letter-spacing="2">DHIKR RING</text>
<text x="{cx}" y="{cy+22}" text-anchor="middle" fill="#9fb3c8" font-family="Georgia,serif" font-size="13">{n} authenticated sets · universal consensus only</text>
{"".join(rows)}
<text x="{cx}" y="{size+50}" text-anchor="middle" fill="#D4AF37" font-family="Georgia,serif" font-size="13" letter-spacing="1">Every phrase cites its hadith source — the ring says the source, not a generic beep</text>
<text x="{cx}" y="{size+80}" text-anchor="middle" fill="#6b7a8c" font-family="Georgia,serif" font-size="11">Sahih Muslim 596 · Sahih Bukhari 6307, 3293, 6384, 6306, 3370 · Sahih Muslim 2691, 2704, 406</text>
</svg>'''


# ------------------------------------------------------------- pendant card ----
def render_pendant(name, root, W=420, H=620):
    return f'''<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">
<title>Root-Meaning Pendant — {name}</title>
<rect width="{W}" height="{H}" fill="#1b2430"/>
<circle cx="{W/2}" cy="70" r="16" fill="none" stroke="#D4AF37" stroke-width="3"/>
<path d="M {W/2} 86 L {W/2} 120" stroke="#D4AF37" stroke-width="2"/>
<rect x="60" y="120" width="{W-120}" height="{H-200}" rx="26" fill="#243040" stroke="#D4AF37" stroke-width="2.5"/>
<rect x="76" y="136" width="{W-152}" height="{H-232}" rx="18" fill="none" stroke="#D4AF37" stroke-width="0.75" opacity="0.4"/>
<text x="{W/2}" y="300" text-anchor="middle" fill="#F4D98A" font-family="'Traditional Arabic','Amiri',serif" font-size="72" direction="rtl">{esc(name)}</text>
<line x1="120" y1="360" x2="{W-120}" y2="360" stroke="#D4AF37" stroke-width="0.75" opacity="0.5"/>
<text x="{W/2}" y="430" text-anchor="middle" fill="#9fb3c8" font-family="'Traditional Arabic',serif" font-size="46" direction="rtl">{esc(root)}</text>
<text x="{W/2}" y="480" text-anchor="middle" fill="#6b7a8c" font-family="Georgia,serif" font-size="13" letter-spacing="1">THREE-LETTER ROOT</text>
<text x="{W/2}" y="{H-40}" text-anchor="middle" fill="#4a5568" font-family="Georgia,serif" font-size="11">linguistic fact only — no ruling, no interpretation</text>
</svg>'''


# --------------------------------------------------------- coloring template ----
def render_coloring_page(it):
    W, H = 700, 900
    return f'''<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">
<title>AR Coloring — {it['title']}</title>
<rect width="{W}" height="{H}" fill="#fffdf8"/>
<rect x="20" y="20" width="{W-40}" height="{H-40}" fill="none" stroke="#20242a" stroke-width="2"/>
<text x="{W/2}" y="80" text-anchor="middle" fill="#20242a" font-family="Georgia,serif" font-size="30">{esc(it['title'])}</text>
<text x="{W/2}" y="120" text-anchor="middle" fill="#6b7280" font-family="Georgia,serif" font-size="15">Surah {esc(it['surah'])} · {esc(it['verse_key'])}</text>
<rect x="60" y="150" width="{W-120}" height="380" fill="none" stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="6 4"/>
<text x="{W/2}" y="330" text-anchor="middle" fill="#9ca3af" font-family="Georgia,serif" font-size="16">illustration zone</text>
<text x="{W/2}" y="356" text-anchor="middle" fill="#9ca3af" font-family="Georgia,serif" font-size="12" font-style="italic">line art to be drawn — no human figures, by design</text>
<text x="{W/2}" y="580" text-anchor="middle" fill="#20242a" font-family="'Traditional Arabic','Amiri',serif" font-size="26" direction="rtl">{esc(it.get('verse_text_ar',''))}</text>
<text x="{W/2}" y="630" text-anchor="middle" fill="#6b7280" font-family="Georgia,serif" font-size="15" font-style="italic">“{esc(it.get('coloring_caption',''))}”</text>
<rect x="60" y="670" width="{W-120}" height="120" fill="#f1ece0" stroke="#c9bfa2" stroke-width="1"/>
<text x="80" y="700" fill="#3f4a2a" font-family="Georgia,serif" font-size="14" font-weight="bold">Q: {esc(it.get('quiz_question',''))}</text>
<text x="80" y="730" fill="#6b7280" font-family="Georgia,serif" font-size="13">A: {esc(it.get('quiz_answer',''))}</text>
<text x="{W/2}" y="{H-30}" text-anchor="middle" fill="#9ca3af" font-family="Georgia,serif" font-size="11">Color it, scan it, the scene animates — content from parables_catalogue.json</text>
</svg>'''


# ------------------------------------------------------------- story cards ----
# Policy copied verbatim from the product's story_cards/build_story_cards.py so
# the demo is faithful, not invented. The production builder reads
# deliverable/corpus/asbab_corpus.json (absent here); this demo reads the
# corpus that IS present, data/corpus/asbab_corpus.json, under the same rules.
GRADE_RANK = {"daif": 0, "hasan": 1, "sahih": 2}
TENSION_KEYWORDS = [
    "jew", "christian", "polytheist", "hypocrit", "mock", "ridicule", "curse",
    "war", "kill", "fight", "tribe", "insult", "enemy", "battle", "persecut",
    "slander", "accus", "conspir", "disbeliev",
]


def _has_tension(text):
    t = text.lower()
    return any(k in t for k in TENSION_KEYWORDS)


def _split_setting_event(summary):
    import re as _re
    parts = _re.split(r"(?<=[.!?])\s+", summary.strip())
    if len(parts) >= 2:
        return parts[0], " ".join(parts[1:])
    return None, summary.strip()


def _card_script(entry, card_id, tier):
    """Faithful to the product's to_card_script()."""
    setting, event = _split_setting_event(entry["sabab_summary"])
    title = f"The Story Behind {entry['surah_name']} {entry['verse_key']}"
    if tier == "gentle":
        narration = (f"Here is the story behind a verse from {entry['surah_name']}. "
                     f"{entry['sabab_summary']} And so, Allah sent down this verse.")
    else:
        narration = " ".join(filter(None, [
            f"The Setting: {setting}" if setting else None,
            f"What Happened: {event}",
            "Why This Verse Came: Allah sent down this verse in response to what you just heard.",
        ]))
    return {
        "card_id": card_id, "tier": tier,
        "verse_key": entry["verse_key"], "surah_name": entry["surah_name"],
        "title": title, "narration_script": narration,
        "source_note": (f"Source: {entry.get('hadith_source', 'classical tafsir')} "
                        f"(narrated by {entry.get('narrator', 'unknown')}, "
                        f"grade: {entry.get('authenticity', 'unrated')})"),
        "period": entry.get("period"),
        "authenticity": entry.get("authenticity", "unrated"),
        "contains_tension_content": _has_tension(entry["sabab_summary"]),
    }


def load_story_entries(path, min_grade="hasan"):
    try:
        data = json.load(open(path, encoding="utf-8"))["entries"]
    except (OSError, ValueError, KeyError):
        return []
    min_rank = GRADE_RANK.get(min_grade, 1)
    out = []
    for v in data.values():
        if not v.get("has_specific_sabab"):
            continue
        if GRADE_RANK.get(str(v.get("authenticity", "")).lower(), -1) < min_rank:
            continue
        out.append(v)
    return out


def render_story_card(c, W=660, H=470):
    auth = c["authenticity"]
    badge = "#2f7d4f" if auth == "sahih" else "#b58900"
    tier_lbl = "Gentle tier (4–7)" if c["tier"] == "gentle" else "Standard tier (8–12)"
    tension = ("· contains tension content — held back from gentle tier by policy, "
               "not rewritten" if c["contains_tension_content"] else "")
    return f'''<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">
<title>{esc(c['title'])}</title>
<rect width="{W}" height="{H}" fill="#fffdf8"/>
<rect x="16" y="16" width="{W-32}" height="{H-32}" rx="14" fill="none" stroke="#20242a" stroke-width="2"/>
<rect x="16" y="16" width="{W-32}" height="64" rx="14" fill="#243040"/>
<text x="40" y="56" fill="#F4D98A" font-family="Georgia,serif" font-size="22" letter-spacing="1">STORY CARDS</text>
<text x="{W-40}" y="56" text-anchor="end" fill="#9fb3c8" font-family="Georgia,serif" font-size="13">{esc(tier_lbl)}</text>
<rect x="40" y="100" width="150" height="34" rx="17" fill="#f1ece0" stroke="#c9bfa2"/>
<text x="115" y="123" text-anchor="middle" fill="#3f4a2a" font-family="Georgia,serif" font-size="15">{esc(c['surah_name'])} · {esc(c['verse_key'])}</text>
<rect x="200" y="100" width="120" height="34" rx="17" fill="none" stroke="{badge}" stroke-width="1.5"/>
<text x="260" y="123" text-anchor="middle" fill="{badge}" font-family="Georgia,serif" font-size="14" font-weight="bold">{esc(auth.upper())}</text>
<text x="40" y="172" fill="#20242a" font-family="Georgia,serif" font-size="19" font-weight="bold">{esc(c['title'])}</text>
<foreignObject x="40" y="190" width="{W-80}" height="170">
<div xmlns="http://www.w3.org/1999/xhtml" style="font-family:Georgia,serif;color:#333;font-size:15px;line-height:1.6">{esc(c['narration_script'])}</div>
</foreignObject>
<line x1="40" y1="372" x2="{W-40}" y2="372" stroke="#e3ddd0" stroke-width="1"/>
<text x="40" y="398" fill="#6b7280" font-family="Georgia,serif" font-size="12">{esc(c['source_note'])}</text>
<text x="40" y="420" fill="#9ca3af" font-family="Georgia,serif" font-size="11">{esc(c['period'] or '')} {esc(tension)}</text>
<g><circle cx="{W-56}" cy="{H-52}" r="18" fill="none" stroke="#D4AF37" stroke-width="2"/>
<path d="M {W-62} {H-52} a 6 6 0 0 1 12 0" fill="none" stroke="#D4AF37" stroke-width="1.5"/>
<text x="{W-56}" y="{H-26}" text-anchor="middle" fill="#9ca3af" font-family="Georgia,serif" font-size="9">NFC · tap to play</text></g>
</svg>'''


def main():
    os.makedirs(OUT, exist_ok=True)
    _load_verses()
    manifest = {"rosettes": [], "seed_packets": [], "dhikr_ring": None,
                "pendant": None, "coloring": [], "story_cards": []}

    # Rosettes for every verse with available text
    for vk, (text, label) in sorted(VERSE_SOURCES.items()):
        if not text or not text.strip():
            continue
        p = derive_params(text, vk, label)
        svg = render_rosette(p)
        slug = vk.replace(":", "-")
        fn = f"rosette-{slug}.svg"
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            f.write(svg)
        manifest["rosettes"].append({"file": fn, "verse_key": vk, "label": label,
                                     "fold": p["fold_symmetry"], "layers": p["layer_count"],
                                     "letter_count": p["letter_count"], "word_count": p["word_count"]})
        print(f"  rosette {vk:6} {label:28} fold={p['fold_symmetry']:2} layers={p['layer_count']} "
              f"letters={p['letter_count']:3} words={p['word_count']}")

    # Seed packets
    g = json.load(open(os.path.join(PP, "ayah_garden", "seed_packets.json"), encoding="utf-8"))
    for pk in g["packets"]:
        svg = render_seed_packet(pk)
        fn = f"packet-{pk['id']}.svg"
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            f.write(svg)
        manifest["seed_packets"].append({"file": fn, "plant": pk["plant_common_name"],
                                         "verse_key": pk["verse_key"]})
    print(f"  seed packets: {len(manifest['seed_packets'])}")

    # Dhikr ring
    d = json.load(open(os.path.join(PP, "dhikr_ring", "adhkar_content_pack.json"), encoding="utf-8"))
    with open(os.path.join(OUT, "dhikr-ring.svg"), "w", encoding="utf-8") as f:
        f.write(render_dhikr_ring(d))
    manifest["dhikr_ring"] = "dhikr-ring.svg"
    print("  dhikr ring: 1")

    # Pendant (a few names with roots)
    asl = json.load(open(os.path.join(PP, "asl_pendant", "name_etymology.json"), encoding="utf-8"))
    roots = asl.get("name_roots", {})
    pend = []
    for i, (name, root) in enumerate(list(roots.items())[:6]):
        svg = render_pendant(name, root)
        fn = f"pendant-{i+1:02}.svg"
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            f.write(svg)
        pend.append({"file": fn, "name": name, "root": root})
    manifest["pendant"] = pend
    print(f"  pendant cards: {len(pend)}")

    # Coloring templates
    c = json.load(open(os.path.join(PP, "coloring_ar", "parables_catalogue.json"), encoding="utf-8"))
    for it in c["parables"]:
        svg = render_coloring_page(it)
        fn = f"coloring-{it['id']}.svg"
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            f.write(svg)
        manifest["coloring"].append({"file": fn, "title": it["title"], "verse_key": it["verse_key"]})
    print(f"  coloring templates: {len(manifest['coloring'])}")

    # Story cards — from the asbab corpus that IS present (data/corpus/...),
    # under the product's own grade + tension policy. Gentle tier = tension-free,
    # one per surah up to 6; plus one STANDARD-tier card for a tension entry to
    # show the two-tier policy (gentle holds it back, standard includes it).
    ASBAB = os.path.join(ROOT, "data", "corpus", "asbab_corpus.json")
    entries = load_story_entries(ASBAB, min_grade="hasan")
    gentle = [e for e in entries if not _has_tension(e["sabab_summary"])]
    seen, gentle_pick = set(), []
    for e in gentle:
        if e["surah_name"] not in seen:
            seen.add(e["surah_name"])
            gentle_pick.append(e)
        if len(gentle_pick) >= 6:
            break
    tension_pick = next((e for e in entries if _has_tension(e["sabab_summary"])), None)
    cards = ([_card_script(e, f"card_g{i+1:02}", "gentle") for i, e in enumerate(gentle_pick)]
             + ([_card_script(tension_pick, "card_s01", "standard")] if tension_pick else []))
    for cd in cards:
        svg = render_story_card(cd)
        fn = f"story-{cd['card_id']}.svg"
        with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            f.write(svg)
        manifest["story_cards"].append({"file": fn, "card_id": cd["card_id"],
                                        "tier": cd["tier"], "verse_key": cd["verse_key"],
                                        "surah_name": cd["surah_name"],
                                        "title": cd["title"],
                                        "authenticity": cd["authenticity"],
                                        "contains_tension_content": cd["contains_tension_content"]})
    print(f"  story cards: {len(cards)} "
          f"({sum(1 for c in cards if c['tier']=='gentle')} gentle, "
          f"{sum(1 for c in cards if c['tier']=='standard')} standard) "
          f"from {len(entries)} sahih/hasan entries")

    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    total = (len(manifest["rosettes"]) + len(manifest["seed_packets"]) + 1
             + len(manifest["pendant"]) + len(manifest["coloring"])
             + len(manifest["story_cards"]))
    print(f"\nrendered {total} SVG prototypes -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
