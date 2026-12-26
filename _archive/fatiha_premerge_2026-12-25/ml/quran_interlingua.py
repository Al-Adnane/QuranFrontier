"""QuranInterlingua: a typed graph that maps verses and their tradition into a
single mathematical object.

The object is a typed attributed multigraph:

    G = (V, E, τ, λ, π)

where

* ``V`` is the set of typed nodes (verse, science, evidence, word, form, reading, …),
* ``E`` is the set of typed edges between them,
* ``τ`` assigns each node/edge a type from a closed vocabulary,
* ``λ`` assigns a label/payload,
* ``π`` assigns provenance (file, locator, hash).

Every one of the 51 sub-disciplines of ʿulūm al-Qurʾān is present as a node, whether or
not a verse carries evidence for it. Evidence nodes attach to their science and to the
verse they evidence. The result is a functor-shaped object: a math-only reader can walk
it, filter it, diff it, and reason over it without ever needing prose.
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from research.cqrf.core.discipline_map import TAXONOMY
from research.cqrf.core.guardrails import assert_epistemologically_safe

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "research" / "cqrf" / "data"
CLASSICAL_CORPUS = (ROOT / "data" / "quran" / "corpus_extraction" / "classical" /
                    "data" / "classical_corpus.json")

_SCHEMA_VERSION = "QIG-1.0"


def _slug(name: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower()
    return s or "field"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class InterlinguaBuilder:
    """Builds a typed graph from verse records and the 51-science taxonomy."""

    def __init__(self) -> None:
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.edges: List[Dict[str, Any]] = []
        self._edge_keys: set[str] = set()
        self._science_ids: Dict[str, str] = {}          # taxonomy name → node id
        self._science_by_key: Dict[str, List[str]] = collections.defaultdict(list)
        self._science_by_slug: Dict[str, str] = {}
        self._ensure_science_nodes()

    # ------------------------------------------------------------------
    # primitives
    # ------------------------------------------------------------------
    def add_node(self, node_id: str, type_: str, label: Optional[str] = None,
                 payload: Optional[Dict[str, Any]] = None,
                 provenance: Optional[Dict[str, Any]] = None) -> str:
        if node_id in self.nodes:
            return node_id
        node: Dict[str, Any] = {"id": node_id, "type": type_}
        if label is not None:
            node["label"] = label
        if payload:
            node["payload"] = payload
        if provenance:
            node["provenance"] = provenance
        self.nodes[node_id] = node
        return node_id

    def add_edge(self, source: str, target: str, relation: str,
                 payload: Optional[Dict[str, Any]] = None,
                 provenance: Optional[Dict[str, Any]] = None) -> str:
        key = (source, relation, target)
        if key in self._edge_keys:
            return f"edge:{abs(hash(key)) % 10**12}"
        eid = f"edge:{len(self.edges) + 1:06d}"
        edge: Dict[str, Any] = {"id": eid, "source": source, "relation": relation,
                                "target": target}
        if payload:
            edge["payload"] = payload
        if provenance:
            edge["provenance"] = provenance
        self.edges.append(edge)
        self._edge_keys.add(key)
        return eid

    # ------------------------------------------------------------------
    # science nodes (all 51, always present)
    # ------------------------------------------------------------------
    def _ensure_science_nodes(self) -> None:
        for row in TAXONOMY:
            slug = _slug(row["name"])
            sid = f"science:{row['layer']}:{slug}"
            self._science_ids[row["name"]] = sid
            self._science_by_slug[slug] = sid
            if row.get("key"):
                self._science_by_key[row["key"]].append(sid)
            self.add_node(
                sid, "science", label=row["name"],
                payload={
                    "layer": row["layer"],
                    "key": row.get("key"),
                    "bucket": row["bucket"],
                    "note": row.get("note"),
                },
                provenance={"source": "research/cqrf/core/discipline_map.py:TAXONOMY"},
            )

    def science_id(self, key_or_name: str) -> Optional[str]:
        if key_or_name in self._science_by_key:
            return self._science_by_key[key_or_name][0]
        return self._science_by_slug.get(_slug(key_or_name))

    def science_ids_for_key(self, key: str) -> List[str]:
        return self._science_by_key.get(key, [])

    # ------------------------------------------------------------------
    # evidence helpers
    # ------------------------------------------------------------------
    def _add_evidence(self, verse_id: str, kind: str, science_keys: Iterable[str],
                      payload: Dict[str, Any],
                      provenance: Optional[Dict[str, Any]] = None) -> str:
        digest = _sha(json.dumps(payload, sort_keys=True, ensure_ascii=False))[:12]
        nid = f"{kind}:{digest}"
        self.add_node(nid, kind, payload=payload, provenance=provenance)
        self.add_edge(verse_id, nid, "has_evidence")
        for key in science_keys:
            for sid in self.science_ids_for_key(key):
                self.add_edge(nid, sid, "evidences")
        return nid

    # ------------------------------------------------------------------
    # verse mapping
    # ------------------------------------------------------------------
    def add_verse(self, record: Dict[str, Any]) -> str:
        vk = record["verseKey"]
        surah, ayah = (int(x) for x in vk.split(":"))
        vid = f"verse:{surah}:{ayah}"
        l1 = record["level1_textualFoundation"]
        self.add_node(
            vid, "verse",
            payload={
                "surah": surah, "ayah": ayah,
                "textUthmani": l1["textUthmani"],
                "revelationType": l1.get("revelationType"),
                "primaryQiraah": l1.get("primaryQiraah"),
            },
            provenance={"sourceFile": f"surah_{surah:03d}_1_286_cqrf.json"},
        )

        # ---- formal layer (exact) -------------------------------------
        m = record["level4_auxiliaryMetrics"]
        lf = m["letterFunctionals"]
        ell, alpha = lf["ell"], lf["alpha"]
        d = alpha - ell
        c_tab = _coin_minima(d)
        c_d = c_tab[d]
        form_id = f"form:{surah}:{ayah}"
        self.add_node(
            form_id, "form",
            payload={
                "parikh": m["parikh"].get("nonzero") or {},
                "ell": ell, "alpha": alpha, "d": d,
                "c(d)": c_d, "slack": ell - c_d,
                "wordCount": m["wordCount"],
                "letterCount_sigma28": m["letterCount_sigma28"],
            },
            provenance={"source": "level4_auxiliaryMetrics"},
        )
        self.add_edge(vid, form_id, "has_form")

        # ---- 51 science nodes, always ---------------------------------
        pd_state = ((record.get("level2_classicalScholarship") or {})
                    .get("reception") or {}).get("perDiscipline") or {}
        for row in TAXONOMY:
            sid = self._science_ids[row["name"]]
            self.add_edge(vid, sid, "has_science",
                          payload={"verseState": pd_state.get(row.get("key"), "absent")
                                   if row.get("key") else "not_verse_specific"})

        # ---- evidence: tafsir citations -------------------------------
        for cit in (record.get("level2_classicalScholarship") or {}).get("classicalTafsir", []):
            self._add_evidence(
                vid, "tafsir_span", [cit.get("discipline", "")], {
                    "scholar": cit.get("scholarName"),
                    "work": cit.get("workTitle"),
                    "locator": cit.get("locator"),
                    "contentSha256": cit.get("contentSha256"),
                    "contentChars": cit.get("contentChars"),
                    "discipline": cit.get("discipline"),
                    "verseSpecific": cit.get("verseSpecific"),
                },
                provenance={"source": "level2_classicalScholarship.classicalTafsir"},
            )

        # ---- evidence: asbab ------------------------------------------
        for cit in (record.get("level2_classicalScholarship") or {}).get("asbabCitations", []):
            self._add_evidence(
                vid, "asbab_span", ["asbab"], {
                    "sourceWork": cit.get("sourceWork"),
                    "locator": cit.get("locator"),
                    "chars": cit.get("chars"),
                },
                provenance={"source": "level2_classicalScholarship.asbabCitations"},
            )

        # ---- evidence: qiraat readings --------------------------------
        for reading in l1.get("canonicalReadings", []):
            self._add_evidence(
                vid, "qiraat_reading", ["qiraat"], {
                    "reader": reading.get("reader"),
                    "transmission": reading.get("transmission"),
                    "status": reading.get("status"),
                    "source": reading.get("source"),
                },
                provenance={"source": "level1_textualFoundation.canonicalReadings"},
            )

        # ---- evidence: word sciences ----------------------------------
        ws = record.get("wordSciences") or {}
        for idx in range(1, m["wordCount"] + 1):
            word_payload: Dict[str, Any] = {"index": idx}
            science_keys: List[str] = []
            irab = (ws.get("irab") or {}).get(str(idx))
            if irab:
                word_payload["irab"] = irab
                science_keys.append("irab")
            sarf = (ws.get("sarf") or {}).get(str(idx))
            if sarf:
                word_payload["sarf"] = sarf
                science_keys.append("sarf")
            rasm = (ws.get("rasm") or {}).get(str(idx))
            if rasm and rasm != "-":
                word_payload["rasm"] = rasm
                science_keys.append("rasm")
            qir = (ws.get("qiraat") or {}).get(str(idx)) if isinstance(ws.get("qiraat"), dict) else None
            if qir:
                word_payload["qiraat"] = qir
                science_keys.append("qiraat")
            wid = f"word:{surah}:{ayah}:{idx}"
            self.add_node(wid, "word", payload=word_payload,
                          provenance={"source": "wordSciences"})
            self.add_edge(vid, wid, "has_word")
            for key in science_keys:
                for sid in self.science_ids_for_key(key):
                    self.add_edge(wid, sid, "evidences")

        # ---- evidence: tajwid -----------------------------------------
        taj = (record.get("ayahSciences") or {}).get("tajweed")
        if taj:
            self._add_evidence(vid, "tajweed_rule", ["tajwid"],
                               {"text": taj},
                               provenance={"source": "ayahSciences.tajweed"})

        # ---- evidence: asbab present ----------------------------------
        if (record.get("ayahSciences") or {}).get("asbabPresent"):
            self._add_evidence(vid, "asbab_present", ["asbab"],
                               {"text": (record.get("ayahSciences") or {}).get("asbab")},
                               provenance={"source": "ayahSciences.asbab"})

        # ---- evidence: rhetorical -------------------------------------
        for rc in (record.get("level3_methodology") or {}).get("rhetoricalCitations", []):
            self._add_evidence(
                vid, "rhetorical_span", [rc.get("discipline", "")], {
                    "scholar": rc.get("scholarName"),
                    "work": rc.get("workTitle"),
                    "locator": rc.get("locator"),
                    "contentSha256": rc.get("contentSha256"),
                },
                provenance={"source": "level3_methodology.rhetoricalCitations"},
            )

        # ---- evidence: layers ------------------------------------------
        layers = record.get("layers") or {}
        naskh = layers.get("naskhLiterature") or {}
        if naskh.get("bySchool") or naskh.get("makkiIdahStatements"):
            self._add_evidence(vid, "naskh_evidence", ["nasikh"], naskh,
                               provenance={"source": "layers.naskhLiterature"})
        ahkam_works = layers.get("ahkamWorks")
        if isinstance(ahkam_works, dict) and any(ahkam_works.values()):
            self._add_evidence(vid, "ahkam_evidence", ["ahkam"], layers["ahkamWorks"],
                               provenance={"source": "layers.ahkamWorks"})
        if layers.get("lexiconHeadwords"):
            self._add_evidence(vid, "lexicon_evidence", ["gharib"], layers["lexiconHeadwords"],
                               provenance={"source": "layers.lexiconHeadwords"})
        if layers.get("fawasil"):
            self._add_evidence(vid, "fawasil_evidence", ["fawasil"], layers["fawasil"],
                               provenance={"source": "layers.fawasil"})
        if layers.get("tawjih"):
            self._add_evidence(vid, "tawjih_evidence", ["tawjih"], layers["tawjih"],
                               provenance={"source": "layers.tawjih"})
        if layers.get("mutashabihLafzi") and (layers["mutashabihLafzi"].get("pairs")
                                              or layers["mutashabihLafzi"].get("repeatedIn")):
            self._add_evidence(vid, "mutashabih_evidence", ["muhkam"], layers["mutashabihLafzi"],
                               provenance={"source": "layers.mutashabihLafzi"})
        if layers.get("usulFormSignals"):
            self._add_evidence(vid, "usul_signals", ["usul"], layers["usulFormSignals"],
                               provenance={"source": "layers.usulFormSignals"})
        if layers.get("waqfPositions") or layers.get("waqfMarks"):
            self._add_evidence(vid, "waqf_evidence", ["waqf"], {
                "positions": layers.get("waqfPositions"),
                "marks": layers.get("waqfMarks"),
            }, provenance={"source": "layers.waqf*"})

        return vid

    # ------------------------------------------------------------------
    # build
    # ------------------------------------------------------------------
    def build(self, records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
        verse_ids = [self.add_verse(r) for r in records]
        graph = {
            "schemaVersion": _SCHEMA_VERSION,
            "objectType": "QuranInterlinguaGraph",
            "nodes": self.nodes,
            "edges": self.edges,
            "meta": {
                "verseCount": len(verse_ids),
                "nodeCount": len(self.nodes),
                "edgeCount": len(self.edges),
                "scienceCount": len(TAXONOMY),
                "sciences": [self._science_ids[row["name"]] for row in TAXONOMY],
                "verseIds": verse_ids,
                "generatedAt": _dt_now(),
            },
        }
        graph["graphSignature"] = _sha(json.dumps(
            {"nodes": self.nodes, "edges": self.edges},
            sort_keys=True, ensure_ascii=False))
        return graph


def _dt_now() -> str:
    import datetime as _dt
    return _dt.datetime.now(_dt.timezone.utc).isoformat()


def _coin_minima(d_max: int) -> List[int]:
    E = sorted({a - 1 for a in (ABJAD_WEIGHTS[c] for c in S28)})
    inf = 10 ** 9
    c = [inf] * (d_max + 1)
    c[0] = 0
    for e in E:
        for x in range(e, d_max + 1):
            if c[x - e] + 1 < c[x]:
                c[x] = c[x - e] + 1
    return c


from research.cqrf.core.abjad import ABJAD_MASHRIQI as ABJAD_WEIGHTS  # noqa: E402
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28    # noqa: E402


# ---------------------------------------------------------------------------
# public helpers
# ---------------------------------------------------------------------------
def build_for_surah(surah: int) -> Dict[str, Any]:
    src = DATA_DIR / f"surah_{surah:03d}_1_286_cqrf.json"
    if not src.exists():
        alt = DATA_DIR / f"surah_{surah:03d}_1_{surah}_cqrf.json"
        if alt.exists():
            src = alt
        else:
            raise FileNotFoundError(f"no stored dataset for surah {surah}")
    records = json.loads(src.read_text("utf-8"))["records"]
    builder = InterlinguaBuilder()
    return builder.build(records)


def section(graph: Dict[str, Any], verse_key: str) -> Dict[str, List[str]]:
    """Return the evidence section for one verse: science id → evidence node ids."""
    vid = f"verse:{verse_key.replace(':', ':')}"
    out: Dict[str, List[str]] = {}
    for e in graph["edges"]:
        if e["source"] != vid or e["relation"] != "has_evidence":
            continue
        ev = e["target"]
        for e2 in graph["edges"]:
            if e2["source"] == ev and e2["relation"] == "evidences":
                out.setdefault(e2["target"], []).append(ev)
    return out


def save(graph: Dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(graph, indent=1, ensure_ascii=False), "utf-8")
    return path


def load(path: Path) -> Dict[str, Any]:
    return json.loads(Path(path).read_text("utf-8"))
