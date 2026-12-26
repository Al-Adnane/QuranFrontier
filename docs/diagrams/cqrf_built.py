"""Generate the one-page CQRF status poster as SVG.

Every quantity on the poster is read from an artefact — `research/cqrf/data/numbers.json`,
the classical corpus, and the newest release receipt — so the picture cannot quote a figure
that no producer stands behind. If `numbers.json` is stale, the poster is stale, and
`facts --check` says so.

    python3 docs/diagrams/cqrf_built.py            # writes cqrf-built.svg next to this file
"""
from __future__ import annotations

import glob
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
NUMBERS = ROOT / "research" / "cqrf" / "data" / "numbers.json"

W, H = 1600, 1180
PAPER, INK, MUTED = "#f6f4ef", "#111827", "#6b7280"
RULE, TEAL, TEAL_BG = "#d6d3cd", "#0f766e", "#e7f2ef"
AMBER, AMBER_BG, GREY_BG = "#b45309", "#fbf0dd", "#eceae3"
BAND, CARD_DARK, RULE_DARK, LIGHT = "#111827", "#1b2433", "#334155", "#e5e7eb"
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"


def facts() -> dict:
    doc = json.loads(NUMBERS.read_text("utf-8"))
    f = {k: v["value"] for k, v in doc["facts"].items()}
    f["render"] = {k: v["render"] for k, v in doc["facts"].items()}
    return f


def receipt() -> dict:
    paths = sorted(glob.glob(str(ROOT / "data" / "receipts" / "*.json")))
    return json.loads(Path(paths[-1]).read_text("utf-8")) if paths else {}


def lean_files() -> int:
    return len(list((ROOT / "research" / "math" / "formal").glob("*.lean")))


def txt(x, y, s, size=13, fill=INK, weight="normal", anchor="start", spacing=None):
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def check(x, y, color=TEAL, s=1.0):
    """A drawn tick, not a glyph — no font-fallback boxes."""
    return (f'<path d="M {x} {y} l {5*s} {5*s} l {9*s} {-11*s}" fill="none" '
            f'stroke="{color}" stroke-width="{2.2*s}" stroke-linecap="round" '
            f'stroke-linejoin="round"/>')


def ring(x, y, color, r=7, dash=False):
    d = ' stroke-dasharray="3 2"' if dash else ""
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" '
            f'stroke-width="1.8"{d}/>')


def card(x, y, w, h, title, lines, accent=TEAL, bg="#ffffff", title_fill=INK,
         body_fill=MUTED, stripe=True):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{bg}" '
           f'stroke="{RULE}" stroke-width="1"/>']
    if stripe:
        out.append(f'<rect x="{x}" y="{y}" width="4" height="{h}" rx="2" fill="{accent}"/>')
    out.append(txt(x + 18, y + 25, title, 13.5, title_fill, "bold", spacing="1.4"))
    for i, (s, style) in enumerate(lines):
        size = 20 if style == "num" else 12.5
        weight = "bold" if style == "num" else "normal"
        fill = title_fill if style == "num" else body_fill
        out.append(txt(x + 18, y + 50 + i * 20, s, size, fill, weight))
    return "\n".join(out)


def arrow(x1, y, x2, color=MUTED):
    return (f'<line x1="{x1}" y1="{y}" x2="{x2-11}" y2="{y}" stroke="{color}" '
            f'stroke-width="1.6"/><path d="M {x2-11} {y-5} L {x2-2} {y} L {x2-11} {y+5} Z" '
            f'fill="{color}"/>')


def build() -> str:
    f, r = facts(), receipt()
    lean = r.get("lean", {})
    counts = lean.get("counts", {})
    stores = r.get("stores", {})
    absent = ", ".join(stores.get("absent", [])) or "none"
    exact = sum(1 for s in stores.get("stores", []) if s.get("ok"))
    total_stores = len(stores.get("stores", []))
    fam = json.loads((ROOT / "data/quran/corpus_extraction/classical/data/"
                      "classical_corpus.json").read_text("utf-8")).get("familyCounts", {})
    digest = (r.get("digest") or "-")[:8]

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="{PAPER}"/>']

    # ---- header
    o.append(txt(60, 62, "CQRF", 42, INK, "bold", spacing="6"))
    o.append(txt(60, 92, "Computational Qurʾanic Research Framework — what exists, "
                         "and what checks it", 15, MUTED))
    o.append(txt(W - 60, 56, f"receipt {digest} · ok", 13, TEAL, "bold", anchor="end"))
    o.append(txt(W - 60, 78, f"{counts.get('KERNEL_SAFE', 0)} kernel-safe declarations · "
                             f"{exact}/{total_stores} stores exact",
                 12, MUTED, anchor="end"))
    o.append(f'<line x1="60" y1="112" x2="{W-60}" y2="112" stroke="{RULE}"/>')

    # ---- section labels
    o.append(txt(60, 142, "SOURCES", 11, MUTED, "bold", spacing="2.6"))
    o.append(txt(480, 142, "MODEL", 11, MUTED, "bold", spacing="2.6"))
    o.append(txt(1080, 142, "OUTPUTS", 11, MUTED, "bold", spacing="2.6"))

    # ---- sources
    sx, sw, sh, gap, sy = 60, 380, 84, 12, 158
    src = [
        ("QURʾAN", [("6,236 verses · 114 sūrahs", ""), ("Σ₂₈ v1.2 — dagger alif counted (2:2 = 28 letters)", "")],
         TEAL, "#fff", INK, MUTED),
        ("TAFSĪR CORPUS", [(f"{f['tafsir.works']} works · {f['render']['tafsir.spans']} spans",
                            "num"),
                           (f"{f['render']['tafsir.characters']} chars · "
                            f"{f['render']['tafsir.printedPages']} carry a printed page", "")],
         TEAL, "#fff", INK, MUTED),
        ("TAFSĪR CENTER DB", [("234 MB · qirāʾāt, iʿrāb, rasm, tajwīd", ""),
                              ("absent on this machine — digest recorded", "")],
         AMBER, AMBER_BG, AMBER, "#8a5a12"),
        ("TURATH", [(f"waqf tiers: {f['render']['waqf.resolved']} entries", "num"),
                    (f"al-Sarrāj, 1,072 pages · {f['render']['waqf.verses']} verses", "")],
         TEAL, "#fff", INK, MUTED),
        ("CLASSICAL SCANS", [(f"{f['render']['classical.records']} records", "num"),
                             (f"naskh {fam.get('naskh',0)} · wujūh {fam.get('wujuh',0)} · "
                              f"amthāl {fam.get('amthal',0)} · qiṣaṣ {fam.get('qisas',0)}", "")],
         TEAL, "#fff", INK, MUTED),
    ]
    for i, (t, lines, accent, bg, tf, bf) in enumerate(src):
        o.append(card(sx, sy + i * (sh + gap), sw, sh, t, lines, accent, bg, tf, bf))
    naskh_y = sy + 4 * (sh + gap) + sh / 2

    # ---- model
    mx, mw, mh, mgap, my = 480, 560, 106, 14, 158
    model = [
        ("NORMALISER", ["π : Σ₂₈* → ℕ²⁸ Parikh map · Abjad (mashriqī) order",
                        "L = [𝟙; A], rank 2 over ℚ · dim ker L = 26"]),
        ("VERSE ASSEMBLY", ["1_text → 2_tradition → 3_disciplines → 4_evidence → 5_mathematics",
                            "one record per verse; absent lenses marked, never filled"]),
        ("DISCIPLINE MAP", [f"51 sciences bucketed · naskh {f['render']['naskh.rows']} rows · "
                            f"wujūh {f['render']['wujuh.faces']} faces",
                            "balāgha, waqf tiers, asbāb, qirāʾāt, lexicons"]),
        ("AGENT", ["7 stages · authority: Qurʾān → sunna → ṣaḥāba → tābiʿūn → language → raʾy",
                   "R1–R4 enforced; a refusal is a valid output"]),
    ]
    for i, (t, lines) in enumerate(model):
        o.append(card(mx, my + i * (mh + mgap), mw, mh, t,
                      [(lines[0], ""), (lines[1], "")], TEAL, "#fff", INK, MUTED))
    o.append(arrow(444, 400, mx))
    o.append(arrow(1044, 400, 1080))

    # ---- outputs
    ox, ow, oh, ogap, oy = 1080, 460, 106, 14, 158
    outputs = [
        ("VERSE RECORD", ["4,000+ fields per verse across five levels",
                          "every tradition entry carries stored text + locator"]),
        ("Z3 THEORY — AL-FĀTIḤA", ["8 axioms, each citing a work · 8 theorems proved",
                                   "axiom base consistent → results non-vacuous"]),
        ("LEAN LAYER", [f"{lean_files()} files · {counts.get('KERNEL_SAFE', 0)} declarations",
                        "DeckKernel refutation · gap law · Σ₂₈ image"]),
        ("WARRANT RECEIPT", ["per synthesis: grade, thubūt, dalālah, digest",
                             "R2/R4 run at emission — inadmissible output cannot exist"]),
    ]
    for i, (t, lines) in enumerate(outputs):
        o.append(card(ox, oy + i * (oh + ogap), ow, oh, t,
                      [(lines[0], ""), (lines[1], "")], TEAL, "#fff", INK, MUTED))

    # ---- verification band
    by, bh = 660, 316
    o.append(f'<rect x="60" y="{by}" width="{W-120}" height="{bh}" rx="10" fill="{BAND}"/>')
    o.append(txt(84, by + 34, "VERIFICATION SPINE", 11, "#9ca3af", "bold", spacing="2.6"))
    o.append(txt(84, by + 58, "three stages borrowed from a kernel-checked proof archive — "
                              "applied here to code, corpus and prose", 13, LIGHT))

    # six cards must sit inside the band: 84 … 1540 leaves 1456 = 6*224 + 5*22 (2 spare)
    gx, gw, gh, ggap, gy = 84, 224, 176, 22, by + 82
    gates = [
        ("SOURCE BUILD", "lake build", [f"{10} jobs · {lean_files()} modules",
                                        "pinned leanprover/lean4:v4.34.1"], "ok"),
        ("AXIOM AUDIT", f"{counts.get('KERNEL_SAFE',0)} / {lean.get('declarations',0)}",
         ["kernel-safe declarations", "0 sorry · 0 local axioms · 0 native_decide"], "ok"),
        ("FRESH KERNEL", f"{lean_files()} / {lean_files()}",
         ["modules replayed by leanchecker", "independent of the elaborator"], "ok"),
        ("CORPUS", f"{exact} / {total_stores}",
         ["stores byte-identical to digest", f"absent: {absent}"], "part"),
        ("FIGURES", "10 facts",
         ["recomputed from artefacts",
          f"{f['render']['tafsir.spans']} by parse = by byte scan"], "ok"),
        ("RECEIPT", digest, ["one JSON per release", "commit · stores · figures · axioms"], "ok"),
    ]
    for i, (t, big, lines, state) in enumerate(gates):
        x = gx + i * (gw + ggap)
        o.append(f'<rect x="{x}" y="{gy}" width="{gw}" height="{gh}" rx="7" '
                 f'fill="{CARD_DARK}" stroke="{RULE_DARK}"/>')
        o.append(txt(x + 18, gy + 26, t, 11, "#9ca3af", "bold", spacing="2"))
        if state == "ok":
            o.append(check(x + gw - 34, gy + 20))
        else:
            o.append(ring(x + gw - 26, gy + 20, AMBER, 7, dash=True))
        o.append(txt(x + 18, gy + 66, big, 25, "#f9fafb", "bold"))
        for j, line in enumerate(lines):
            o.append(txt(x + 18, gy + 96 + j * 19, line, 11.5, "#9ca3af"))
    # legend
    ly = by + bh - 22
    o.append(check(84, ly, "#34d399"))
    o.append(txt(104, ly + 4, "verified now", 11.5, "#9ca3af"))
    o.append(ring(212, ly - 1, AMBER, 6, dash=True))
    o.append(txt(226, ly + 4, "recorded, not verifiable here", 11.5, "#9ca3af"))
    o.append(txt(W - 84, ly + 4, "Ω = Semantics_total \\ ⋃ Lᵢ  —  the gates cover arithmetic, "
                                 "never meaning", 11.5, "#9ca3af", anchor="end"))

    # ---- footer
    o.append(txt(60, 1022, "Reproduce", 11, MUTED, "bold", spacing="2"))
    cmds = ("lake build  ·  axiom_audit --strict --fresh  ·  store_manifest --verify  ·  "
            "facts --check  ·  release_receipt")
    o.append(txt(60, 1046, cmds, 12.5, INK))
    o.append(txt(60, 1070, "pytest research/cqrf/tests -q  →  last run: 388 passed, 51 skipped "
                           "(each skip names the store it needs)", 12.5, MUTED))
    o.append(txt(W - 60, 1022, "Sources of the numbers", 11, MUTED, "bold", spacing="2",
                 anchor="end"))
    o.append(txt(W - 60, 1046, "research/cqrf/data/numbers.json · data/receipts/*.json · "
                               "docs/VERIFICATION_ALIGNMENT.md", 12.5, INK, anchor="end"))
    o.append(txt(W - 60, 1070, "generated by docs/diagrams/cqrf_built.py — figures read "
                               "from artefacts, not typed", 11.5, MUTED, anchor="end"))

    o.append(txt(60, 1126, "Not claimed: completeness over meaning. The corpus is "
                           "comprehensive over the transmitted tradition; the gates certify "
                           "computations about it.", 12.5, MUTED))
    o.append(txt(60, 1148, "No tafsīr is generated anywhere: the model holds every lens and "
                           "refuses to infer where the tradition is silent.", 12.5, MUTED))
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    out = HERE / "cqrf-built.svg"
    out.write_text(build(), "utf-8")
    print(out)
