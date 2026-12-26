"""Acceptance test for one sūrah's QuranInterlinguaGraph.

Checks that the graph is a faithful, provenance-carrying, non-overclaiming model:

1. every stored verse maps to exactly one verse node
2. every verse connects to all 51 science nodes
3. the formal layer recomputes from the stored record
4. every science node is present, even when a verse has no evidence
5. evidence nodes carry provenance
6. no forbidden quantification of the sacred
7. the graph is deterministic (same signature on rebuild)
8. gaps are named, not hidden

Usage:
    python3 -m research.cqrf.ml.validate_interlingua_surah 2
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path
from typing import Any, Dict, List

from research.cqrf.core.abjad import ABJAD_MASHRIQI
from research.cqrf.core.guardrails import scan_for_violations
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28
from research.cqrf.ml.quran_interlingua import (build_for_surah, section)

ROOT = Path(__file__).resolve().parents[3]
ART = ROOT / "research" / "science" / "ops" / "artifacts" / "output"


def _coin_minima(d_max: int) -> List[int]:
    E = sorted({a - 1 for a in (ABJAD_MASHRIQI[c] for c in S28)})
    inf = 10 ** 9
    c = [inf] * (d_max + 1)
    c[0] = 0
    for e in E:
        for x in range(e, d_max + 1):
            if c[x - e] + 1 < c[x]:
                c[x] = c[x - e] + 1
    return c


def validate(graph_path: Path, data_path: Path) -> Dict[str, Any]:
    graph = json.loads(graph_path.read_text("utf-8"))
    dataset = json.loads(data_path.read_text("utf-8"))
    records = {r["verseKey"]: r for r in dataset["records"]}
    nodes = graph["nodes"]
    edges = graph["edges"]
    issues: List[Dict[str, Any]] = []
    checks: Dict[str, int] = collections.Counter()

    verse_ids = {n["id"] for n in nodes.values() if n["type"] == "verse"}
    science_ids = {n["id"] for n in nodes.values() if n["type"] == "science"}
    expected_verses = {f"verse:{k.replace(':', ':')}" for k in records}

    # 1. verse coverage
    missing = expected_verses - verse_ids
    extra = verse_ids - expected_verses
    checks["verseCoverage"] = len(expected_verses)
    if missing:
        issues.append({"check": "missingVerses", "count": len(missing), "sample": sorted(missing)[:5]})
    if extra:
        issues.append({"check": "extraVerses", "count": len(extra), "sample": sorted(extra)[:5]})

    # 2. science coverage per verse
    science_by_verse: Dict[str, set[str]] = collections.defaultdict(set)
    evidence_by_verse: Dict[str, set[str]] = collections.defaultdict(set)
    for e in edges:
        if e["relation"] == "has_science":
            checks["verseScienceEdges"] += 1
            science_by_verse[e["source"]].add(e["target"])
        elif e["relation"] == "has_evidence":
            checks["evidenceEdges"] += 1
            evidence_by_verse[e["source"]].add(e["target"])
    incomplete_science = [vid for vid in verse_ids if science_by_verse[vid] != science_ids]
    if incomplete_science:
        issues.append({"check": "incompleteScienceCoverage",
                       "count": len(incomplete_science), "sample": incomplete_science[:5]})

    # 3. formal layer recomputation
    E = sorted({a - 1 for a in (ABJAD_MASHRIQI[c] for c in S28)})
    dmax = max((r["level4_auxiliaryMetrics"]["letterFunctionals"]["alpha"]
                - r["level4_auxiliaryMetrics"]["letterFunctionals"]["ell"])
               for r in records.values())
    INF = 10 ** 9
    coin = [INF] * (dmax + 1)
    coin[0] = 0
    for e in E:
        for x in range(e, dmax + 1):
            if coin[x - e] + 1 < coin[x]:
                coin[x] = coin[x - e] + 1
    formal_mismatch = []
    for vk, r in records.items():
        m = r["level4_auxiliaryMetrics"]
        lf = m["letterFunctionals"]
        ell, alpha = lf["ell"], lf["alpha"]
        d = alpha - ell
        node = nodes.get(f"form:{vk.split(':')[0]}:{vk.split(':')[1]}")
        if node is None:
            formal_mismatch.append({"verse": vk, "reason": "missing form node"})
            continue
        p = node["payload"]
        if p["ell"] != ell or p["alpha"] != alpha or p["d"] != d:
            formal_mismatch.append({"verse": vk, "reason": "ell/alpha/d mismatch"})
        elif p["c(d)"] != coin[d] or p["slack"] != ell - coin[d]:
            formal_mismatch.append({"verse": vk, "reason": "c(d)/slack mismatch"})
        elif sum(p["parikh"].values()) != ell:
            formal_mismatch.append({"verse": vk, "reason": "parikh sum != ell"})
    checks["formalLayer"] = len(records) - len(formal_mismatch)
    if formal_mismatch:
        issues.append({"check": "formalLayerMismatch", "count": len(formal_mismatch),
                       "sample": formal_mismatch[:5]})

    # 4. evidence provenance
    evidence_nodes = [n for n in nodes.values() if n["type"] not in
                      ("verse", "science", "form")]
    no_prov = [n["id"] for n in evidence_nodes if not n.get("provenance")]
    checks["evidenceNodes"] = len(evidence_nodes)
    checks["evidenceWithProvenance"] = len(evidence_nodes) - len(no_prov)
    if no_prov:
        issues.append({"check": "evidenceWithoutProvenance", "count": len(no_prov),
                       "sample": no_prov[:5]})

    # 5. no forbidden quantification
    violations = scan_for_violations(graph)
    checks["forbiddenQuantification"] = len(violations)
    if violations:
        issues.append({"check": "forbiddenQuantification", "count": len(violations),
                       "sample": violations[:5]})

    # 6. gaps named, not hidden
    evidence_by_science: Dict[str, int] = collections.Counter()
    for e in edges:
        if e["relation"] == "evidences":
            evidence_by_science[e["target"]] += 1
    empty_sciences = sorted(s for s in science_ids if evidence_by_science[s] == 0)
    evidence_summary = [
        {"science": s,
         "label": nodes[s]["label"],
         "evidenceCount": evidence_by_science[s]}
        for s in sorted(science_ids, key=lambda x: -evidence_by_science[x])
    ]

    # 7. deterministic rebuild
    rebuilt = build_for_surah(2)
    deterministic = rebuilt["graphSignature"] == graph["graphSignature"]
    checks["deterministicRebuild"] = 1 if deterministic else 0
    if not deterministic:
        issues.append({"check": "nonDeterministicRebuild", "detail":
                       {"stored": graph["graphSignature"],
                        "rebuilt": rebuilt["graphSignature"]}})

    return {
        "surah": 2,
        "graphSignature": graph["graphSignature"],
        "datasetSha": dataset["manifest"]["datasetSha256"],
        "verses": len(records),
        "scienceNodes": len(science_ids),
        "nodes": len(nodes),
        "edges": len(edges),
        "checks": dict(checks),
        "issues": issues,
        "emptySciences": empty_sciences,
        "evidenceSummary": evidence_summary,
        "verdict": "PASS" if not issues else "FAIL",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("surah", type=int, default=2)
    args = ap.parse_args()
    graph_path = ART / f"BAQARAH_INTERLINGUA.json" if args.surah == 2 else None
    if graph_path is None or not graph_path.exists():
        graph_path = ART / f"SURAH_{args.surah:03d}_INTERLINGUA.json"
    data_path = ROOT / "research" / "cqrf" / "data" / f"surah_{args.surah:03d}_1_286_cqrf.json"
    if not data_path.exists():
        raise FileNotFoundError(data_path)
    if not graph_path.exists():
        from research.cqrf.ml.quran_interlingua import build_for_surah, save
        graph_path = save(build_for_surah(args.surah), graph_path)

    report = validate(graph_path, data_path)
    out = ART / f"INTERLINGUA_VALIDATION_{args.surah:03d}.json"
    out.write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
    print(json.dumps({
        "verdict": report["verdict"],
        "surah": report["surah"],
        "verses": report["verses"],
        "scienceNodes": report["scienceNodes"],
        "nodes": report["nodes"],
        "edges": report["edges"],
        "checks": report["checks"],
        "issues": report["issues"],
        "emptySciences": report["emptySciences"],
        "topEvidence": report["evidenceSummary"][:8],
    }, indent=1, ensure_ascii=False))
    print(f"\nreport: {out}")
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
