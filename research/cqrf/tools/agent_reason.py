"""Run the seven-stage epistemic pipeline for one verse.

    python3 -m research.cqrf.tools.agent_reason 2 60
    python3 -m research.cqrf.tools.agent_reason 2 187 --hadith "white thread dawn fasting"
    python3 -m research.cqrf.tools.agent_reason 2 255 --json --out out/2_255.json

What the output is: retrieved evidence per stage with locators, and an explicit list of what
the evidence does NOT support. What it is not: a tafsīr, a ruling, or a summary. The refusals
are the load-bearing part — an agent that answers everything is an agent you cannot trust.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_ROOT.parent))

from research.cqrf.agent.pipeline import reason  # noqa: E402

TITLES = {
    "1_linguistic": "Linguistic and morphological",
    "2_balagha": "Rhetoric (balāgha) — before the maʾthūr",
    "3_quran_by_quran": "Qur'an by Qur'an (munāsabāt)",
    "4_mathur": "Transmitted (maʾthūr)",
    "5_asbab": "Occasion of revelation",
    "6_juridical": "Juridical and uṣūlī",
    "7_tarjih": "Synthesis and tarjīḥ",
}


def render(doc: dict) -> str:
    L = [f"# {doc['verse']}", "", f"_{doc['question']}_", ""]
    t = doc["stages"]["1_linguistic"].get("text") or {}
    if t.get("textUthmani"):
        L += [t["textUthmani"], ""]
    for stage in doc["order"]:
        st = doc["stages"][stage]
        L.append(f"## {stage} — {TITLES.get(stage, '')}")
        if stage == "1_linguistic":
            f = st.get("findings") or {}
            L.append(f"- iʿrāb: {'present' if f.get('irab') else 'ABSENT'}")
            L.append(f"- words with lexemes: {f.get('wordCount', 0)}")
            qd = f.get("qiraatDivergingWords") or []
            L.append(f"- qirāʾāt divergence at words: {qd or 'none recorded'}")
        elif stage == "2_balagha":
            f = st.get("findings") or {}
            for k in ("kashshaf", "razi", "baydawi"):
                v = f.get(k) or {}
                L.append(f"- {k}: {v.get('status') or str(v.get('chars')) + ' chars'}")
        elif stage == "3_quran_by_quran":
            for m in st.get("munasabat") or []:
                L.append(f"- {m['source']} ({len(m['text'])} chars)")
            L.append(f"- _{st['note']}_")
        elif stage == "4_mathur":
            L.append(f"- works with text: {st['count']}")
            for w in st["works"]:
                L.append(f"  - {w['source']} ({w['chars']:,} chars)")
            h = st.get("hadith") or {}
            hf = h.get("findings") or {}
            if "skipped" in hf:
                L.append(f"- ḥadīth: {hf['skipped']}")
            else:
                L.append(f"- ḥadīth as proof: {len(hf.get('verified') or [])}; "
                         f"faḍāʾil only: {len(hf.get('fadailOnly') or [])}")
        elif stage == "5_asbab":
            L.append(f"- status: {st.get('status')}")
            for e in st.get("entries") or []:
                if "text" in e:
                    L.append(f"  - {e['source']}: {e['text'][:160]}…")
        elif stage == "6_juridical":
            f = st.get("findings") or {}
            L.append(f"- scope passages found in the works: {f.get('scopePassageCount', 0)}")
            for p in (f.get("scopePassages") or [])[:4]:
                L.append(f"  - {p['source']}: {p['text'][:150]}…")
            L.append(f"- naskh passages: {len(f.get('naskhPassages') or [])}")
            L.append(f"- not derived by this tool: {', '.join(f.get('notDerivedByTool') or [])}")
            L.append(f"- _{st.get('refusal')}_")
        elif stage == "7_tarjih":
            f = st.get("findings") or {}
            L.append(f"- positions: {len(f.get('positions') or [])}")
            for p in (f.get("positions") or [])[:6]:
                L.append(f"  - {p['holder']}")
            L.append(f"- _{st.get('refusal')}_")
        L.append("")
    if doc.get("refusals"):
        L.append("## What the evidence does not support")
        for r in doc["refusals"]:
            L.append(f"- **{r['stage']}**: {r['reason']}")
        L.append("")
    w = doc.get("weighing") or {}
    L.append(f"## Weighting\n\n- qatʿī: {w.get('qatiCount')} | ẓannī: {w.get('dhanniCount')}")
    if w.get("refusedOverrides"):
        for c in w["refusedOverrides"]:
            L.append(f"- REFUSED: {c}")
    L.append(f"\n_{doc['note']}_")
    return "\n".join(L)


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("surah", type=int)
    ap.add_argument("ayah", type=int)
    ap.add_argument("--question")
    ap.add_argument("--hadith", help="hadith query string; omit to assert nothing about sunna")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)

    doc = reason(a.surah, a.ayah, question=a.question, hadith_query=a.hadith)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {a.out}", file=sys.stderr)
    print(json.dumps(doc, ensure_ascii=False, indent=1) if a.json else render(doc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
