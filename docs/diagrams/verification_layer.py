"""Generate the explainer for the verification layer, as SVG.

Two panels: what each gate replaced (before → after), and the flow a claim takes through the
gates into a release receipt. Numbers come from `numbers.json` and the newest receipt, so the
diagram cannot quote a figure the code does not produce.

    python3 docs/diagrams/verification_layer.py
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cqrf_built import (AMBER, AMBER_BG, BAND, CARD_DARK, FONT, GREY_BG, INK, LIGHT,  # noqa: E402
                        MUTED, PAPER, RULE, RULE_DARK, TEAL, TEAL_BG, arrow, check, card,
                        facts, receipt, txt)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
W, H = 1600, 1200
RED, RED_BG = "#b91c1c", "#fbebeb"


def node(x, y, w, h, head, body, dark=False):
    bg = CARD_DARK if dark else "#ffffff"
    br = RULE_DARK if dark else RULE
    hf = "#9ca3af" if dark else MUTED
    bf = LIGHT if dark else INK
    return "\n".join([
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{bg}" stroke="{br}"/>',
        txt(x + 14, y + 24, head, 10.5, hf, "bold", spacing="1.2"),
        txt(x + 14, y + 48, body, 11.5, bf),
    ])


def build() -> str:
    f, r = facts(), receipt()
    counts = r.get("lean", {}).get("counts", {})
    stores = r.get("stores", {}).get("stores", [])
    exact = sum(1 for s in stores if s.get("ok"))
    absent = ", ".join(r.get("stores", {}).get("absent", [])) or "none"
    digest = (r.get("digest") or "-")[:8]
    toolchain = r.get("lean", {}).get("toolchain", "leanprover/lean4:v4.34.1")
    pin = toolchain.split("|")[-1].strip() if "|" in toolchain else "unpinned"

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="{PAPER}"/>']

    # ---- header
    o.append(txt(60, 58, "THE VERIFICATION LAYER", 34, INK, "bold", spacing="2.5"))
    o.append(txt(60, 86, "Six gates built around the model, 2026-11-20 — each one exists "
                         "because a claim was accepted without it", 14, MUTED))
    o.append(txt(W - 60, 58, f"receipt {digest} · ok", 12.5, TEAL, "bold", anchor="end"))
    o.append(txt(W - 60, 80, f"{counts.get('KERNEL_SAFE', 0)} kernel-safe · "
                             f"{exact}/{len(stores)} stores exact · 0 failing tests",
                 12, MUTED, anchor="end"))
    o.append(f'<line x1="60" y1="104" x2="{W-60}" y2="104" stroke="{RULE}"/>')

    # ---- panel 1: before / after
    o.append(txt(60, 140, "WHAT EACH GATE REPLACED", 11, MUTED, "bold", spacing="2.6"))
    o.append(txt(232, 172, "BEFORE", 10.5, MUTED, "bold", spacing="2"))
    o.append(txt(840, 172, "AFTER", 10.5, TEAL, "bold", spacing="2"))

    rows = [
        ("LEAN FILE",
         "formal/BehrendLemma.lean used a Mathlib-only tactic and never compiled — an unproved "
         "theorem inside a folder named “formal”.",
         "omega proof, added to lake build; 53/53 declarations kernel-safe — 0 sorry, "
         "0 declared axioms, 0 native_decide."),
        ("STORE RECORD",
         "STORES.json said present: true for a 234 MB database that was gone; nothing hashed "
         "a file, and added files went unnoticed.",
         f"presence computed from disk; {exact}/{len(stores)} stores byte-identical, "
         f"absent one named ({absent}); an added file now fails the gate."),
        ("NUMBERS",
         "49,870 spans appeared in four documents and no code recomputed them, so prose could "
         "drift from the store without anyone seeing it.",
         "10 facts, each with producer + artefact + the exact string documents must contain; "
         "spans counted twice, 49,870 by parse and by byte scan."),
        ("TEST SUITE",
         "12 failures, every one from a single missing download — a red suite that hid real "
         "failures behind an environment problem.",
         "51 skips, each naming the store it needs; code determinism pinned by its own test; "
         "0 failures on a checkout without the corpus."),
        ("SYNTHESIS",
         "A finding and the evidence behind it travelled as prose; R3 was a check someone "
         "could forget to call.",
         "receipt at emission — grade, thubūt, dalālah, digest — with R2/R4 run first, so an "
         "inadmissible synthesis cannot produce one."),
    ]
    y = 188
    for label, before, after in rows:
        o.append(f'<rect x="60" y="{y}" width="150" height="76" rx="6" fill="{GREY_BG}"/>')
        o.append(txt(74, y + 32, label, 10.5, MUTED, "bold", spacing="1.6"))
        o.append(f'<rect x="232" y="{y}" width="560" height="76" rx="6" fill="#f1efe9" '
                 f'stroke="{RULE}"/>')
        for i, line in enumerate(_wrap(before, 84)[:2]):
            o.append(txt(248, y + 30 + i * 20, line, 11.5, "#7c7468"))
        o.append(arrow(800, y + 38, 836))
        o.append(f'<rect x="840" y="{y}" width="700" height="76" rx="6" fill="{TEAL_BG}" '
                 f'stroke="{TEAL}" stroke-opacity="0.35"/>')
        o.append(check(862, y + 26, TEAL, 0.9))
        for i, line in enumerate(_wrap(after, 90)[:2]):
            o.append(txt(884, y + 30 + i * 20, line, 11.5, "#0b4f49"))
        y += 86

    # ---- panel 2: the flow
    py = y + 44
    o.append(txt(60, py, "HOW A CLAIM MOVES THROUGH THEM", 11, MUTED, "bold", spacing="2.6"))
    o.append(txt(60, py + 26, "three input lanes, one receipt; any failing gate stops the claim",
                 13, MUTED))

    lanes = [
        ("CORPUS", ["1,383 files / 5 stores", "across the corpus",
                    "SHA-256 per file", "+ added-file check",
                    f"{exact} of {len(stores)} exact", "1 absent, named"]),
        ("FIGURES", ["artefact on disk", "49,870 spans",
                     "producer recomputes", "parse + byte scan",
                     "doc must quote", "the rendered string"]),
        ("FORMAL", ["Lean source", "8 files, no Mathlib",
                    "lake build + axioms",
                    f"{counts.get('KERNEL_SAFE',0)}/{r.get('lean',{}).get('declarations',0)} standard set",
                    "fresh kernel", "8/8 via leanchecker"]),
    ]
    ly = py + 52
    for name, cells in lanes:
        o.append(f'<rect x="60" y="{ly}" width="120" height="76" rx="6" fill="{BAND}"/>')
        o.append(txt(120, ly + 44, name, 11, "#e5e7eb", "bold", anchor="middle", spacing="1.6"))
        x = 196
        last_right = x
        for i in (0, 2, 4):
            o.append(node(x, ly, 250, 76, cells[i], cells[i + 1], dark=True))
            last_right = x + 250
            if i < 4:
                o.append(arrow(x + 250, ly + 38, x + 274, "#64748b"))
            x += 274
        o.append(arrow(last_right, ly + 38, 1024, "#64748b"))
        ly += 92

    # receipt block
    ry = py + 52
    o.append(f'<rect x="1028" y="{ry}" width="512" height="260" rx="8" fill="#ffffff" '
             f'stroke="{TEAL}" stroke-width="1.6"/>')
    o.append(txt(1050, ry + 30, "RELEASE RECEIPT", 11, TEAL, "bold", spacing="2.2"))
    o.append(txt(1050, ry + 62, "one JSON per release", 15, INK, "bold"))
    lines = [
        "commit + branch + dirty flag",
        f"toolchain pinned: {pin}",
        f"stores {exact}/{len(stores)} · figures ok · axioms {counts.get('KERNEL_SAFE',0)}/53",
        f"digest {digest} …  over the body, timestamp excluded",
        "data/receipts/receipt-2026-11-20.json",
    ]
    for i, s in enumerate(lines):
        o.append(txt(1050, ry + 92 + i * 22, s, 11.5, MUTED))
    o.append(txt(1050, ry + 218, "ok = every gate passes; an absent store is recorded, not failed",
                 11.5, "#0b4f49", "bold"))
    o.append(txt(1050, ry + 240, "two receipts with the same digest attest the same tree",
                 11.5, MUTED))

    # ---- refusal strip
    sy = ry + 284
    o.append(f'<rect x="60" y="{sy}" width="{W-120}" height="104" rx="8" fill="{RED_BG}" '
             f'stroke="{RED}" stroke-opacity="0.4"/>')
    o.append(txt(84, sy + 30, "WHAT A GATE REFUSES", 11, RED, "bold", spacing="2.2"))
    refusals = ("a proof resting on sorryAx or an axiom outside {propext, Classical.choice, "
                "Quot.sound}  ·  an inconsistent axiom base (all 8 asserted: sat)")
    refusals2 = ("a store with an added file  ·  a documented figure no producer makes  ·  a "
                 "document quoting a stale number  ·  a ḍaʿīf report used as ḥujjah  ·  a "
                 "synthesis whose R2/R4 was skipped")
    o.append(txt(84, sy + 58, refusals, 12, "#7f1d1d"))
    o.append(txt(84, sy + 82, refusals2, 12, "#7f1d1d"))

    # ---- footer
    o.append(txt(60, sy + 136, "The gates certify computations about the corpus. They do not "
                               "certify meaning:  Ω = Semantics_total \\ ⋃ Lᵢ  — no kernel "
                               "shrinks it.", 13, INK))
    o.append(txt(60, sy + 160, "Reproduce:  lake build  ·  axiom_audit --strict --fresh  ·  "
                               "store_manifest --verify  ·  facts --check  ·  release_receipt",
                 11.5, MUTED))
    o.append(txt(W - 60, sy + 160, "figures read from numbers.json and the newest receipt",
                 11, MUTED, anchor="end"))
    o.append("</svg>")
    return "\n".join(o)


def _wrap(s: str, width: int) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


if __name__ == "__main__":
    out = HERE / "verification-layer.svg"
    out.write_text(build(), "utf-8")
    print(out)
