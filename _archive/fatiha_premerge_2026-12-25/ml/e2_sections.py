"""E(2) v2 sections: L (layers), G (groups), R (riwāyāt), Q (quantum), D (deck),
F (framework lists), T (theorems), A (agentic rules), CONF (conflicts), Π (inputs).

Every function is pure and independently importable (the spec's §6.2). Rules:

- a layer cell is present / absent / ABSTAIN(reason); no cell is missing;
- a conflict is carried with both sides, never resolved;
- no averaging of parallel records;
- the canaries are about OUR OWN code (they construct deliberately invalid Evidence /
  Position objects and catch our own Violation), never about the Qur'an.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[3]

LAYER_NAMES = (
    "tafsir", "asbab", "naskh", "wujuh", "amthal", "qisas", "fawasil", "irab",
    "gharib_lexemes", "qiraat", "tawjih", "tajwid", "munasabat", "ahkam",
    "mutashabih", "usuli", "waqf_pauses", "waqf_marks", "balagha",
    "lexicon_roots",
)


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _canon(o: Any) -> str:
    return json.dumps(o, ensure_ascii=False, sort_keys=True)


def _cell(layer: int, name: str, status: str, predicate: str, source: str,
          *, count: Optional[int] = None, reason: Optional[str] = None) -> Dict[str, Any]:
    c: Dict[str, Any] = {"layer": layer, "name": name, "status": status,
                         "predicate": predicate, "source": source}
    if count is not None:
        c["count"] = count
    if reason:
        c["reason"] = reason
    return c


# ---------------------------------------------------------------------------
# L — 20 per-verse knowledge layers
# ---------------------------------------------------------------------------
def _tajwid_count(con: Optional[sqlite3.Connection], ayah: int) -> int:
    if con is None:
        return 0
    return con.execute(
        "SELECT count(*) FROM ayah_content_tajweed WHERE surahNo=2 AND ayahNo=? "
        "AND length(trim(coalesce(tajweed,'')))>0", (ayah,)).fetchone()[0]


def build_layers(record: Dict[str, Any], con: Optional[sqlite3.Connection],
                 balagha_tag: Optional[Callable[[int, int], Dict[str, Any]]] = None
                 ) -> Dict[str, List[Dict[str, Any]]]:
    """20 layer cells per verse, ordered, each present/absent/ABSTAIN."""
    out: Dict[str, List[Dict[str, Any]]] = {}
    for r in record["records"]:
        vk = r["verseKey"]
        _, ayah = (int(x) for x in vk.split(":"))
        L = r.get("layers") or {}
        ws = r.get("wordSciences") or {}
        l1 = r["level1_textualFoundation"]
        l4 = r["level4_auxiliaryMetrics"]
        cells: List[Dict[str, Any]] = []

        cells.append(_cell(1, "tafsir", "present" if len(r["level2_classicalScholarship"].get("classicalTafsir") or []) > 0 else "absent",
                           "len(level2.classicalTafsir) > 0", "level2.classicalTafsir"))
        cells.append(_cell(2, "asbab", "present" if len(r["level2_classicalScholarship"].get("asbabCitations") or []) > 0 else "absent",
                           "len(level2.asbabCitations) > 0", "level2.asbabCitations"))
        naskh_status = (L.get("naskhLiterature") or {}).get("status")
        cells.append(_cell(3, "naskh", "present" if naskh_status == "discussed_in_naskh_literature" else "absent",
                           "layers.naskhLiterature.status == 'discussed_in_naskh_literature'",
                           "layers.naskhLiterature"))
        cells.append(_cell(4, "wujuh", "ABSTAIN", "no per-verse index held", "core/classical_corpus (475 records)",
                           reason="no per-verse index held"))
        cells.append(_cell(5, "amthal", "ABSTAIN", "no per-verse index held", "core/classical_corpus (16 records)",
                           reason="no per-verse index held"))
        cells.append(_cell(6, "qisas", "ABSTAIN", "no per-verse index held", "core/classical_corpus (490 records)",
                           reason="no per-verse index held"))
        fw = L.get("fawasil") or {}
        cells.append(_cell(7, "fawasil", "present" if (fw.get("word") and fw.get("letter")) else "absent",
                           "layers.fawasil word+letter present", "layers.fawasil"))
        cells.append(_cell(8, "irab", "present" if len(ws.get("irab") or {}) > 0 else "absent",
                           "len(wordSciences.irab) > 0", "wordSciences.irab"))
        lh = L.get("lexiconHeadwords") or {}
        has_lex = any(v is not None for work in lh.values() if isinstance(work, dict) for v in work.values())
        cells.append(_cell(9, "gharib_lexemes", "present" if has_lex else "absent",
                           "any non-null in layers.lexiconHeadwords (4 works)",
                           "layers.lexiconHeadwords"))
        cells.append(_cell(10, "qiraat", "present" if len(l1.get("canonicalReadings") or []) == 20 else "absent",
                           "len(level1.canonicalReadings) == 20", "level1.canonicalReadings"))
        tw = L.get("tawjih") or {}
        cells.append(_cell(11, "tawjih", "present" if tw.get("status") == "tawjih_present" else "absent",
                           "layers.tawjih.status == 'tawjih_present'", "layers.tawjih"))
        cells.append(_cell(12, "tajwid", "present" if _tajwid_count(con, ayah) > 0 else "absent",
                           "row in ayah_content_tajweed for the verse", "ayah_content_tajweed"))
        cells.append(_cell(13, "munasabat", "ABSTAIN", "no per-verse index held", "al-Biqāʿī corpus 6,236",
                           reason="no per-verse index held"))
        aw = L.get("ahkamWorks") or {}
        has_ahkam = any((v is not None) for v in aw.values()) if isinstance(aw, dict) else bool(aw)
        cells.append(_cell(14, "ahkam", "present" if has_ahkam else "absent",
                           "any non-null value in layers.ahkamWorks", "layers.ahkamWorks"))
        mu = L.get("mutashabihLafzi") or {}
        has_mut = bool(mu.get("pairs")) or bool(mu.get("repeatedIn"))
        cells.append(_cell(15, "mutashabih", "present" if has_mut else "absent",
                           "non-empty pairs or repeatedIn in layers.mutashabihLafzi",
                           "layers.mutashabihLafzi"))
        cells.append(_cell(16, "usuli", "present" if len(L.get("usulFormSignals") or []) > 0 else "absent",
                           "len(layers.usulFormSignals) > 0", "layers.usulFormSignals"))
        cells.append(_cell(17, "waqf_pauses", "present" if len(L.get("waqfPositions") or []) > 0 else "absent",
                           "len(layers.waqfPositions) > 0", "layers.waqfPositions"))
        cells.append(_cell(18, "waqf_marks", "present" if len(L.get("waqfMarks") or []) > 0 else "absent",
                           "len(layers.waqfMarks) > 0", "layers.waqfMarks"))
        if balagha_tag is not None:
            try:
                bt = balagha_tag(2, ayah)
                bc = int(bt.get("count") or 0)
            except Exception:
                bc = 0
        else:
            bc = 0
        cells.append(_cell(19, "balagha", "present" if bc > 0 else "absent",
                           "balagha.tag(surah, ayah).count > 0", "core/balagha.py:tag", count=bc))
        cells.append(_cell(20, "lexicon_roots",
                           "present" if len(l4.get("morphologicalRoots") or []) > 0 else "absent",
                           "len(level4.morphologicalRoots) > 0", "level4.morphologicalRoots"))
        assert len(cells) == 20
        out[vk] = cells
    return out


# ---------------------------------------------------------------------------
# G — groups
# ---------------------------------------------------------------------------
def build_groups() -> Dict[str, str]:
    from research.cqrf.core.discipline_map import LAYERS, TAXONOMY
    return {row["name"]: LAYERS[row["layer"]] for row in TAXONOMY}


# ---------------------------------------------------------------------------
# R — riwāyāt: 20 per verse, live and record side by side
# ---------------------------------------------------------------------------
def build_riwayat(record: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
    from research.cqrf.core import record_layers as RL
    out: Dict[str, List[Dict[str, Any]]] = {}
    for r in record["records"]:
        vk = r["verseKey"]
        _, ayah = (int(x) for x in vk.split(":"))
        live = RL.riwayat(2, ayah)
        rec = {(x["reader"], x["transmission"]): x.get("status")
               for x in (r["level1_textualFoundation"].get("canonicalReadings") or [])}
        rows = []
        for (reader, transmission) in sorted(live.keys()):
            sl = live[(reader, transmission)].get("status")
            sr = rec.get((reader, transmission))
            rows.append({
                "reader": reader, "transmission": transmission,
                "statusLive": sl, "statusAsRecorded": sr,
                "conflict": (sr is not None and sr != sl),
            })
        out[vk] = rows
    return out


def riwayat_totals(riwayat: Dict[str, List[Dict[str, Any]]]) -> Dict[str, int]:
    totals = {"agrees": 0, "differs": 0, "unverified": 0}
    for rows in riwayat.values():
        for x in rows:
            s = x["statusLive"]
            if s in totals:
                totals[s] += 1
    return totals


# ---------------------------------------------------------------------------
# Q — quantum profile (record == core parity)
# ---------------------------------------------------------------------------
def build_quantum(record: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
    from research.cqrf.core.quantum_info import quantum_profile
    out: Dict[str, Any] = {}
    mismatches = 0
    for r in record["records"]:
        vk = r["verseKey"]
        text = r["level1_textualFoundation"]["textUthmani"]
        live = quantum_profile(text)
        stored = r["level4_auxiliaryMetrics"].get("quantumProfile")
        if json.dumps(live, sort_keys=True) != json.dumps(stored, sort_keys=True):
            mismatches += 1
        out[vk] = live
    return out, mismatches


# ---------------------------------------------------------------------------
# D — deck kernel (words exact, verses bit length only)
# ---------------------------------------------------------------------------
def build_deck(record: Dict[str, Any], con: Optional[sqlite3.Connection] = None
               ) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Dict[str, Any]],
                          Dict[str, int], Dict[str, str]]:
    """Word text comes from `word_content_rasm` (the rasm word), which is the source the
    spec measured: 6,117 words -> kernel=1 5,893, >1 224, max 8. Tokenising the Uthmānic
    string gives different spellings and was wrong."""
    from research.cqrf.core.deck_kernel import deck_kernel_size
    from research.cqrf.core.normalizer import normalize_sigma28
    verse_deck: Dict[str, Dict[str, Any]] = {}
    word_deck: Dict[str, Dict[str, Any]] = {}
    word_text: Dict[str, str] = {}
    wstats = {"kernel1": 0, "gt1": 0, "max": 0}
    for r in record["records"]:
        vk = r["verseKey"]
        text = r["level1_textualFoundation"]["textUthmani"]
        size = deck_kernel_size(normalize_sigma28(text), 2)
        verse_deck[vk] = {"bits": int(size).bit_length()}

    if con is not None:
        rows = con.execute(
            "SELECT ayahNo, wordNo, word FROM word_content_rasm WHERE surahNo=2 "
            "ORDER BY ayahNo, wordNo").fetchall()
        for ayah, wno, w in rows:
            wid = f"word:2:{ayah}:{wno}"
            word_text[wid] = w or ""
            ws = deck_kernel_size(normalize_sigma28(w or ""), 2)
            word_deck[wid] = {"size": int(ws), "bits": int(ws).bit_length()}
            if ws == 1:
                wstats["kernel1"] += 1
            else:
                wstats["gt1"] += 1
            if ws > wstats["max"]:
                wstats["max"] = int(ws)
    else:
        for r in record["records"]:
            surah, ayah = (int(x) for x in r["verseKey"].split(":"))
            s, a = int(surah), int(ayah)
            for i, w in enumerate([x for x in r["level1_textualFoundation"]["textUthmani"].split() if x], 1):
                wid = f"word:{s}:{a}:{i}"
                word_text[wid] = w
                ws = deck_kernel_size(normalize_sigma28(w), 2)
                word_deck[wid] = {"size": int(ws), "bits": int(ws).bit_length()}
                if ws == 1:
                    wstats["kernel1"] += 1
                else:
                    wstats["gt1"] += 1
                if ws > wstats["max"]:
                    wstats["max"] = int(ws)
    return verse_deck, word_deck, wstats, word_text


# ---------------------------------------------------------------------------
# F — classical framework lists
# ---------------------------------------------------------------------------
def build_frameworks() -> Dict[str, Any]:
    from research.cqrf.core import frameworks as FW
    c = FW.catalogue()
    nodes: Dict[str, Any] = {}
    for e in c["itqan"]:
        nid = f"itqan:{e['n']}"
        nodes[nid] = {"id": nid, "type": "framework", "work": "itqan",
                      "n": e["n"], "titleAr": e.get("titleAr"),
                      "heading": e.get("heading"), "volume": e.get("volume"),
                      "page": e.get("page"), "status": e.get("status"),
                      "by": e.get("by")}
    for e in c["burhan"]:
        nid = f"burhan:{e['n']}"
        nodes[nid] = {"id": nid, "type": "framework", "work": "burhan",
                      "n": e["n"], "titleAr": e.get("titleAr"),
                      "heading": e.get("heading"), "volume": e.get("volume"),
                      "page": e.get("page")}
    return {"nodes": nodes, "itqanFound": c.get("itqanFound"),
            "burhanFound": c.get("burhanFound"),
            "itqanStatus": c.get("itqanStatus")}


# ---------------------------------------------------------------------------
# T — theorem nodes
# ---------------------------------------------------------------------------
def build_theorems() -> Dict[str, Any]:
    from research.cqrf.tools import proof_ledger as PL
    ledger_p = ROOT / "research" / "cqrf" / "data" / "theorem_ledger.json"
    ledger = json.loads(ledger_p.read_text(encoding="utf-8"))
    led = {c["id"]: c for c in ledger["claims"]}
    src = {c["id"]: c for c in PL.THEOREM_CLAIMS}
    nodes: Dict[str, Any] = {}
    conflicts: List[Dict[str, Any]] = []
    for tid in sorted(set(led) | set(src)):
        a = led.get(tid, {})
        b = src.get(tid, {})
        gl, gs = a.get("grade"), b.get("grade")
        conflict = None
        if gl and gs and gl != gs:
            conflict = "CONF-1"
            conflicts.append({"id": "CONF-1", "subject": f"T9 grade ({tid})",
                              "sideA": {"source": "research/cqrf/data/theorem_ledger.json",
                                        "value": gl},
                              "sideB": {"source": "research/cqrf/tools/proof_ledger.py",
                                        "value": gs},
                              "status": "carried_unresolved"})
        nodes[tid] = {"id": tid, "claim": (b.get("claim") or a.get("claim")),
                      "gradeLedger": gl, "gradeSource": gs,
                      "evidenceLedger": a.get("evidence"),
                      "evidenceSource": b.get("evidence"),
                      "toolchain": {"lean": True, "z3": True},
                      "conflict": conflict}
    return {"nodes": nodes, "conflicts": conflicts,
            "ledgerGeneratedAt": ledger.get("generatedAt"),
            "ledgerSha256": _sha(ledger_p.read_text(encoding="utf-8"))}


# ---------------------------------------------------------------------------
# A — agentic rules (canaries about our own code)
# ---------------------------------------------------------------------------
def build_agentic(record: Dict[str, Any]) -> Dict[str, Any]:
    from research.cqrf.agent import epistemic as E

    def canary(fn: Callable[[], Any]) -> Tuple[bool, str]:
        try:
            fn()
            return False, "no violation raised"
        except E.Violation as exc:
            return True, str(exc)
        except Exception as exc:  # pragma: no cover
            return False, f"other exception: {exc}"

    # R1: a ẓannī claim colliding with a qatʿī one is refused by weigh()
    q = E.Evidence(text="a", source="qat'i", thubut=E.Thubut.QATI, claim="c")
    d = E.Evidence(text="b", source="dhanni", thubut=E.Thubut.DHANNI, claim="c")
    w = E.weigh([q, d])
    r1_raised = bool(w["refusedOverrides"])
    r1_msg = "; ".join(w["refusedOverrides"]) or "no override recorded"

    raised2, msg2 = canary(lambda: E.Evidence(text="x", source="s", grade="daif",
                                               purpose=E.Purpose.HUJJAH).check_use())
    raised3, msg3 = canary(lambda: E.Synthesis(
        question="q", consensus="c",
        positions=[E.Position(holder="", statement="", source="")]).check())
    raised4, msg4 = canary(lambda: E.Evidence(text="x", source="s",
                                               dalalah=E.Dalalah.QATI, claim="x").check_dalalah())

    canaries = [
        {"rule": "R1", "raised": r1_raised, "message": r1_msg,
         "messageSha256": _sha(r1_msg)},
        {"rule": "R2", "raised": raised2, "message": msg2, "messageSha256": _sha(msg2)},
        {"rule": "R3", "raised": raised3, "message": msg3, "messageSha256": _sha(msg3)},
        {"rule": "R4", "raised": raised4, "message": msg4, "messageSha256": _sha(msg4)},
    ]

    dalalah = sum(len((r["level3_methodology"] or {}).get("dalalahClaims") or [])
                  for r in record["records"]) if record else 0
    audits = {
        "R4": {"measured": f"{dalalah}/286", "note": "no per-verse dalālah labels exist; "
               "enforced by corpus design (the corpus refuses per-verse qatʿī/ẓannī labels)"},
        "R1": {"notInstantiated": "claims carry no thubūt labels; labeling them would invent semantics"},
        "R2": {"notInstantiated": "E(2) holds no graded narrations"},
        "R3": {"notInstantiated": "no synthesized positions in E(2); naskh bySchool holds determinations, not a synthesis"},
    }
    block = {"rules": ["R1", "R2", "R3", "R4"], "canarySelfTests": canaries,
             "domainAudits": audits}
    digest = _sha(_canon(block))
    block["receipt"] = {"rulesApplied": ["R1", "R2", "R3", "R4"], "digest": digest}
    return block


# ---------------------------------------------------------------------------
# CONF — conflicts register
# ---------------------------------------------------------------------------
def build_conflicts(record: Dict[str, Any], theorems: Dict[str, Any],
                    riwayat: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    conf: List[Dict[str, Any]] = list(theorems.get("conflicts") or [])
    for vk in ("2:132", "2:219"):
        rows = riwayat.get(vk) or []
        live = {s: sum(1 for x in rows if x["statusLive"] == s) for s in ("agrees", "differs", "unverified")}
        recd = {s: sum(1 for x in rows if x["statusAsRecorded"] == s) for s in ("agrees", "differs", "unverified")}
        if live != recd:
            conf.append({
                "id": "CONF-2" if vk == "2:132" else "CONF-3",
                "subject": f"riwāyāt at {vk}",
                "sideA": {"source": "record canonicalReadings", "value": recd},
                "sideB": {"source": "live record_layers.riwayat()", "value": live},
                "status": "carried_unresolved",
            })
    conf.append({"id": "CONF-4", "subject": "Millennium-layer RH status",
                 "sideA": {"source": "M.statusAsGiven", "value": "as given in v1"},
                 "sideB": {"source": "open_problem_ledger RH", "value": "CLAIMED_UNVERIFIED"},
                 "status": "carried_unresolved"})
    return conf


# ---------------------------------------------------------------------------
# Π — input digests
# ---------------------------------------------------------------------------
def build_pi_inputs() -> Dict[str, str]:
    files = [
        "research/cqrf/core/discipline_map.py",
        "research/cqrf/data/surah_002_1_286_cqrf.json",
        "research/cqrf/data/theorem_ledger.json",
        "research/cqrf/agent/epistemic.py",
        "research/cqrf/core/frameworks.py",
        "research/cqrf/core/normalizer.py",
    ]
    out = {}
    for f in files:
        p = ROOT / f
        if p.exists():
            out[f] = _sha(p.read_text(encoding="utf-8"))
    return out
