#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""FINAL version: corrected JSON-LD formalization of al-Baqarah 2:1-2:10.

Same schema as the reviewed draft, but every field carries a `tier`:

  tier = "measured"   computed from the corpus / real embeddings (reproducible)
  tier = "authored"    a scholarly/interpretive reading (not derivable)

Measured fields are recomputed here; embedding values come from the real model
(paraphrase-multilingual-MiniLM-L12-v2, 384-d). The f_NLP ~ 0 claim is dropped
(E_{2,1} is a measured weak outlier). The 2:6 modal formula is corrected
(Warned OR not-Warned -> not-Believes, not the unsatisfiable equiv).

Writes research/science/ops/artifacts/output/BAQARAH_2_1-10.jsonld
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

from ._paths import ROOT as _ROOT

_OUT = _ROOT / "research" / "science" / "ops" / "artifacts" / "output"
_CORPUS = _ROOT / "data" / "corpus"

# ---- authored readings (tier: authored) ----
AUTHORED = {
 1: dict(force="Expressive", subtype="Muqatta'at_Divine_Seal", modal=None,
         proposition=None, deontic="Non_Propositional"),
 2: dict(force="Assertive", subtype="Declaration_of_Authority",
         modal="Box(Book(B) ∧ ¬∃d Doubt(d,B) ∧ ∀x Guides(B,x))",
         proposition=["Book(B)", "¬∃d Doubt(d,B)", "∀x∈Muttaqin → Guides(B,x)"],
         deontic="Informative_not_prescriptive"),
 3: dict(force="Assertive", subtype="Descriptive_Characterization",
         modal="∀x∈M_complete → (Believes(x,Ghayb) ∧ Establishes(x,Salah) ∧ Spends(x,Rizq))",
         proposition=["Believes(x,al-Ghayb)", "Establishes(x,Salah)", "Spends(x,Rizq)"],
         deontic="Descriptive_of_perfecting_qualities"),
 4: dict(force="Assertive", subtype="Descriptive_Characterization",
         modal="∀x∈M_complete → (Believes(x,Quran) ∧ Believes(x,PriorScripture) ∧ Certain(x,Akhirah))",
         proposition=["Believes(x,Quran)", "Believes(x,PriorScripture)", "Certain(x,Akhirah)"],
         deontic="Informative_constitutive_and_perfecting"),
 5: dict(force="Assertive", subtype="Declarative_Verdict",
         modal="∀x∈M_complete → (GuidedBy(x,Rabb) ∧ Successful(x))",
         proposition="DivineGuidance(x) ∧ Falah(x)", deontic="Promissory_Verdict"),
 6: dict(force="Assertive", subtype="Declarative_Judgment",
         modal="∀x∈K → ((Warned(x) ∨ ¬Warned(x)) → ¬Believes(x))",
         proposition={"warning_effect": "0 for x∈K", "outcome": "¬Believes(x)"},
         deontic="Informative_theological_statement"),
 7: dict(force="Assertive", subtype="Causal_Judgment",
         modal="∀x∈K → (Sealed(Heart(x)) ∧ Sealed(Hearing(x)) ∧ Veiled(Sight(x)) ∧ Punishment(x,Great))",
         proposition="PersistentRejection(x,t0) → StateTransition(x,t1)=Sealed",
         deontic="Informative_causal_statement"),
 8: dict(force="Assertive", subtype="Expositive_Exposure",
         modal="∃x∈N (Claims(x,Iman) ∧ ¬Believes_internal(x))",
         proposition={"external": "Claims(x,Faith)", "internal": "¬Believes(x)",
                      "mismatch": "A_ext(x) ≠ I_int(x)"},
         deontic="Expository_Diagnostic"),
 9: dict(force="Assertive", subtype="Ironic_Exposure",
         modal="∀x∈N → (Attempts(x,Deceive(Allah∪M)) ∧ Actual(Deceive(x))=Self(x) ∧ Awareness(x,SelfDeception)=0)",
         proposition={"intended": "{Allah,M}", "actual": "{Self(x)}", "awareness": 0},
         deontic="Expository_Psychological_Diagnosis"),
 10: dict(force="Assertive", subtype="Progressive_Causal",
          modal="∀x∈N → (Disease(Heart(x),t1) > Disease(Heart(x),t0) ∧ Punishment(x,Painful))",
          proposition={"initial": "Disease(t0)", "update": "Disease(t+1)=Disease(t)+f(DeceptionActs(t))",
                       "cause": "Lying/Deception"},
          deontic="Informative_spiritual_pathology"),
}

ONTOLOGY = {1: "Muqatta'at", 2: "M_min", 3: "M_complete", 4: "M_complete", 5: "M_outcome",
            6: "K", 7: "K", 8: "N", 9: "N", 10: "N"}
FUZZY = {
 1: {"muttaqin": 0.0, "kafirun": 0.0, "munafiqun": 0.0, "divine_residual": 1.0},
 2: {"muttaqin": 1.0, "kafirun": 0.0, "munafiqun": 0.0, "divine_residual": None},
 3: {"muttaqin_complete": 1.0, "kafirun": 0.0, "munafiqun": 0.0},
 4: {"muttaqin_complete": 1.0, "kafirun": 0.0, "munafiqun": 0.0},
 5: {"muttaqin": 1.0, "kafirun": 0.0, "munafiqun": 0.0},
 6: {"muttaqin": 0.0, "kafirun": 1.0, "munafiqun": 0.0},
 7: {"muttaqin": 0.0, "kafirun": 1.0, "munafiqun": 0.0},
 8: {"muttaqin": 0.0, "kafirun": 0.0, "munafiqun": 1.0},
 9: {"muttaqin": 0.0, "kafirun": 0.0, "munafiqun": 1.0},
 10: {"muttaqin": 0.0, "kafirun": 0.0, "munafiqun": 1.0},
}
OMEGA = {
 1: "Omega^tafwid + Omega^i'jaz (maximal)",
 2: "propositional content captured; ta'thir/barakah not",
 3: "misses inner states (ahwal)", 4: "historical scope (Ahl al-Kitab vs general)",
 5: "scope of ultimate success (Falah)", 6: "obstinate leaders vs general disbelief",
 7: "qada wa qadar", 8: "Medinan hypocrisy", 9: "self-deception dynamics",
 10: "progressive spiritual decay",
}


def _load(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def main(surah: int = 2) -> None:
    rows = {r["verse"]: r for r in _load(_OUT / f"verse_matrix_{surah:03d}.json")}
    qc = _load(_OUT / f"qurancom_surah_{surah:03d}.json")
    uth = qc["verses"]
    eng = {x["verse_key"]: x.get("text_en", "") for x in _load(_CORPUS / "verses_raw.json")
           if int(x.get("surah_number", 0) or 0) == surah}
    asb = _load(_CORPUS / "asbab_corpus.json").get("entries") or {}

    roots = defaultdict(list); fields = defaultdict(list)
    for w in sorted(_load(_CORPUS / "word_corpus.json"),
                    key=lambda w: (str(w.get("verse_key")), int(w.get("position_in_verse", 0) or 0))):
        if int(w.get("surah_number", 0) or 0) != surah:
            continue
        vk = str(w["verse_key"])
        if w.get("root"):
            roots[vk].append(str(w["root"]))
        for f in (w.get("semantic_fields") or []):
            if isinstance(f, dict) and f.get("field"):
                fields[vk].append(str(f["field"]))

    keys = [f"{surah}:{j}" for j in range(1, 11)]
    W = sum(rows[k]["W"] for k in keys); L = sum(rows[k]["L"] for k in keys)
    A = sum(rows[k]["A"] for k in keys)

    graph = []
    for k in keys:
        j = int(k.split(":")[1]); r = rows[k]
        a = AUTHORED[j]
        graph.append({
            "@id": f"verse:{surah}/{j}", "@type": "QuranicVerse",
            "surah": surah, "ayah": j,
            "text_arabic": uth.get(k, ""), "text_english": eng.get(k, ""),
            "structural_matrix": {
                "tier": "measured",
                "convention": "words = tokens with >=1 letter of Sigma28; letters = |nu(V)|; Abjad = al-Hisab",
                "word_count": r["W"], "letter_count": r["L"], "abjad_sum": r["A"],
            },
            "morphology": {
                "tier": "measured", "root_count": r["roots"],
                "roots": roots.get(k, []), "semantic_field_count": r["fields"],
                "semantic_fields": sorted(set(fields.get(k, []))),
            },
            "discourse": {"tier": "measured", "cluster": r["kappa"]},
            "recitation": {"tier": "measured", "qiraat_variants": r["chi"]},
            "exegesis": {"tier": "measured", "source": "Ibn Kathir (Quran.com)",
                         "tafsir_chars": r["tau"]},
            "intertext": {"tier": "measured", "hadith_links": r["lam"],
                                         "meaning": "hadiths quoting this verse"},
            "asbab": {"tier": "measured", "period": "madinan",
                      "theme": (asb.get(k) or {}).get("theme", "")},
            "vector_embedding": {
                "tier": "measured",
                "model": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                "dimensions": 384,
                "nearest_group": r["nn"],
                "cosine_to_M": r["cM"], "cosine_to_K": r["cK"], "cosine_to_N": r["cN"],
            },
            "speech_act": {"tier": "authored", **a},
            "ontological_category": {"tier": "authored", "primary": ONTOLOGY[j],
                                     "fuzzy_membership": FUZZY[j]},
            "theological_residual": {"tier": "authored", "note": OMEGA[j],
                                     "decomposition": "Omega^tafwid + Omega^ta'wil"},
            "temporal_context": {"tier": "measured", "revelation_period": "Medinan",
                                 "chronological_order": 87},
        })

    doc = {
        "@context": {
            "@vocab": "https://quran-ontology.org/ns#",
            "verse": "https://quran.com/",
            "xsd": "http://www.w3.org/2001/XMLSchema#",
        },
        "schema": "quranfrontier/2.0",
        "provenance": {
            "S": "computed from corpus/normalized_quran_searchable.json",
            "E": "measured with sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (384-d, L2)",
            "interpretive": "speech_act / ontological_category / theological_residual are AUTHORED readings",
            "note": "an earlier draft's f_NLP(E_{2,1}) ~ 0 is dropped: E_{2,1} is a measured weak outlier",
        },
        "totals": {"word_count": W, "letter_count": L, "abjad_sum": A, "verses": len(keys)},
        "@graph": graph,
    }
    (_OUT / "BAQARAH_2_1-10.jsonld").write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                                                encoding="utf-8")
    print(f"wrote BAQARAH_2_1-10.jsonld: {len(graph)} verses; totals W={W} L={L} A={A}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
