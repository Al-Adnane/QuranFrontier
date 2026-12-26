#!/usr/bin/env python3
"""Builds the storefront for the six approved physical products (v2, from scratch).

Output: deliverable/landing_pages/store/  (index.html + products/*.html)
Hand-written static assets: store/assets/store.css, store/assets/scenes.js,
store/assets/vendor/three.min.js (three.js r150, classic script for file://).

Sources (see docs/SPEC_PHYSICAL_PRODUCTS_LANDING_2026-12-25.md):
  * Verse text: quran.ai fetch_quran, edition ar-uthmani-hafs, fetched
    2026-12-25 under grounding nonce gnd-6b2e13b14b3f843b2637e48ed49003c8.
  * Rosette derivation: research/science/ops/artifacts/output/
    qurancom_morphology_NNN.json (roots per word; dict keyed by verse).
  * Seed packet names and grow notes: deliverable/physical_products/
    ayah_garden/seed_packets.json.

Run:  python3 deliverable/landing_pages/build_store.py          (build + check)
      python3 deliverable/landing_pages/build_store.py --check   (check only)
"""
from __future__ import annotations

import glob
import html
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
STORE = os.path.join(HERE, "store")
PRODUCTS_DIR = os.path.join(STORE, "products")
MORPH_DIR = os.path.join(REPO, "research", "science", "ops", "artifacts", "output")
SEED = os.path.join(REPO, "deliverable", "physical_products", "ayah_garden", "seed_packets.json")

BRAND = "The Provenance Collection"
BRAND_NOTE = "working title"
QUOTE_ADDRESS = "orders@example.invalid"  # placeholder until the owner sets it
VERIFIED_ON = "2026-12-25"
GROUNDING = "quran.ai, edition ar-uthmani-hafs, fetched 2026-12-25"

# Verse text exactly as returned by quran.ai fetch_quran (ar-uthmani-hafs).
VERSE_TEXT = {
    "2:26": "۞ إِنَّ ٱللَّهَ لَا يَسْتَحْىِۦٓ أَن يَضْرِبَ مَثَلًا مَّا بَعُوضَةً فَمَا فَوْقَهَا ۚ فَأَمَّا ٱلَّذِينَ ءَامَنُوا۟ فَيَعْلَمُونَ أَنَّهُ ٱلْحَقُّ مِن رَّبِّهِمْ ۖ وَأَمَّا ٱلَّذِينَ كَفَرُوا۟ فَيَقُولُونَ مَاذَآ أَرَادَ ٱللَّهُ بِهَـٰذَا مَثَلًا ۘ يُضِلُّ بِهِۦ كَثِيرًا وَيَهْدِى بِهِۦ كَثِيرًا ۚ وَمَا يُضِلُّ بِهِۦٓ إِلَّا ٱلْفَـٰسِقِينَ",
    "27:18": "حَتَّىٰٓ إِذَآ أَتَوْا۟ عَلَىٰ وَادِ ٱلنَّمْلِ قَالَتْ نَمْلَةٌ يَـٰٓأَيُّهَا ٱلنَّمْلُ ٱدْخُلُوا۟ مَسَـٰكِنَكُمْ لَا يَحْطِمَنَّكُمْ سُلَيْمَـٰنُ وَجُنُودُهُۥ وَهُمْ لَا يَشْعُرُونَ",
    "29:41": "مَثَلُ ٱلَّذِينَ ٱتَّخَذُوا۟ مِن دُونِ ٱللَّهِ أَوْلِيَآءَ كَمَثَلِ ٱلْعَنكَبُوتِ ٱتَّخَذَتْ بَيْتًا ۖ وَإِنَّ أَوْهَنَ ٱلْبُيُوتِ لَبَيْتُ ٱلْعَنكَبُوتِ ۖ لَوْ كَانُوا۟ يَعْلَمُونَ",
    "95:1": "وَٱلتِّينِ وَٱلزَّيْتُونِ",
    "19:25": "وَهُزِّىٓ إِلَيْكِ بِجِذْعِ ٱلنَّخْلَةِ تُسَـٰقِطْ عَلَيْكِ رُطَبًا جَنِيًّا",
    "112:1": "قُلْ هُوَ ٱللَّهُ أَحَدٌ",
}

FOLDS = [6, 8, 10, 12, 16]  # pattern_engine.VALID_FOLDS


# ---------------------------------------------------------------- derivation
def morph_entry(verse_key: str) -> dict:
    for path in sorted(glob.glob(os.path.join(MORPH_DIR, "qurancom_morphology_*.json"))):
        data = json.load(open(path, encoding="utf-8"))
        verses = data.get("verses", {})
        if verse_key in verses:
            return verses[verse_key]
    raise ValueError(f"{verse_key} not in morphology files")


def base_letters(text: str) -> int:
    """Base Arabic letters: U+0621-U+064A plus alef wasla U+0671, no tatweel.
    Diacritics and Quranic marks are not counted. The method is stated on the page."""
    return sum(
        1 for ch in text
        if (("ء" <= ch <= "ي") or ch == "ٱ") and ch != "ـ"
    )


def derive_rosette(verse_key: str) -> dict:
    entry = morph_entry(verse_key)
    words = entry["words"]
    roots = [w["root"] for w in words if w.get("root")]
    unique = sorted(set(roots))
    counts = Counter(roots)
    dominant = max(counts.items(), key=lambda kv: (kv[1], kv[0]))[0] if counts else None
    letters = base_letters(VERSE_TEXT[verse_key])
    return {
        "verse_key": verse_key,
        "word_count": len(words),
        "letters": letters,
        "unique_roots": len(unique),
        "dominant_root": dominant,
        "fold": FOLDS[letters % len(FOLDS)],
        "layers": max(2, min(5, len(unique) // 3 + 1)),
        "inner": round(0.35 + 0.05 * (len(words) % 6), 3),
    }


def seed_packets() -> dict:
    data = json.load(open(SEED, encoding="utf-8"))
    return {p["verse_key"]: p for p in data["packets"]}


# ---------------------------------------------------------------- helpers
def esc(s: str) -> str:
    return html.escape(s, quote=True)


def head(title: str, depth: int) -> str:
    prefix = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | {esc(BRAND)}</title>
<link rel="stylesheet" href="{prefix}assets/store.css">
</head>
<body>
"""


def top(depth: int) -> str:
    base = "../" * depth
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <a class="mark" href="{base}index.html">{esc(BRAND)}</a>
  <p class="status-note">{esc(BRAND_NOTE)}. Nothing here is in production yet.</p>
  <nav aria-label="Main">
    <a href="{base}index.html#objects">Objects</a>
    <a href="{base}index.html#ordering">Ordering</a>
    <a href="{base}index.html#checks">Checks</a>
  </nav>
</header>
"""


def foot(depth: int) -> str:
    base = "../" * depth
    return f"""<footer class="foot">
  <p>Quran text checked on {VERIFIED_ON} against {esc(GROUNDING)}.</p>
  <p>Prices are on request. Costing is not finished for any object. The quote address is a placeholder until the owner sets it.</p>
  <p><a href="{base}index.html">Back to all six objects</a></p>
</footer>
</body>
</html>
"""


def mail(subject: str) -> str:
    return f"mailto:{QUOTE_ADDRESS}?subject=" + html.escape(subject, quote=True).replace(" ", "%20")


def verse(ref: str) -> str:
    return f"""<figure class="verse">
  <blockquote dir="rtl" lang="ar">{esc(VERSE_TEXT[ref])}</blockquote>
  <figcaption>Quran {esc(ref)}. Text from {esc(GROUNDING)}.</figcaption>
</figure>"""


# ---------------------------------------------------------------- content
def objects(seeds: dict) -> list[dict]:
    rosette = derive_rosette("112:1")
    garden_first = seeds.get("95:1")
    return [
        {
            "slug": "muqarnas-lamp",
            "scene": "muqarnas",
            "world": "graphite",
            "name": "Muqarnas lattice lamp",
            "short": "A lamp that throws its own lattice onto the wall.",
            "lede": "One bulb sits inside a three-tier lattice of brass slats. The light comes out in star-shaped pools across the ceiling and the walls. No text, no switch to learn, one socket.",
            "who": [
                "Someone who wants low, warm light in a bedroom or a reading corner",
                "A person choosing a gift for a new home or a wedding",
                "A guest room or small shop that wants one object to look at",
            ],
            "made": "Three tiers of thin brass slats around a single bulb, with two star rings top and bottom.",
            "state": [
                "Material and finish are not chosen yet.",
                "The 3D view is a design view. Its proportions are illustrative.",
                "The bulb, the socket and heat at the slats have not been tested.",
            ],
            "verses": [],
        },
        {
            "slug": "ayah-rosette",
            "scene": "rosette",
            "world": "bone",
            "name": "Ayah rosette",
            "short": "A rosette whose numbers come from a verse, and the working is printed on it.",
            "lede": "The star's fold count, its number of layers and the depth of its points are worked out from the words of a verse you choose. Pick another verse and the object changes. This page shows the working for one verse.",
            "who": [
                "A buyer who wants a wall piece with a design they can explain",
                "A mosque, school or study room that wants geometric art without calligraphy",
                "A family that chooses a verse and wants the object to follow from it",
            ],
            "made": "Stacked laser-cut layers in brass-coloured board, one layer per derived level.",
            "state": [
                "Each new verse needs its own working before it is offered.",
                "The letter count is a count of base letters. It may differ from the count the older engine used, so the method is printed here.",
                "Layer and fold counts are shown for 112:1 only.",
            ],
            "verses": ["112:1"],
            "rosette": rosette,
        },
        {
            "slug": "ayah-garden-packets",
            "scene": "packet",
            "world": "paper",
            "name": "Ayah garden seed packets",
            "short": "Six seed packets for plants the Quran names, each quoting its verse.",
            "lede": "Each packet is for one plant the Quran names. It quotes the verse that names the plant and gives one practical grow note. The packet is a card with seeds, not a live plant.",
            "who": [
                "A family starting a growing project around a verse",
                "A school or nursery running a lesson on the plants of the Quran",
                "A gift for someone who likes to grow things",
            ],
            "made": "A printed card sealed around a seed pouch, with the verse on the back.",
            "state": [
                "Live plants are not included. Each grow note says where to find a sapling nearby.",
                "The packet copy in the repository includes the surah opening line for 95:1. This page quotes the verse alone.",
            ],
            "verses": ["95:1", "19:25"],
            "packets": [seeds[k] for k in ("95:1", "19:25") if k in seeds],
            "garden_first": garden_first,
        },
        {
            "slug": "brass-web",
            "scene": "web",
            "world": "verdigris",
            "name": "Brass web",
            "short": "A laser-cut brass web that copies itself onto the wall in sunlight.",
            "lede": "Spokes and rings cut from brass. Hang it where the sun crosses the window and the shadow on the wall repeats the pattern. The tag quotes Surah Al-Ankabut, verse 41.",
            "who": [
                "Someone who wants one object for a window that gets afternoon sun",
                "A science or nature teacher who uses the spider as a lesson",
                "A gift for a child who likes patterns",
            ],
            "made": "A single laser-cut brass disc with spokes and spiral rings, on a cord.",
            "state": [
                "Brass gauge and finish are not chosen yet.",
                "The English translation for the tag is not printed here. It will come from a cited edition before print.",
            ],
            "verses": ["29:41"],
        },
        {
            "slug": "tunnel-box",
            "scene": "box",
            "world": "birch",
            "name": "Ant tunnel box",
            "short": "A small wooden puzzle box with tunnels on its faces and a sliding lid.",
            "lede": "Slide the lid, find the catch, and open the tunnels. The whole puzzle is cut from one wooden block. The card quotes Surah An-Naml, verse 18, where an ant speaks to her colony.",
            "who": [
                "Children and adults who like hand puzzles",
                "Gifts for teachers and for families with young children",
                "Libraries and toy shops that stock learning objects",
            ],
            "made": "A wooden block with three tunnel openings, a sliding lid and a hidden catch.",
            "state": [
                "The lid and the catch have not been tested on a physical prototype.",
                "Wood species and size are not chosen. The 3D view is illustrative.",
            ],
            "verses": ["27:18"],
        },
        {
            "slug": "amber-gnat",
            "scene": "gnat",
            "world": "amber",
            "name": "Gnat in amber resin",
            "short": "A printed gnat sealed in amber-coloured resin, on a keychain.",
            "lede": "A printed gnat hangs inside clear resin on a brass loop. The tag quotes Surah Al-Baqarah, verse 26, which names the gnat as an example.",
            "who": [
                "Someone who carries small objects and likes a conversation piece",
                "A student or teacher who collects small things",
                "A museum or nature shop that stocks small, sourced objects",
            ],
            "made": "Clear resin cast around a printed insect, on a brass ring.",
            "state": [
                "Resin, colour and insert print have not been tested.",
                "The English translation for the tag is not printed here. It will come from a cited edition before print.",
            ],
            "verses": ["2:26"],
        },
    ]


STATUS_ROWS = [
    ("Model", "Built as a design view"),
    ("Prototype", "Not made yet"),
    ("Price", "On request"),
]


# ---------------------------------------------------------------- pages
def preview_attrs(o: dict) -> str:
    """Label and derivation attributes for the storefront preview, same data as the product page."""
    attrs = ""
    if o.get("packets"):
        pk = o["packets"][0]
        attrs += " data-label='" + esc(json.dumps({
            "title": pk["plant_common_name"], "arabic": pk["plant_arabic"],
            "ref": "Quran " + pk["verse_key"]}, ensure_ascii=False)) + "'"
    if o.get("rosette"):
        r = o["rosette"]
        attrs += " data-derive='" + esc(json.dumps({"fold": r["fold"], "layers": r["layers"], "inner": r["inner"]})) + "'"
    return attrs


def product_page(o: dict) -> str:
    parts = [head(o["name"], 1), top(1)]
    label = ""
    if o.get("packets"):
        pk = o["packets"][0]
        label = " data-label='" + esc(json.dumps({
            "title": pk["plant_common_name"], "arabic": pk["plant_arabic"],
            "ref": "Quran " + pk["verse_key"]}, ensure_ascii=False)) + "'"
    derive = ""
    if o.get("rosette"):
        r = o["rosette"]
        derive = " data-derive='" + esc(json.dumps({"fold": r["fold"], "layers": r["layers"], "inner": r["inner"]})) + "'"

    parts.append(f"""<main id="main" class="product" data-world="{esc(o['world'])}">
<section class="stage-section">
  <figure class="viewer" data-scene="{esc(o['scene'])}"{label}{derive} aria-label="3D view of {esc(o['name'])}">
    <p class="fallback">Your browser cannot show the 3D view here. The details on this page still apply.</p>
    <p class="loading">Building the model</p>
    <p class="viewer-hint">Drag to turn. Click, then use the plus and minus keys to zoom.</p>
  </figure>
  <div class="intro">
    <h1>{esc(o['short'])}</h1>
    <p class="lede">{esc(o['lede'])}</p>
    <p class="actions"><a class="button" href="{mail(o['name'])}">Request a quote</a><a class="text-link" href="#details">What it is made of</a></p>
    <dl class="status">{''.join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in STATUS_ROWS)}</dl>
  </div>
</section>

<section class="block" id="details">
  <h2>Who it is for</h2>
  <ul class="plain">{''.join(f'<li>{esc(x)}</li>' for x in o['who'])}</ul>
</section>

<section class="block">
  <h2>What it is made of</h2>
  <p>{esc(o['made'])}</p>
</section>
""")

    for ref in o.get("verses", []):
        parts.append(f"""<section class="block scripture">
  <h2>The verse</h2>
  {verse(ref)}
</section>
""")

    if o.get("packets"):
        parts.append('<section class="block"><h2>Two of the six packets</h2><div class="packets">')
        for pk in o["packets"]:
            parts.append(f"""<article>
  <p class="ar" dir="rtl" lang="ar">{esc(pk['plant_arabic'])}</p>
  <h3>{esc(pk['plant_common_name'])}</h3>
  <p class="meta">Surah {esc(pk['surah'])}, verse {esc(pk['verse_key'].split(':')[1])}</p>
  <p>{esc(pk['packet_copy'])}</p>
  <p class="meta">{esc(pk['grow_tip'])}</p>
</article>""")
        parts.append("</div></section>")

    if o.get("rosette"):
        r = o["rosette"]
        parts.append(f"""<section class="block working" id="working">
  <h2>How the numbers were reached</h2>
  <p>The example is verse {esc(r['verse_key'])}. Each step below uses only the verse and its root data, so you can check it.</p>
  <ol class="chain">
    <li><span class="value">{r['letters']}</span><span class="label">base letters in the verse</span></li>
    <li><span class="value">{r['fold']}-fold</span><span class="label">letters mod 5, mapped to 6, 8, 10, 12 or 16</span></li>
    <li><span class="value">{r['unique_roots']}</span><span class="label">distinct word roots, from the morphology file</span></li>
    <li><span class="value">{r['layers']} layers</span><span class="label">roots divided by 3, plus 1, kept between 2 and 5</span></li>
    <li><span class="value">{r['inner']}</span><span class="label">depth of star points, from the {r['word_count']} words</span></li>
  </ol>
  <p class="meta">The dominant root in this verse is {esc(r['dominant_root'] or 'none')}. Root data comes from the qurancom morphology files in the repository, which cover all 6,236 verses.</p>
  <p class="meta">The older pattern engine reads a word corpus that is not in the repository. This page does not use it.</p>
</section>
""")

    parts.append(f"""<section class="block open">
  <h2>What is not settled</h2>
  <ul class="plain">
    <li>The contents above describe the intended object. None has been made yet.</li>
    {''.join(f'<li>{esc(x)}</li>' for x in o['state'])}
  </ul>
</section>

<section class="block ordering" id="ordering-{esc(o['slug'])}">
  <h2>Ordering</h2>
  <ol class="steps">
    <li><strong>Quote.</strong> Send the quantity and the delivery place.</li>
    <li><strong>Sample.</strong> One sample is made and you approve it.</li>
    <li><strong>Run.</strong> The batch is made to the approved sample.</li>
    <li><strong>Delivery.</strong> It ships with its verse card.</li>
  </ol>
  <p class="actions"><a class="button" href="{mail(o['name'])}">Request a quote for {esc(o['name'])}</a></p>
  <p class="meta">Prices are on request. Costing is not finished for this object.</p>
</section>
</main>
<script src="../assets/vendor/three.min.js"></script>
<script src="../assets/scenes.js"></script>
""")
    parts.append(foot(1))
    return "".join(parts)


def index_page(items: list[dict]) -> str:
    parts = [head("Objects from the Quran's own words and patterns", 0), top(0)]
    hero = next(o for o in items if o["slug"] == "ayah-rosette")
    parts.append(f"""<main id="main">
<section class="opening">
  <div class="opening-text">
    <h1>Objects cut from the Quran's own words and patterns.</h1>
    <p class="lede">Six physical pieces, each with a 3D view you can turn. Every verse is quoted from a checked source. Every number on a design page can be followed back to its verse.</p>
    <p class="actions"><a class="button" href="#objects">See the six objects</a></p>
  </div>
  <figure class="hero-art" data-world="{esc(hero['world'])}" aria-label="Turning 3D view of the ayah rosette">
    <span class="row-world" data-scene-preview="{esc(hero['scene'])}"{preview_attrs(hero)}></span>
    <figcaption>Ayah rosette, 3D view. Its {hero['rosette']['fold']}-fold star and {hero['rosette']['layers']} layers come from verse {hero['rosette']['verse_key']}.</figcaption>
  </figure>
</section>

<section class="objects" id="objects" aria-label="The six objects">
""")
    for i, o in enumerate(items):
        flip = " flip" if i % 2 else ""
        parts.append(f"""<article class="row{flip}" data-world="{esc(o['world'])}">
  <a class="row-art" href="products/{esc(o['slug'])}.html" aria-label="Open {esc(o['name'])}">
    <span class="row-world" data-scene-preview="{esc(o['scene'])}"{preview_attrs(o)}></span>
  </a>
  <div class="row-text">
    <h2><a href="products/{esc(o['slug'])}.html">{esc(o['name'])}</a></h2>
    <p>{esc(o['short'])}</p>
    <p class="meta">Prototype not made. Price on request.</p>
    <p class="actions"><a class="text-link" href="products/{esc(o['slug'])}.html">Open the object and its 3D view</a></p>
  </div>
</article>
""")
    parts.append("""</section>

<section class="block" id="ordering">
  <h2>Ordering</h2>
  <ol class="steps">
    <li><strong>Choose an object.</strong> Each page has its own 3D view and a quote form link.</li>
    <li><strong>Send a quote request.</strong> Quantity and delivery place let us cost the order.</li>
    <li><strong>Approve a sample.</strong> One sample is made and you approve it before any batch.</li>
    <li><strong>Batch and delivery.</strong> The batch matches the approved sample.</li>
  </ol>
  <p class="meta">Prices are on request. No object has costing finished yet, so no prices are shown.</p>
</section>

<section class="block" id="checks">
  <h2>What is checked</h2>
  <ul class="plain">
    <li>Each Quran quote is fetched from quran.ai, edition ar-uthmani-hafs, and kept exactly as returned.</li>
    <li>Root data for the rosette comes from the qurancom morphology files.</li>
    <li>No page makes a claim about rulings. Quotes are printed with their reference and nothing is added to them.</li>
    <li>The dhikr ring is not offered. Its content is waiting for scholar review.</li>
    <li>Story cards are not offered. Their occasion-of-revelation content has not been graded.</li>
  </ul>
</section>
</main>
<script src="assets/vendor/three.min.js"></script>
<script src="assets/scenes.js"></script>
""")
    parts.append(foot(0))
    return "".join(parts)


# ---------------------------------------------------------------- checks
FORBIDDEN = [
    (re.compile(r"[$€£]"), "currency symbol"),
    (re.compile(r"\b(MAD|USD|EUR|GBP|SAR)\b"), "currency code"),
    (re.compile(r"\bAI\b"), "AI wording"),
    (re.compile(r"[\U0001F300-\U0001FAFF☀-➿]"), "emoji"),
    (re.compile(r"[→←]"), "arrow glyph"),
    (re.compile(r"\b(testimonial|guaranteed|limited time|best price|buy now)\b", re.I), "sales pressure"),
]


def check(items: list[dict]) -> int:
    fails = 0
    scenes_js = open(os.path.join(STORE, "assets", "scenes.js"), encoding="utf-8").read()
    css = open(os.path.join(STORE, "assets", "store.css"), encoding="utf-8").read()
    pages = [os.path.join(STORE, "index.html")] + [
        os.path.join(PRODUCTS_DIR, o["slug"] + ".html") for o in items]
    texts = {}
    for path in pages:
        if not os.path.exists(path):
            print("MISSING", path); fails += 1; continue
        texts[path] = open(path, encoding="utf-8").read()
    for path, text in texts.items():
        name = os.path.relpath(path, STORE)
        for rx, label in FORBIDDEN:
            hits = rx.findall(text)
            if hits:
                print(f"FAIL {name}: {label}: {hits[:3]}"); fails += 1
        for ref in re.findall(r'(?:href|src)="([^"#]+)"', text):
            if ref.startswith(("http", "mailto:")):
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(path), ref))
            if not os.path.exists(target):
                print(f"FAIL {name}: broken link {ref}"); fails += 1
        if "text-transform" in css and "uppercase" in css:
            print("FAIL store.css: uppercase labels"); fails += 1
    for o in items:
        path = os.path.join(PRODUCTS_DIR, o["slug"] + ".html")
        if path not in texts:
            continue
        text = texts[path]
        for ref in o.get("verses", []):
            if html.escape(VERSE_TEXT[ref], quote=True) not in text:
                print(f"FAIL {o['slug']}: verse {ref} not verbatim"); fails += 1
        if f'data-scene="{o["scene"]}"' not in text:
            print(f"FAIL {o['slug']}: scene attribute missing"); fails += 1
        if f"{o['scene']}:" not in scenes_js:
            print(f"FAIL {o['slug']}: scene '{o['scene']}' not in scenes.js"); fails += 1
        if o.get("rosette"):
            r = o["rosette"]
            for needle in [f"<span class=\"value\">{r['letters']}</span>",
                           f"<span class=\"value\">{r['fold']}-fold</span>",
                           f"<span class=\"value\">{r['layers']} layers</span>",
                           f"<span class=\"value\">{r['inner']}</span>"]:
                if needle not in text:
                    print(f"FAIL {o['slug']}: derived value missing: {needle}"); fails += 1
    d = derive_rosette("112:1")
    if (d["letters"], d["fold"], d["layers"], d["inner"]) != (11, 8, 2, 0.55):
        print("FAIL rosette derivation changed:", d); fails += 1
    print(f"checked {len(texts)} pages; failures: {fails}")
    return fails


# ---------------------------------------------------------------- main
def main() -> int:
    seeds = seed_packets()
    items = objects(seeds)
    if "--check" not in sys.argv:
        os.makedirs(PRODUCTS_DIR, exist_ok=True)
        with open(os.path.join(STORE, "index.html"), "w", encoding="utf-8") as f:
            f.write(index_page(items))
        for o in items:
            with open(os.path.join(PRODUCTS_DIR, o["slug"] + ".html"), "w", encoding="utf-8") as f:
                f.write(product_page(o))
        print(f"wrote index.html and {len(items)} product pages to {STORE}")
    return 1 if check(items) else 0


if __name__ == "__main__":
    sys.exit(main())
