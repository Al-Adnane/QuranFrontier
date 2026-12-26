"""Render all 286 verses of Sūrat al-Baqarah as one structured mathematical record.

Per verse: the Parikh vector and S = (ell, alpha), the staircase data, the word-fiber
extreme, the attested sciences, the cited tafsir spans (work, locator, hash -- never the
third-party text), the transmitted determinations (naskh, qira'at, waqf, classical
records, qisas provenance) and an explicit formal-content status.

Usage: python3 -m research.scripts.baqarah_full_record [--out PATH]
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path
from typing import Dict, List

from research.cqrf.core import naskh_audit, waqf_marks
from research.cqrf.core.abjad import ABJAD_MASHRIQI
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28, tokenize
from research.math.suites.frontier.fibercount import fiber_counts_exact

ROOT = Path(__file__).resolve().parents[2]
DATASET = ROOT / "research" / "cqrf" / "data" / "surah_002_1_286_cqrf.json"
QIRAAT = ROOT / "data" / "corpus" / "qiraat_variants_selected.json"
CORPUS = ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data" / "classical_corpus.json"

A = sorted(ABJAD_MASHRIQI[c] for c in S28)
E = sorted({a - 1 for a in A})

#: Verses whose text states an explicit mathematical relation. The value is what the
#: verse itself states -- no ruling is read into it.
FORMAL_CONTENT: Dict[str, str] = {
    "2:180": "E = D + B + Σ Sᵢ (bequest before shares); the verse sets no cap on B",
    "2:184": "a number of days; per unable day, the feeding of a poor person (one per day)",
    "2:185": "Ramadān is the month of revelation; whoever is present fasts it",
    "2:187": "the fast runs from the first visible thread of dawn to the thread of night",
    "2:189": "crescent phases mark appointed times",
    "2:196": "3 days in ḥajj + 7 on return = 10 complete",
    "2:219": "|harm(khamr)| > |benefit(khamr)| -- a strict comparison, no number",
    "2:226": "waiting period for the oath of abstinence: 4 months",
    "2:228": "waiting period: 3 qurūʾ; rights and duties of the spouses stated in parallel",
    "2:229": "two revocable divorces, then retention with honour or release",
    "2:230": "a third divorce is irrevocable until she marries another husband",
    "2:233": "nursing: two complete years; the father's obligation of provision",
    "2:234": "widow's waiting period: 4 months and 10 days",
    "2:236": "no mahr specified → a farewell gift (mutʿa)",
    "2:237": "mahr specified → half before consummation, full after",
    "2:240": "provision for the widow: up to one year without expulsion",
    "2:261": "7 ears × 100 grains each = 700",
    "2:282": "witness substitution: 2 men ≡ 1 man + 2 women ⟹ w(f) = ½ w(m)",
}


def coin_minima(d_max: int) -> List[int]:
    inf = 10 ** 9
    c = [inf] * (d_max + 1)
    c[0] = 0
    for e in E:
        for x in range(e, d_max + 1):
            if c[x - e] + 1 < c[x]:
                c[x] = c[x - e] + 1
    return c


def _citations(d: Dict) -> List[str]:
    out, seen = [], set()
    for lvl in ("level2_classicalScholarship", "level3_methodology"):
        for key, val in (d.get(lvl) or {}).items():
            if not isinstance(val, list):
                continue
            for cit in val:
                if not isinstance(cit, dict) or not cit.get("scholarName"):
                    continue
                line = (
                    f"{cit['scholarName']}, *{cit.get('workTitle','?')}* "
                    f"({cit.get('discipline','?')}) @ {cit.get('locator','?')} · "
                    f"sha256 {(cit.get('contentSha256') or '')[:8]}…")
                if line not in seen:
                    seen.add(line)
                    out.append(line)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "docs" / "BAQARAH_FULL_RECORD.md"))
    args = ap.parse_args(argv)

    doc = json.loads(DATASET.read_text("utf-8"))
    recs = doc["records"]
    sha = doc["manifest"]["datasetSha256"]
    c = coin_minima(max(r["level4_auxiliaryMetrics"]["letterFunctionals"]["alpha"] for r in recs))

    words = []
    for r in recs:
        for w in tokenize(r["level1_textualFoundation"]["textUthmani"]):
            letters = [ch for ch in w if ch in ABJAD_MASHRIQI]
            if letters:
                words.append((r["verseKey"], w, len(letters),
                              sum(ABJAD_MASHRIQI[ch] for ch in letters)))
    frows = fiber_counts_exact(max(w[2] for w in words))
    best_word: Dict[str, tuple] = {}
    for vk, w, l, a in words:
        f = frows[l].get(a, 0)
        if vk not in best_word or f > best_word[vk][1]:
            best_word[vk] = (w, f)

    qir = (json.loads(QIRAAT.read_text("utf-8")).get("variants") or {}) if QIRAAT.is_file() else {}
    fam: Dict[str, List[str]] = collections.defaultdict(list)
    if CORPUS.is_file():
        for r in json.loads(CORPUS.read_text("utf-8"))["records"]:
            if r["family"] in ("wujuh", "amthal", "qisas") and (r.get("verseKey") or "").startswith("2:"):
                fam[r["verseKey"]].append(r["family"])
                if r["family"] == "qisas":
                    prov = (r.get("payload") or {}).get("provenance") or "unassessed"
                    fam[r["verseKey"]].append(f"qisas:{prov}")
    grades = collections.defaultdict(list)
    for g in naskh_audit.audit()["graded"]:
        if g["mansukh"].startswith("2:"):
            grades[g["mansukh"]].append((g["grade"], g["school"]))

    order = {ch: i for i, ch in enumerate(S28)}
    L = []
    L.append("# Sūrat al-Baqarah: the complete mathematical record\n")
    L.append(f"Dataset `{DATASET.name}` · `datasetSha256 = {sha}` · 2026-12-12.\n")
    L.append("**What this is.** All 286 verses as one structured record: the mathematical")
    L.append("object $v(w)\\in\\mathbb{N}^{28}$ and $S(w)=(\\ell,\\alpha)$, the staircase data,")
    L.append("the attested sciences, every cited tafsīr span (work, locator, hash), the")
    L.append("transmitted determinations, and a formal-content status.")
    L.append("**What this is not.** The Qur'anic text is public; the English translation and")
    L.append("the tafsīr spans are third-party works carried by the dataset and are *cited,")
    L.append("never reproduced* here. No meaning is derived from any number; where a verse")
    L.append("states no mathematical relation, the record says so.\n")
    L.append("The generating function of the fibers is")
    L.append("$\\sum f(\\ell,\\alpha)x^{\\ell}y^{\\alpha}=\\prod_{a\\in A}(1-xy^{a})^{-1}$,")
    L.append("and $\\sum_\\alpha f(\\ell,\\alpha)=\\binom{\\ell+27}{27}$ (machine-checked in Lean).\n")

    for r in recs:
        vk = r["verseKey"]
        m = r["level4_auxiliaryMetrics"]
        lf = m["letterFunctionals"]
        ell, alpha = lf["ell"], lf["alpha"]
        d = alpha - ell
        nz = m["parikh"].get("nonzero") or {}
        parts = " ".join(f"{ch}·{n}" for ch, n in
                         sorted(nz.items(), key=lambda kv: order.get(kv[0], 99)))
        rc = (r.get("level2_classicalScholarship") or {}).get("reception") or {}
        attested = sorted(k for k, v in (rc.get("perDiscipline") or {}).items()
                          if v == "covered" and k in ("asbab", "nasikh", "amthal"))
        s, a = map(int, vk.split(":"))
        marks = waqf_marks.marks(s, a)
        cits = _citations(r)
        wf = best_word.get(vk)

        L.append(f"## {vk}\n")
        L.append(f"**Text.** {r['level1_textualFoundation']['textUthmani']}\n")
        L.append(f"**Math.** $v = $ {parts} &nbsp;($\\sum_i v_i = {sum(nz.values())}$)")
        L.append(f"&nbsp;·&nbsp; $\\ell={ell}$, $\\alpha={alpha:,}$, $d={d:,}$, "
                 f"$c(d)={c[d]}$, slack $={ell - c[d]}$")
        L.append(f"&nbsp;·&nbsp; words $={m['wordCount']}$"
                 + (f" · max word fiber $={wf[1]:,}$ ({wf[0]})" if wf else "") + "\n")
        L.append(f"**Attested sciences.** {', '.join(attested) if attested else 'none beyond the constant covered set'}\n")
        if cits:
            L.append("**Tafsīr spans cited.** " + "; ".join(cits) + "\n")
        trans = []
        if grades.get(vk):
            trans.append("naskh: " + "; ".join(f"{g} · {s_}" for g, s_ in grades[vk]))
        if vk in qir:
            trans.append(f"qirāʾāt: {len(qir[vk].get('variants') or {})} variants")
        if marks:
            trans.append("waqf: " + ", ".join(mk["id"] for mk in marks))
        if fam.get(vk):
            trans.append("classical: " + ", ".join(fam[vk]))
        L.append("**Transmitted.** " + (" · ".join(trans) if trans else "nothing recorded in the layers held") + "\n")
        L.append("**Formal content.** " + FORMAL_CONTENT.get(vk, "none stated in the verse text") + "\n")

    Path(args.out).write_text("\n".join(L), "utf-8")
    print(f"written: {args.out}  ({len(L)} lines, {len(recs)} verses)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
