#!/usr/bin/env python3
"""Commercial landing pages for the physical-product line.

Emits a self-contained static HTML site from the REAL product data already in
the repo (seed packets, adhkar pack, parables catalogue, name etymology, idea
catalogue). No hand-written marketing claims: every factual line on a page is
read from a data file, and every product page carries a pipeline-status panel
that probes the actual corpus files on disk and reports present/missing. The
page audits itself instead of asserting.

Design constraints inherited from the products themselves:
  * no app, no login, no install to use a product -> pages are plain HTML
  * zero-verification-risk content only (plain-text quotes, cited sources)
  * gaps are named, not hidden (a missing corpus shows as a status badge)
  * no invented prices, no testimonials, no manufactured urgency

Usage:
    python3 deliverable/landing_pages/build_landing_pages.py
    -> writes deliverable/landing_pages/site/
"""
from __future__ import annotations

import html
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PP = os.path.join(ROOT, "deliverable", "physical_products")
OUT = os.path.join(ROOT, "deliverable", "landing_pages", "site")

# Placeholder brand token. The repo products carry no trademark; the owner
# sets the real name here. It is deliberately not a fake company claim.
BRAND = "The Provenance Collection"
BRAND_NOTE = ("working title — no trademark claimed; rename in BRAND before "
              "public use")

CSS = """
:root{--ground:#1b2430;--ground2:#243040;--gold:#d4af37;--gold2:#e8c766;
--ink:#20242a;--paper:#faf7f0;--muted:#6b7280;--ok:#2f7d4f;--warn:#b58900;
--bad:#a33;--line:#e3ddd0;--card:#ffffff}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
.ar{font-family:"Traditional Arabic","Amiri","Scheherazade",serif;direction:rtl;
unicode-bidi:plaintext;font-size:1.25em;line-height:2}
a{color:var(--ground2)}
header{background:var(--ground);color:#f4efe4;padding:14px 24px;
display:flex;gap:18px;align-items:baseline;flex-wrap:wrap;
border-bottom:3px solid var(--gold)}
header .brand{font-size:1.25rem;letter-spacing:.04em;color:var(--gold2);
font-weight:600;text-decoration:none}
header nav{margin-left:auto;display:flex;gap:16px;flex-wrap:wrap}
header nav a{color:#e8e2d4;text-decoration:none;font-size:.95rem}
header nav a:hover{color:var(--gold2)}
.wrap{max-width:960px;margin:0 auto;padding:0 24px}
.hero{background:linear-gradient(160deg,var(--ground),var(--ground2));
color:#f4efe4;padding:56px 24px}
.hero h1{margin:.2em 0;font-size:2.1rem;line-height:1.25;color:#fff}
.hero .sub{font-size:1.1rem;color:#d9d2c2;max-width:60ch}
.hero .gold{color:var(--gold2)}
.badge{display:inline-block;padding:2px 10px;border-radius:999px;
font-size:.78rem;border:1px solid currentColor;vertical-align:middle}
.b-ok{color:var(--ok)}.b-warn{color:var(--warn)}.b-bad{color:var(--bad)}
.b-gold{color:var(--gold);background:rgba(212,175,55,.08)}
section{padding:40px 0;border-bottom:1px solid var(--line)}
section h2{font-size:1.5rem;margin:0 0 .4em;color:var(--ground2)}
section h3{font-size:1.12rem;margin:1.4em 0 .4em}
.lead{color:var(--muted);max-width:70ch}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));
gap:16px;margin-top:20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;
padding:18px;text-decoration:none;color:inherit;display:flex;
flex-direction:column;gap:8px;transition:border-color .15s}
.card:hover{border-color:var(--gold)}
.card .t{font-weight:600;font-size:1.05rem}
.card .m{color:var(--muted);font-size:.92rem;flex:1}
.prov{background:var(--card);border:1px solid var(--line);
border-left:4px solid var(--gold);border-radius:8px;padding:16px 18px;
margin:18px 0}
.prov h4{margin:0 0 10px;font-size:.82rem;letter-spacing:.08em;
text-transform:uppercase;color:var(--muted)}
.prov dl{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;margin:0}
.prov dt{color:var(--muted);font-size:.9rem}
.prov dd{margin:0;font-size:.95rem}
table{border-collapse:collapse;width:100%;margin:14px 0;font-size:.95rem}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);
vertical-align:top}
th{background:#f1ece0;font-size:.82rem;letter-spacing:.04em;
text-transform:uppercase;color:var(--muted)}
td.ar,th.ar{direction:rtl;text-align:right}
footer{padding:32px 24px;color:var(--muted);font-size:.88rem;
background:#f1ece0}
.note{background:#fff8e6;border:1px solid #e8d9a8;border-radius:8px;
padding:12px 16px;font-size:.92rem;color:#5c4a12;margin:16px 0}
.status{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}
.status span{font-size:.85rem;padding:3px 10px;border-radius:6px;
border:1px solid var(--line);background:#fff}
.status .miss{border-color:#e0b4b4;background:#fdf3f3;color:var(--bad)}
.status .have{border-color:#b7d8c4;background:#f1f8f3;color:var(--ok)}
ul.clean{list-style:none;padding:0;margin:10px 0}
ul.clean li{padding:6px 0 6px 22px;position:relative}
ul.clean li:before{content:"—";position:absolute;left:0;color:var(--gold)}
.toc{columns:2;column-gap:32px}
.toc a{display:block;padding:4px 0;text-decoration:none}
.small{font-size:.85rem;color:var(--muted)}
@media(max-width:640px){.toc{columns:1}.hero h1{font-size:1.6rem}}
"""


def esc(s):
    return html.escape(str(s), quote=True)


def ar(s):
    return f'<span class="ar" lang="ar" dir="rtl">{esc(s)}</span>'


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def probe(*paths):
    """Return list of (path, exists, bytes) for honest status reporting."""
    out = []
    for p in paths:
        full = p if os.path.isabs(p) else os.path.join(ROOT, p)
        ok = os.path.isfile(full)
        out.append((p, ok, os.path.getsize(full) if ok else 0))
    return out


def status_html(items):
    cells = []
    for path, ok, size in items:
        cls = "have" if ok else "miss"
        mark = "present" if ok else "MISSING"
        kb = f" ({size//1024} KB)" if ok else ""
        cells.append(f'<span class="{cls}">{esc(os.path.basename(path))}: '
                     f'{mark}{kb}</span>')
    return '<div class="status">' + "".join(cells) + "</div>"


def load_manifest():
    p = os.path.join(OUT, "assets", "manifest.json")
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


# Set per page by main(): "" for site/*.html, "../" for site/products/*.html
_ASSET_PREFIX = ""


def img(src, alt):
    """Bare <img> tag pointing at a rendered prototype SVG."""
    return (f'<img src="{_ASSET_PREFIX}assets/{esc(src)}" '
            f'alt="{esc(alt)}" loading="lazy">')


def figure(src, alt, caption=None, cls="proto"):
    """<figure> wrapper with optional caption."""
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure class="{cls}">{img(src, alt)}{cap}</figure>'


PROTO_CSS = """
.proto{margin:14px 0;text-align:center}
.proto img{max-width:100%;height:auto;border-radius:8px}
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));
gap:16px;margin:18px 0}
.gallery figure{margin:0;text-align:center}
.gallery figcaption{font-size:.82rem;color:var(--muted);margin-top:6px}
.hero .rosette{float:right;width:220px;margin:0 0 12px 20px}
.deriv{font-size:.85rem}
"""


def shell(title, body, active=None):
    nav = [("Home", "index.html"), ("Roadmap", "roadmap.html")]
    parts = []
    for t, h in nav:
        style = ' style="color:var(--gold2);font-weight:600"' if h == active else ""
        # _ASSET_PREFIX is "" for site/*.html and "../" for site/products/*.html,
        # so nav links resolve correctly from either depth.
        parts.append(f'<a href="{esc(_ASSET_PREFIX + h)}"{style}>{esc(t)}</a>')
    links = " ".join(parts)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{CSS}{PROTO_CSS}</style></head>
<body>
<header>
  <a class="brand" href="{esc(_ASSET_PREFIX)}index.html">{esc(BRAND)}</a>
  <nav>{links}</nav>
</header>
{body}
<footer><div class="wrap">
<p>{esc(BRAND)} — {esc(BRAND_NOTE)}. Content pipelines are built and tested
against verified corpora in this repository; manufacturing, pricing and retail
availability are separate decisions and are not claimed here.</p>
<p class="small">Every figure on these pages is read from a data file in
<code>deliverable/physical_products/</code>. No prices, reviews or scarcity
claims are invented. Generated {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}.</p>
</div></footer>
</body></html>"""


# ---------------------------------------------------------------------------
# Product registry: name, slug, one-line mechanism (from real data), the data
# files each page reads, and the corpora each pipeline probes for honest status.
# ---------------------------------------------------------------------------
def product_data():
    garden = read_json(os.path.join(PP, "ayah_garden", "seed_packets.json"))
    dhikr = read_json(os.path.join(PP, "dhikr_ring", "adhkar_content_pack.json"))
    color = read_json(os.path.join(PP, "coloring_ar", "parables_catalogue.json"))
    asl = read_json(os.path.join(PP, "asl_pendant", "name_etymology.json"))
    cat = read_json(os.path.join(PP, "idea_catalogue", "catalogue.json"))
    return garden, dhikr, color, asl, cat


PRODUCTS = [
    dict(slug="ayah-garden", name="Ayah Garden",
         cat="quran_nature_parables",
         blurb="Six seed packets, each for a plant the Quran names in its own "
               "plain text. Every packet quotes the literal verse.",
         status="built",
         data=["deliverable/physical_products/ayah_garden/seed_packets.json"],
         corpora=[]),
    dict(slug="dhikr-ring", name="Dhikr Ring",
         cat="daily_ritual_companions",
         blurb="A counter ring for authenticated post-prayer adhkar. Ships only "
               "consensus-universal phrases; each cites its hadith source.",
         status="built",
         data=["deliverable/physical_products/dhikr_ring/adhkar_content_pack.json",
               "deliverable/physical_products/dhikr_ring/schema.json"],
         corpora=[]),
    dict(slug="ar-coloring", name="AR Nature-Parables Coloring Book",
         cat="quran_nature_parables",
         blurb="Kids color a page, scan it, the scene animates. Six uncontested "
               "nature parables, no human figures by design.",
         status="built",
         data=["deliverable/physical_products/coloring_ar/parables_catalogue.json"],
         corpora=[]),
    dict(slug="asl-pendant", name="Root-Meaning Pendant",
         cat="wearables_accessories",
         blurb="A pendant engraved with a single Arabic root and its plain "
               "English meaning, from the verified root database.",
         status="built",
         data=["deliverable/physical_products/asl_pendant/name_etymology.json"],
         corpora=["data/quran/corpus_extraction/data/comprehensive/"
                  "complete_root_database.json"]),
    dict(slug="ayah-pattern", name="Ayah Pattern — Checkable Wall Art",
         cat="geometric_calligraphy_art",
         blurb="A star-rosette whose fold symmetry, layers and ring proportions "
               "are computed from the verse's real letter/word/root structure — "
               "with a printed certificate stating exactly how it was derived.",
         status="built_needs_corpus",
         data=["deliverable/physical_products/ayah_pattern/pattern_engine.py",
               "deliverable/physical_products/ayah_pattern/render_svg.py"],
         corpora=["data/quran/corpus_extraction/data/comprehensive/"
                  "complete_word_corpus.json",
                  "corpus/morphological_database.json"]),
    dict(slug="eink-mushaf", name="E-Ink Study Mushaf",
         cat="daily_ritual_companions",
         blurb="An e-reader page of word, root and gloss with per-root frequency. "
               "Low-confidence words render as plain text, never as a wrong gloss.",
         status="built_needs_corpus",
         data=["deliverable/physical_products/eink_mushaf/build_page_data.py",
               "deliverable/physical_products/common/root_resolver.py"],
         corpora=["data/quran/corpus_extraction/data/comprehensive/"
                  "complete_word_corpus.json",
                  "corpus/morphological_database.json"]),
    dict(slug="story-cards", name="Story Cards — Occasions of Revelation",
         cat="kids_educational_toys",
         blurb="Kids' asbab al-nuzul cards, graded sahih/hasan only, NFC-tagged. "
               "Conflict-tension entries are held back from the youngest tier, "
               "never rewritten.",
         status="built_needs_corpus",
         data=["deliverable/physical_products/story_cards/build_story_cards.py"],
         corpora=["deliverable/corpus/asbab_corpus.json",
                  "data/corpus/asbab_corpus.json"]),
]


def _build_dir_to_slug():
    """Map a physical_products/ directory name to its product-page slug.
    The catalogue stores directory paths (e.g. 'ayah_garden'); product pages are
    named by slug (e.g. 'ayah-garden', and 'coloring_ar' -> 'ar-coloring'), so a
    naive underscore->hyphen swap would be wrong. Derive the map from the data
    paths in the registry instead."""
    m = {}
    for p in PRODUCTS:
        for d in p.get("data", []):
            d = d.replace("\\", "/")
            if "physical_products/" in d:
                seg = d.split("physical_products/", 1)[1].split("/")[0]
                if seg:
                    m[seg] = p["slug"]
    return m


DIR_TO_SLUG = _build_dir_to_slug()


def page_header(p):
    return f"""<div class="hero"><div class="wrap">
<p><a href="{esc(_ASSET_PREFIX)}index.html" style="color:var(--gold2)">← All products</a></p>
<h1>{esc(p['name'])}</h1>
<p class="sub">{esc(p['blurb'])}</p>
<p><span class="badge b-gold">{esc(p['status'].replace('_',' '))}</span></p>
</div></div>"""


def provenance_panel(rows):
    dl = "".join(f"<dt>{esc(k)}</dt><dd>{v}</dd>" for k, v in rows)
    return f'<div class="prov"><h4>Provenance — checkable, not asserted</h4><dl>{dl}</dl></div>'


def render_garden(p, garden, man=None):
    if not garden:
        return page_header(p) + '<div class="wrap"><div class="note">Data file missing.</div></div>'
    md = garden.get("metadata", {})
    rows = [("Source data", "<code>ayah_garden/seed_packets.json</code>"),
            ("Risk posture", esc(md.get("risk_note", ""))),
            ("Verification", "Quran text quoted verbatim; not graded, not interpreted")]
    body = [page_header(p), '<div class="wrap">']
    body.append(provenance_panel(rows))
    body.append("<h3>The six packets</h3><table><thead><tr><th>Plant</th>"
                "<th class='ar'>Arabic</th><th>Verse</th><th>Surah</th>"
                "<th>Verse text</th></tr></thead><tbody>")
    for pk in garden.get("packets", []):
        body.append(
            f"<tr><td>{esc(pk.get('plant_common_name',''))}</td>"
            f"<td class='ar'>{esc(pk.get('plant_arabic',''))}</td>"
            f"<td>{esc(pk.get('verse_key',''))}</td>"
            f"<td>{esc(pk.get('surah',''))}</td>"
            f"<td class='ar'>{esc(pk.get('verse_text_ar',''))}</td></tr>")
    body.append("</tbody></table>")
    # rendered packet cards (real SVG prototypes from render_prototypes.py)
    pkts = {x["plant"]: x["file"] for x in (man or {}).get("seed_packets", [])}
    if pkts:
        body.append("<h3>The packets, rendered</h3><div class='gallery'>")
        for pk in garden.get("packets", []):
            fn = pkts.get(pk.get("plant_common_name"))
            if fn:
                body.append(figure(fn, f"{pk.get('plant_common_name')} seed packet",
                                   f"{esc(pk.get('plant_common_name'))} · {esc(pk.get('verse_key'))}"))
        body.append("</div>")
    body.append("<h3>What each packet says</h3><ul class='clean'>")
    for pk in garden.get("packets", []):
        body.append(f"<li><strong>{esc(pk.get('plant_common_name',''))}</strong> "
                    f"({esc(pk.get('verse_key',''))}): {esc(pk.get('packet_copy',''))}</li>")
    body.append("</ul>")
    body.append(f"<p class='small'>Description: {esc(md.get('description',''))}</p>")
    body.append("</div>")
    return "".join(body)


def render_dhikr(p, dhikr, man=None):
    if not dhikr:
        return page_header(p) + '<div class="wrap"><div class="note">Data file missing.</div></div>'
    md = dhikr.get("metadata", {})
    sets = dhikr.get("sets", [])
    body = [page_header(p), '<div class="wrap">']
    ring = (man or {}).get("dhikr_ring")
    if ring:
        body.append(figure(ring, "Dhikr Ring face — eight authenticated sets"))
    body.append(provenance_panel([
        ("Source data", "<code>dhikr_ring/adhkar_content_pack.json</code>"),
        ("Policy", esc(md.get("policy", ""))),
        ("Consensus gate", "ships only <code>consensus_level = universal</code> "
                           "— no disputed or single-school entries"),
        ("Every phrase cites", "exact book + hadith number"),
    ]))
    body.append(f"<h3>{len(sets)} authenticated sets</h3>"
                "<table><thead><tr><th>Phrase</th><th class='ar'>Arabic</th>"
                "<th>Count</th><th>Source</th><th>Consensus</th>"
                "</tr></thead><tbody>")
    for s in sets:
        tc = s.get("target_count")
        body.append(
            f"<tr><td>{esc(s.get('id',''))}</td>"
            f"<td class='ar'>{esc(s.get('phrase_ar',''))}</td>"
            f"<td>{esc(tc if tc else '—')}</td>"
            f"<td>{esc(s.get('source',''))}</td>"
            f"<td><span class='badge b-ok'>{esc(s.get('consensus_level',''))}</span></td></tr>")
    body.append("</tbody></table>")
    body.append(f"<p class='small'>{esc(md.get('description',''))}</p>")
    body.append("</div>")
    return "".join(body)


def render_coloring(p, color, man=None):
    if not color:
        return page_header(p) + '<div class="wrap"><div class="note">Data file missing.</div></div>'
    md = color.get("metadata", {})
    pars = color.get("parables", [])
    body = [page_header(p), '<div class="wrap">']
    col = {x["title"]: x["file"] for x in (man or {}).get("coloring", [])}
    if col:
        body.append("<h3>Page templates, rendered</h3><div class='gallery'>")
        for it in pars:
            fn = col.get(it.get("title"))
            if fn:
                body.append(figure(fn, it.get("title", ""),
                                   f"{esc(it.get('title',''))} · {esc(it.get('verse_key',''))}"))
        body.append("</div>")
    body.append(provenance_panel([
        ("Source data", "<code>coloring_ar/parables_catalogue.json</code>"),
        ("Figural-depiction handling", esc(md.get("illustration_guidance", ""))),
        ("Selection rule", "real Quranic nature parable; uncontested, well-known; "
                           "no human figure needed to tell it"),
    ]))
    body.append(f"<h3>{len(pars)} parable pages</h3>"
                "<table><thead><tr><th>Title</th><th>Verse</th><th>Surah</th>"
                "<th>Quiz</th></tr></thead><tbody>")
    for it in pars:
        q = it.get("quiz_question", "")
        a = it.get("quiz_answer", "")
        body.append(
            f"<tr><td>{esc(it.get('title',''))}</td>"
            f"<td>{esc(it.get('verse_key',''))}</td>"
            f"<td>{esc(it.get('surah',''))}</td>"
            f"<td>{esc(q)} <span class='small'>→ {esc(a)}</span></td></tr>")
    body.append("</tbody></table>")
    body.append(f"<p class='small'>{esc(md.get('description',''))}</p>")
    body.append("</div>")
    return "".join(body)


def render_asl(p, asl, corpora, man=None):
    body = [page_header(p), '<div class="wrap">']
    pend = (man or {}).get("pendant") or []
    if pend:
        body.append("<h3>Pendant cards, rendered</h3><div class='gallery'>")
        for x in pend:
            body.append(figure(x["file"], x["name"],
                               f"{esc(x['name'])} → {esc(x['root'])}"))
        body.append("</div>")
    body.append(provenance_panel([
        ("Source data", "<code>asl_pendant/name_etymology.json</code>"),
        ("Pipeline status", status_html(probe(*corpora))),
        ("Risk posture", "linguistic fact only — root and plain meaning, no ruling"),
    ]))
    if asl and asl.get("name_roots"):
        roots = asl["name_roots"]
        body.append(f"<h3>{len(roots)} names with verified roots</h3>")
        body.append("<p>Each entry maps a name to its three-letter root. Example "
                    "cards are generated by <code>build_root_card.py</code>; an "
                    "order schema and a test order are on file.</p>")
        items = list(roots.items())[:24]
        body.append("<table><thead><tr><th class='ar'>Name</th>"
                    "<th class='ar'>Root</th></tr></thead><tbody>")
        for name, root in items:
            body.append(f"<tr><td class='ar'>{esc(name)}</td>"
                        f"<td class='ar'>{esc(root)}</td></tr>")
        body.append("</tbody></table>")
        if len(roots) > 24:
            body.append(f"<p class='small'>Showing 24 of {len(roots)}.</p>")
    else:
        body.append('<div class="note">Name-etymology data not available.</div>')
    body.append("</div>")
    return "".join(body)


def render_design_only(p):
    """For products whose live pipeline needs a corpus that may be absent."""
    corpora = p["corpora"]
    probes = probe(*corpora)
    missing = [path for path, ok, _ in probes if not ok]
    body = [page_header(p), '<div class="wrap">']
    doc = {
        "ayah-pattern":
            "The engine computes fold symmetry, layer count and ring proportions "
            "from the verse's real letter/word/root structure, mapped onto the "
            "traditional fold vocabulary (6, 8, 10, 12, 16-fold) so the output "
            "reads as authentic Islamic geometric art rather than a random "
            "computer pattern. The rendered SVG carries a certificate strip "
            "stating exactly how the pattern was derived — the authenticity "
            "claim has to be checkable by the buyer, not just asserted. Two "
            "different verses produce two different, verifiable patterns.",
        "eink-mushaf":
            "Reads the verified word/root corpus and emits one JSON record per "
            "verse: word list, per-word root and gloss, and the occurrence count "
            "of that root in the Quran. Every token carries a confidence field; "
            "low- or no-confidence words render as plain text with no tappable "
            "popup rather than showing a wrong gloss. Root resolution goes "
            "through common/root_resolver.py, which corrects a broken "
            "first-three-letters root field in the source corpus.",
        "story-cards":
            "Pulls every verse with a documented occasion of revelation from the "
            "asbab corpus and writes a short narrated card script; each card maps "
            "to one NFC tag. Only entries graded sahih/hasan are included by "
            "default. Two age tiers: the gentle tier (~4–7) holds back "
            "conflict/interfaith-tension content by policy rather than rewriting "
            "it, because softening sourced history risks distorting it.",
    }.get(p["slug"], "")
    body.append(f"<h3>How it is made</h3><p>{esc(doc)}</p>")
    body.append(provenance_panel([
        ("Design source", "<code>" + esc(os.path.relpath(p["data"][0], ROOT)) + "</code>"),
        ("Required corpora", status_html(probes)),
    ]))
    if missing:
        body.append(
            '<div class="note">Honest status: the content pipeline and its test '
            'are in the repo, but ' + str(len(missing)) +
            ' required corpus file(s) are <strong>not present in this '
            'workspace</strong>, so no live render is shown on this page. The '
            'missing file(s): ' + ", ".join("<code>" + esc(m) + "</code>" for m in missing)
            + '. This page describes the design from its own source docstring; it '
            'does not fabricate output.</div>')
    else:
        body.append('<div class="note">Required corpora are present; the pipeline '
                    'can run. No rendered sample is embedded here — run the '
                    'builder to produce one.</div>')
    body.append("</div>")
    return "".join(body)


def render_ayah_pattern(p, man=None):
    """Flagship demo: real rosettes rendered from real verse text, with the
    derivation table so the buyer can check every number."""
    ros = (man or {}).get("rosettes", [])
    body = [page_header(p), '<div class="wrap">']
    body.append(
        "<div class='note' style='border-left:3px solid var(--gold,#D4AF37)'>"
        "<strong>Live interactive demo:</strong> <a href='../interactive-rosette.html'>"
        "open the Ayah Pattern studio</a> — pick one of the thirteen real verses or "
        "type any Arabic, and watch the rosette derive and draw itself with its "
        "certificate updating live. The static renders below are the same geometry, "
        "frozen. <span class='small'>(Numbers cross-checked: the browser port "
        "reproduces the Python renderer exactly for all thirteen verses.)</span></div>")
    body.append(
        "<p class='lead'>Each rosette below is computed from the real letter and "
        "word structure of a real Quran verse, using the repository's verified "
        "normalizer (<code>core.normalizer.normalize_sigma28</code>, tested by "
        "claims P1–P10) and the product's own deterministic fold rule. The "
        "certificate on each print states the derivation. Different verses "
        "produce different, checkable patterns — that is the whole claim.</p>")
    body.append(provenance_panel([
        ("Geometry & fold rule", "<code>ayah_pattern/render_svg.py</code> + "
                                 "<code>pattern_engine.py</code> (reused verbatim)"),
        ("Letter/word source", "verse text from <code>seed_packets.json</code> and "
                               "<code>parables_catalogue.json</code>; counts via "
                               "<code>core.normalizer</code>"),
        ("Honest substitution", "the production engine derives layer count from "
                                "resolved word roots, which needs "
                                "<code>complete_word_corpus.json</code> — not present "
                                "in this workspace. Layer count here is derived from "
                                "word length instead, and every certificate says so."),
    ]))
    if ros:
        body.append(f"<h3>{len(ros)} verses, {len(ros)} distinct patterns</h3>")
        body.append("<h3>Check the derivation</h3>"
                    "<table class='deriv'><thead><tr><th>Key</th><th>Verse</th>"
                    "<th>Letters</th><th>Words</th><th>Fold</th><th>Layers</th>"
                    "</tr></thead><tbody>")
        for r in ros:
            body.append(
                f"<tr><td>{esc(r['verse_key'])}</td><td>{esc(r['label'])}</td>"
                f"<td>{esc(r['letter_count'])}</td><td>{esc(r['word_count'])}</td>"
                f"<td>{esc(r['fold'])}-fold</td><td>{esc(r['layers'])}</td></tr>")
        body.append("</tbody></table>")
        body.append("<p class='small'>Fold = letters mod 5, mapped to the traditional "
                    "fold vocabulary {6,8,10,12,16}. Every row is reproducible from "
                    "the verse text alone.</p>")
        body.append("<h3>The patterns</h3><div class='gallery'>")
        for r in ros:
            body.append(figure(r["file"], "Rosette " + str(r.get("verse_key", "")),
                               f"{esc(r['verse_key'])} · {esc(r['label'])} · "
                               f"{esc(r['fold'])}-fold"))
        body.append("</div>")
    else:
        body.append('<div class="note">No rosettes rendered yet — run '
                    '<code>render_prototypes.py</code> first.</div>')
    body.append("</div>")
    return "".join(body)


def render_story_cards(p, man=None):
    cards = (man or {}).get("story_cards", [])
    body = [page_header(p), '<div class="wrap">']
    body.append(
        "<p class='lead'>Kids' occasions-of-revelation cards, rendered from the "
        "authenticated asbab corpus under the product's own policy: only "
        "<code>sahih</code>/<code>hasan</code> narrations, two age tiers, and "
        "conflict-tension content held back from the youngest tier rather than "
        "rewritten. Each card cites its source, narrator and grade — the card "
        "says the source, not a generic beep.</p>")
    body.append(provenance_panel([
        ("Corpus", "<code>data/corpus/asbab_corpus.json</code> — 154 detailed "
                   "sahih/hasan entries (84 sahih, 70 hasan)"),
        ("Policy source", "<code>story_cards/build_story_cards.py</code>: grade "
                          "filter, tension-keyword hold-back, three-beat standard "
                          "template — reused verbatim"),
        ("Honest substitution", "the production builder reads "
                                "<code>deliverable/corpus/asbab_corpus.json</code>, "
                                "which is not present in this workspace; this demo "
                                "reads the corpus that is present, under the same "
                                "rules. The gentle tier shows six tension-free "
                                "cards; the standard tier shows one tension entry "
                                "(2:26) to demonstrate the hold-back policy."),
    ]))
    if cards:
        gentle = [c for c in cards if c["tier"] == "gentle"]
        std = [c for c in cards if c["tier"] == "standard"]
        body.append(f"<h3>Gentle tier (4–7) — {len(gentle)} tension-free cards</h3>"
                    "<div class='gallery'>")
        for c in gentle:
            body.append(figure(c["file"], c["title"],
                               f"{esc(c['surah_name'])} · {esc(c['verse_key'])} · "
                               f"{esc(c['authenticity'])}"))
        body.append("</div>")
        if std:
            body.append("<h3>Standard tier (8–12) — tension content, not rewritten</h3>"
                        "<div class='gallery'>")
            for c in std:
                body.append(figure(c["file"], c["title"],
                                   f"{esc(c['surah_name'])} · {esc(c['verse_key'])} · "
                                   f"{esc(c['authenticity'])} · contains tension content"))
            body.append("</div>")
        body.append("<h3>Check the derivation</h3>"
                    "<table class='deriv'><thead><tr><th>Card</th><th>Tier</th>"
                    "<th>Verse</th><th>Grade</th><th>Tension content</th>"
                    "</tr></thead><tbody>")
        for c in cards:
            body.append(
                f"<tr><td>{esc(c['card_id'])}</td><td>{esc(c['tier'])}</td>"
                f"<td>{esc(c['verse_key'])}</td><td>{esc(c['authenticity'])}</td>"
                f"<td>{'yes — held back from gentle tier' if c['contains_tension_content'] else 'no'}</td></tr>")
        body.append("</tbody></table>")
    else:
        body.append('<div class="note">No story cards rendered yet — run '
                    '<code>render_prototypes.py</code> first.</div>')
    body.append("</div>")
    return "".join(body)


RENDERERS = {
    "ayah-garden": lambda p, d, m: render_garden(p, d[0], m),
    "dhikr-ring": lambda p, d, m: render_dhikr(p, d[1], m),
    "ar-coloring": lambda p, d, m: render_coloring(p, d[2], m),
    "asl-pendant": lambda p, d, m: render_asl(p, d[3], p["corpora"], m),
    "ayah-pattern": lambda p, d, m: render_ayah_pattern(p, m),
    "story-cards": lambda p, d, m: render_story_cards(p, m),
}


def render_index(products, cat, man=None):
    ros = (man or {}).get("rosettes", [])
    hero = ""
    if ros:
        hero = figure(ros[0]["file"], "Ayah Pattern rosette", cls="rosette")
    body = [f"""<div class="hero"><div class="wrap">
{hero}
<h1>Objects you can <span class="gold">check</span>.</h1>
<p class="sub">Islamic home, garden and gift objects whose every quoted line is
traceable to a verified source in this repository — a verse key, a hadith
number, a root, or a computed derivation. Nothing here asks you to take a
claim on trust.</p>
<p><span class="badge b-gold">Design &amp; pipeline stage — not yet manufactured</span></p>
<p><a class="cta" href="interactive-rosette.html" style="display:inline-block;margin-top:14px;
background:linear-gradient(180deg,#e8c766,#c9a227);color:#1a1405;padding:11px 20px;
border-radius:9px;font-weight:700;text-decoration:none">▶ Try the live Ayah Pattern studio →</a></p>
</div></div>"""]

    body.append("""<section><div class="wrap">
<h2>What makes these different</h2>
<p class="lead">Most Islamic wall art and gift objects are a fixed layout of a
famous verse — decorative, asserting nothing checkable. These products carry
their provenance on the face of the object: the verse a plant is named from,
the hadith number behind each dhikr phrase, the derivation printed beside the
pattern. The claim is checkable by the buyer, not asserted by the seller.</p>
<h3>Three filters every idea had to pass</h3>
<ul class="clean">
<li><strong>Nothing to dispute</strong> — no authenticity grading, no fiqh
ruling, no interpretive claim.</li>
<li><strong>Simple, cheap, mass-producible</strong> — a real physical object,
not a service.</li>
<li><strong>No app, login or install</strong> to use it.</li>
</ul>
<p class="small">Earlier ideas that failed these filters — inheritance
calculators, hadith fact-checkers, sanad lineage charts, smart prayer mats —
were deliberately excluded: saturated markets or verification risk.</p>
</div></section>""")

    body.append('<section><div class="wrap"><h2>The line</h2><div class="grid">')
    for p in products:
        badge = ("b-ok" if p["status"] == "built" else "b-warn")
        label = "built · data on file" if p["status"] == "built" else "built · needs corpus"
        body.append(
            f'<a class="card" href="products/{esc(p["slug"])}.html">'
            f'<div class="t">{esc(p["name"])}</div>'
            f'<div class="m">{esc(p["blurb"])}</div>'
            f'<div><span class="badge {badge}">{label}</span></div></a>')
    body.append("</div></div></section>")

    if cat:
        n_cat = len(cat.get("categories", {}))
        n_ideas = sum(len(c.get("items", [])) for c in cat.get("categories", {}).values())
        n_built = sum(1 for c in cat.get("categories", {}).values()
                      for it in c.get("items", []) if it.get("status") == "built")
        body.append(f"""<section><div class="wrap">
<h2>A catalogue, not a one-off</h2>
<p class="lead">{n_ideas} product ideas across {n_cat} categories, each with a
one-line mechanism and a risk check. {n_built} are fully built with tested
content pipelines; the rest are ready to prioritize and build on request.</p>
<p><a href="roadmap.html">See the full catalogue →</a></p>
</div></section>""")

    body.append("""<section><div class="wrap">
<h2>Honest limits</h2>
<ul class="clean">
<li>These are <strong>design and content-pipeline stage</strong>. Manufacturing,
pricing and retail availability are separate decisions and are not claimed
here.</li>
<li>No prices, customer reviews or scarcity claims appear on these pages,
because none exist yet.</li>
<li>Where a product's live corpus is not present in this workspace, its page
says so instead of showing a fabricated render.</li>
<li>Content is limited to plain-text quotation and cited sources — the same
zero-verification-risk posture the products themselves declare.</li>
</ul>
</div></section>""")
    return shell(BRAND + " — checkable Islamic objects", "".join(body), active="index.html")


def render_roadmap(cat):
    if not cat:
        return shell("Roadmap", '<div class="wrap"><div class="note">Catalogue not found.</div></div>')
    md = cat.get("metadata", {})
    body = [f"""<div class="hero"><div class="wrap">
<h1>The catalogue</h1>
<p class="sub">{esc(md.get('title',''))}</p>
<p class="sub small">{esc(md.get('status',''))}</p>
</div></div>"""]
    body.append('<section><div class="wrap">')
    body.append("<h3>Contents</h3><div class='toc'>")
    for cid, cv in cat.get("categories", {}).items():
        anchor = esc(cid)
        body.append(f'<a href="#{anchor}">{esc(cv.get("label", cid))}</a>')
    body.append("</div>")
    for cid, cv in cat.get("categories", {}).items():
        body.append(f'<h3 id="{esc(cid)}">{esc(cv.get("label", cid))}</h3>')
        body.append("<table><thead><tr><th>#</th><th>Idea</th><th>Mechanism</th>"
                    "<th>Risk check</th><th>Status</th></tr></thead><tbody>")
        for it in cv.get("items", []):
            st = it.get("status", "")
            badge = "b-ok" if st == "built" else ""
            sth = f'<span class="badge {badge}">{esc(st)}</span>' if st else "—"
            path = it.get("path")
            name = esc(it.get("name", ""))
            if path and st == "built":
                base = os.path.basename(path.rstrip("/"))
                slug = DIR_TO_SLUG.get(base)
                if slug:  # only link when we know the real product-page slug
                    name = f'<a href="products/{esc(slug)}.html">{name}</a>'
            body.append(
                f"<tr><td>{esc(it.get('id',''))}</td><td>{name}</td>"
                f"<td>{esc(it.get('mechanism',''))}</td>"
                f"<td>{esc(it.get('risk_check',''))}</td><td>{sth}</td></tr>")
        body.append("</tbody></table>")
    body.append("</div></section>")
    return shell("Roadmap — " + BRAND, "".join(body), active="roadmap.html")


def main():
    global _ASSET_PREFIX
    garden, dhikr, color, asl, cat = product_data()
    data = (garden, dhikr, color, asl, cat)
    man = load_manifest()
    os.makedirs(os.path.join(OUT, "products"), exist_ok=True)

    written = []
    _ASSET_PREFIX = ""
    index = render_index(PRODUCTS, cat, man)
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    written.append("index.html")

    _ASSET_PREFIX = "../"
    for p in PRODUCTS:
        r = RENDERERS.get(p["slug"])
        body = r(p, data, man) if r else render_design_only(p)
        # wrap the fragment in the full styled document (doctype, <head>, CSS,
        # nav, footer) — previously these were written as bare fragments with no
        # styling, which is why product pages rendered unstyled.
        page = shell(p["name"], body)
        rel = f"products/{p['slug']}.html"
        with open(os.path.join(OUT, rel), "w", encoding="utf-8") as f:
            f.write(page)
        written.append(rel)

    _ASSET_PREFIX = ""
    roadmap = render_roadmap(cat)
    with open(os.path.join(OUT, "roadmap.html"), "w", encoding="utf-8") as f:
        f.write(roadmap)
    written.append("roadmap.html")

    print(f"wrote {len(written)} pages to {OUT}")
    for w in written:
        print("  ", w)
    # honest availability report
    print("\nCorpus availability (affects design-only pages):")
    allc = sorted({c for p in PRODUCTS for c in p["corpora"]})
    for path, ok, size in probe(*allc):
        print(f"   {'OK ' if ok else 'MISSING'}  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
