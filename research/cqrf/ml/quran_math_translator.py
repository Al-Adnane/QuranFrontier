"""QuranMathTranslator: a supervised model that turns a verse into a structured
mathematical record of form, learned meaning-fields, and transmitted citations.

Three layers, each with a different epistemic status:

1. FORMAL (exact): the Parikh vector v ∈ N^28, S = (ℓ, α), d = α − ℓ, the staircase
   minimum c(d), and the slack ℓ − c(d). Deterministic, testable, no learning.
2. MEANING-FIELDS (learned): a probability vector over the repository's own concept
   ontology (domains and concepts) and over the CQRF disciplines whose per-verse state
   varies. The ontology labels are repository-generated and are NOT scholarly-reviewed;
   the head learns to reproduce them and nothing more.
3. FIELDS OF ISLAMIC SCIENCES (descriptive + learned): all 57 CQRF sub-disciplines, each
   with its measured bucket, its per-verse reception state, and a learned probability
   only where the field actually varies across verses.

The model NEVER generates tafsīr, a ruling, or a spiritual score. Where no label is
confident, it abstains. This is an indexing/profile instrument, not a substitute for
the tradition.
"""
from __future__ import annotations

import collections
import dataclasses
import datetime as _dt
import functools
import json
import math
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import joblib
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MultiLabelBinarizer

from research.cqrf.core import discipline_map, math_translation, verse_inputs
from research.cqrf.core.abjad import ABJAD_MASHRIQI
from research.cqrf.ml import fatiha_master
from research.cqrf.qmath import layers as qlayers
from research.cqrf.qmath import model as qmodel
from research.cqrf.qmath import store as qstore
from research.cqrf.qmath import verse as qverse
from research.cqrf.core.guardrails import assert_epistemologically_safe
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as S28, normalize_sigma28

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "research" / "cqrf" / "data"
ONTOLOGY_FILE = ROOT / "data" / "quran" / "corpus_extraction" / "ontology" / "verse_to_concepts_real.json"
MASTER_ONTOLOGY = ROOT / "data" / "quran" / "corpus_extraction" / "ontology" / "master_ontology.json"
DEFAULT_MODEL_PATH = ROOT / "research" / "cqrf" / "data" / "quran_math_translator.joblib"
DEFAULT_METRICS_PATH = ROOT / "research" / "cqrf" / "data" / "quran_math_translator_metrics.json"

MODEL_VERSION = "QMT-1.0"

#: verses whose text itself states a mathematical relation (formal layer only)
FORMAL_STATEMENTS: Dict[str, str] = {
    "2:180": "E = D + B + Σ Sᵢ (bequest before shares); the verse sets no cap on B",
    "2:196": "3 days in ḥajj + 7 on return = 10 complete",
    "2:219": "|harm(khamr)| > |benefit(khamr)| — a strict comparison, no number",
    "2:226": "waiting period for the oath of abstinence: 4 months",
    "2:228": "waiting period: 3 qurūʾ",
    "2:229": "two revocable divorces, then retention with honour or release",
    "2:230": "a third divorce is irrevocable until she marries another husband",
    "2:233": "nursing: two complete years",
    "2:234": "widow's waiting period: 4 months and 10 days",
    "2:240": "provision for the widow: up to one year without expulsion",
    "2:261": "7 ears × 100 grains each = 700",
    "2:282": "witness substitution: 2 men ≡ 1 man + 2 women ⟹ w(f) = ½ w(m)",
}


def _coin_minima(d_max: int) -> List[int]:
    from research.cqrf.ml.coins import coin_minima
    return coin_minima(d_max, sorted({ABJAD_MASHRIQI[c] - 1 for c in S28}))


@dataclasses.dataclass
class Example:
    verse_key: str
    surah: int
    ayah: int
    text_uthmani: str
    translation: str
    features: str
    parikh: Dict[str, int]
    ell: int
    alpha: int
    d: int
    c_d: int
    slack: int
    word_count: int
    domains: List[str] = dataclasses.field(default_factory=list)
    concepts: List[str] = dataclasses.field(default_factory=list)
    variable_fields: List[str] = dataclasses.field(default_factory=list)


@functools.lru_cache(maxsize=1)
def _load_records() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for f in sorted(DATA_DIR.glob("surah_*_cqrf.json")):
        for r in json.loads(f.read_text("utf-8"))["records"]:
            out[r["verseKey"]] = r
    return out


def _citations(record: Dict[str, Any], limit: int = 8) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    for lvl in ("level2_classicalScholarship", "level3_methodology"):
        for _k, val in (record.get(lvl) or {}).items():
            if not isinstance(val, list):
                continue
            for cit in val:
                if not isinstance(cit, dict) or not cit.get("scholarName"):
                    continue
                out.append({
                    "scholar": cit.get("scholarName", ""),
                    "work": cit.get("workTitle", ""),
                    "discipline": cit.get("discipline", ""),
                    "locator": cit.get("locator", ""),
                    "sha256": (cit.get("contentSha256") or "")[:12],
                })
    # dedupe preserving order
    seen = set()
    uniq = []
    for c in out:
        sig = json.dumps(c, sort_keys=True, ensure_ascii=False)
        if sig not in seen:
            seen.add(sig)
            uniq.append(c)
    return uniq[:limit]


@functools.lru_cache(maxsize=8)
def _sura_records(surah: int) -> Dict[str, Dict[str, Any]]:
    """One surah's records, so that a question about one verse does not load all 6,236."""
    return {r["verseKey"]: r for r in qstore.sura_records(surah)}


@functools.lru_cache(maxsize=8)
def _claimed(surah: int) -> Dict[str, Any]:
    """The 57-layer cells of an encoded surah, its formulas counted."""
    return {"cells": qmodel.load(surah, qmodel.signature()).cells}


@functools.lru_cache(maxsize=1)
def _corpus_coverage() -> List[Dict[str, Any]]:
    return discipline_map.build_coverage([])["disciplines"]


def layers57(verse_key: str, record: Dict[str, Any], reading: str) -> List[Dict[str, Any]]:
    """Every one of the 57 layers at this verse: its status and what is on file."""
    surah = int(verse_key.split(":")[0])
    cells = ([c for c in _claimed(surah)["cells"] if c.locus == verse_key]
             if surah in qmodel.available() else qlayers.cells(verse_key, record, {}))
    out = {c.layer: {"id": c.layer, "name": qlayers.BY_ID[c.layer].name, "status": c.status.value,
                     "evidence": list(c.evidence)} for c in cells}
    if verse_key in fatiha_master.VERSES:
        # al-Fātiḥa's own model knows more for a few layers (pauses, readings, revelation)
        rows = {name: r for name, _, r, _, _ in fatiha_master.LAYERS}
        for c in fatiha_master.verse(verse_key, reading)["layers"]:
            if len(rows[c["layer"]]) == 1 and c["status"] == "attested":
                x = out[qlayers.BY_NAME[rows[c["layer"]][0]].id]
                if x["status"] not in ("attested", "not representable"):
                    x.update(status="attested", evidence=c["evidence"])
    return list(out.values())


class QuranMathTranslator:
    """Trainable verse → structured math/meaning-fields model.

    The learned heads reproduce the repository's own labels. They are not independent
    evidence and must not be cited as tafsīr.
    """

    def __init__(self,
                 max_word_features: int = 12000,
                 max_char_features: int = 6000,
                 concept_min_support: int = 5,
                 domain_threshold: float = 0.30,
                 concept_threshold: float = 0.20,
                 field_threshold: float = 0.30) -> None:
        self.max_word_features = max_word_features
        self.max_char_features = max_char_features
        self.concept_min_support = concept_min_support
        self.domain_threshold = domain_threshold
        self.concept_threshold = concept_threshold
        self.field_threshold = field_threshold

        self.word_vec: Optional[TfidfVectorizer] = None
        self.char_vec: Optional[TfidfVectorizer] = None
        self.domain_clf: Optional[OneVsRestClassifier] = None
        self.concept_clf: Optional[OneVsRestClassifier] = None
        self.field_clf: Optional[OneVsRestClassifier] = None

        self.domain_mlb: Optional[MultiLabelBinarizer] = None
        self.concept_mlb: Optional[MultiLabelBinarizer] = None
        self.field_mlb: Optional[MultiLabelBinarizer] = None

        self.metrics: Dict[str, Any] = {}
        self.trained_at: Optional[str] = None

    # ---------------- data ----------------
    def _build_examples(self) -> Tuple[List[Example], List[Example], List[Example], List[Example]]:
        records = _load_records()
        onto = json.loads(ONTOLOGY_FILE.read_text("utf-8"))["mappings"]

        # labels per verse
        dom_by_verse: Dict[str, List[str]] = {}
        con_by_verse: Dict[str, List[str]] = {}
        for vk, items in onto.items():
            for it in items:
                dom_by_verse.setdefault(vk, []).append(it["domain"])
                con_by_verse.setdefault(vk, []).append(it["concept_id"])

        # determine which CQRF disciplines actually vary across verses
        field_states: Dict[str, Dict[str, int]] = collections.defaultdict(collections.Counter)
        for r in records.values():
            pd = ((r.get("level2_classicalScholarship") or {}).get("reception") or {}).get("perDiscipline") or {}
            for k, v in pd.items():
                field_states[k][v] += 1
        variable_fields = sorted(
            k for k, states in field_states.items()
            if len(states) > 1 and min(states.values()) > 0
        )
        # keep fields whose minority state is at least ~0.2% of the corpus; the rest
        # are too sparse to learn honestly and are reported descriptively instead
        total = len(records)
        variable_fields = [k for k in variable_fields
                           if min(field_states[k].values()) / total >= 0.002]

        onto_examples: List[Example] = []
        field_examples: List[Example] = []
        for vk, r in records.items():
            m = r["level4_auxiliaryMetrics"]
            lf = m["letterFunctionals"]
            ell, alpha = lf["ell"], lf["alpha"]
            d = alpha - ell
            c_tab = _coin_minima(d)
            c_d = c_tab[d]
            text_uth = r["level1_textualFoundation"]["textUthmani"]
            translation = r["level1_textualFoundation"].get("translation") or ""
            feats = (translation + " \n " + " ".join(list(normalize_sigma28(text_uth))))
            ex = Example(
                verse_key=vk, surah=int(vk.split(":")[0]), ayah=int(vk.split(":")[1]),
                text_uthmani=text_uth, translation=translation, features=feats,
                parikh=m["parikh"].get("nonzero") or {}, ell=ell, alpha=alpha, d=d,
                c_d=c_d, slack=ell - c_d, word_count=m["wordCount"],
                domains=dom_by_verse.get(vk, []),
                concepts=con_by_verse.get(vk, []),
                variable_fields=[k for k in variable_fields
                                 if ((r.get("level2_classicalScholarship") or {})
                                     .get("reception") or {}).get("perDiscipline", {}).get(k) == "covered"],
            )
            field_examples.append(ex)
            if vk in onto:
                onto_examples.append(ex)

        train_onto = [e for e in onto_examples if e.surah % 5 != 0]
        test_onto = [e for e in onto_examples if e.surah % 5 == 0]
        train_fields = [e for e in field_examples if e.surah % 5 != 0]
        test_fields = [e for e in field_examples if e.surah % 5 == 0]
        return train_onto, test_onto, train_fields, test_fields

    # ---------------- vectorisation ----------------
    def _fit_vectorizers(self, texts: Sequence[str]) -> None:
        self.word_vec = TfidfVectorizer(
            ngram_range=(1, 2), max_features=self.max_word_features,
            min_df=2, sublinear_tf=True)
        self.char_vec = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(2, 4),
            max_features=self.max_char_features, min_df=2, sublinear_tf=True)
        self.word_vec.fit(texts)
        self.char_vec.fit(texts)

    def _vectorize(self, texts: Sequence[str]) -> Any:
        assert self.word_vec is not None and self.char_vec is not None
        Xw = self.word_vec.transform(texts)
        Xc = self.char_vec.transform(texts)
        return hstack([Xw, Xc]).tocsr()

    # ---------------- training ----------------
    def fit(self) -> Dict[str, Any]:
        train_onto, test_onto, train_fields, test_fields = self._build_examples()
        all_train_texts = [e.features for e in
                           {e.verse_key: e for e in (train_onto + train_fields)}.values()]
        self._fit_vectorizers(all_train_texts)

        X_train_onto = self._vectorize([e.features for e in train_onto])
        X_test_onto = self._vectorize([e.features for e in test_onto]) if test_onto else None
        X_train_fields = self._vectorize([e.features for e in train_fields])
        X_test_fields = self._vectorize([e.features for e in test_fields]) if test_fields else None

        all_domains = sorted({d for e in train_onto + test_onto for d in e.domains})
        concept_counts = collections.Counter(c for e in train_onto + test_onto for c in e.concepts)
        keep_concepts = sorted(c for c, n in concept_counts.items() if n >= self.concept_min_support)
        all_fields = sorted({f for e in train_fields + test_fields for f in e.variable_fields})

        self.domain_mlb = MultiLabelBinarizer(classes=all_domains, sparse_output=True)
        self.concept_mlb = MultiLabelBinarizer(classes=keep_concepts, sparse_output=True)
        self.field_mlb = MultiLabelBinarizer(classes=all_fields, sparse_output=True)

        Yd_train = self.domain_mlb.fit_transform([e.domains for e in train_onto]).toarray()
        Yc_train = self.concept_mlb.fit_transform([e.concepts for e in train_onto]).toarray()
        Yf_train = self.field_mlb.fit_transform([e.variable_fields for e in train_fields]).toarray()

        self.domain_clf = OneVsRestClassifier(
            LogisticRegression(max_iter=2000, class_weight="balanced"), n_jobs=1)
        self.concept_clf = OneVsRestClassifier(
            LogisticRegression(max_iter=2000, class_weight="balanced"), n_jobs=1)
        self.field_clf = OneVsRestClassifier(
            LogisticRegression(max_iter=2000, class_weight="balanced"), n_jobs=1)

        self.domain_clf.fit(X_train_onto, Yd_train)
        self.concept_clf.fit(X_train_onto, Yc_train)
        self.field_clf.fit(X_train_fields, Yf_train)

        metrics: Dict[str, Any] = {
            "modelVersion": MODEL_VERSION,
            "trainedAt": _dt.datetime.now(_dt.timezone.utc).isoformat(),
            "trainOntoVerses": len(train_onto),
            "testOntoVerses": len(test_onto),
            "trainFieldVerses": len(train_fields),
            "testFieldVerses": len(test_fields),
            "domainLabels": len(all_domains),
            "conceptLabels": len(keep_concepts),
            "variableFieldLabels": len(all_fields),
            "domainThreshold": self.domain_threshold,
            "conceptThreshold": self.concept_threshold,
            "fieldThreshold": self.field_threshold,
            "labelProvenance": {
                "source": str(ONTOLOGY_FILE.relative_to(ROOT)),
                "repositoryGenerated": True,
                "scholarlyReview": "not performed",
                "warning": ("ontology labels are auto-generated in this repository; "
                            "probabilities are model outputs, not tafsīr or rulings"),
            },
        }
        if test_onto and X_test_onto is not None:
            Yd_test = self.domain_mlb.transform([e.domains for e in test_onto]).toarray()
            Yc_test = self.concept_mlb.transform([e.concepts for e in test_onto]).toarray()
            Pd = self.domain_clf.predict_proba(X_test_onto)
            Pc = self.concept_clf.predict_proba(X_test_onto)
            metrics["domainHead"] = self._metrics(Yd_test, Pd, self.domain_threshold)
            metrics["conceptHead"] = self._metrics(Yc_test, Pc, self.concept_threshold)
        if test_fields and X_test_fields is not None:
            Yf_test = self.field_mlb.transform([e.variable_fields for e in test_fields]).toarray()
            Pf = self.field_clf.predict_proba(X_test_fields)
            metrics["fieldHead"] = self._metrics(Yf_test, Pf, self.field_threshold)

        self.metrics = metrics
        self.trained_at = metrics["trainedAt"]
        return metrics

    @staticmethod
    def _metrics(Y_true: np.ndarray, P: np.ndarray, threshold: float) -> Dict[str, Any]:
        Y_pred = (P >= threshold).astype(int)
        out: Dict[str, Any] = {
            "microF1": float(f1_score(Y_true, Y_pred, average="micro", zero_division=0)),
            "macroF1": float(f1_score(Y_true, Y_pred, average="macro", zero_division=0)),
            "microPrecision": float(precision_score(Y_true, Y_pred, average="micro", zero_division=0)),
            "microRecall": float(recall_score(Y_true, Y_pred, average="micro", zero_division=0)),
        }
        # precision@k (k = 3)
        k = 3
        precs = []
        for i in range(Y_true.shape[0]):
            top = np.argsort(P[i])[::-1][:k]
            hits = sum(1 for j in top if Y_true[i, j] == 1)
            precs.append(hits / k)
        out["precisionAt3"] = float(np.mean(precs)) if precs else 0.0
        return out

    # ---------------- persistence ----------------
    def save(self, model_path: Path = DEFAULT_MODEL_PATH,
             metrics_path: Path = DEFAULT_METRICS_PATH) -> None:
        model_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, model_path)
        metrics_path.write_text(json.dumps(self.metrics, indent=1, ensure_ascii=False), "utf-8")

    @classmethod
    def load(cls, model_path: Path = DEFAULT_MODEL_PATH) -> "QuranMathTranslator":
        return joblib.load(model_path)

    # ---------------- prediction ----------------
    def _probs(self, clf: OneVsRestClassifier, X) -> np.ndarray:
        P = clf.predict_proba(X)
        return np.asarray(P)

    def translate_verse(self, verse_key: str, reading: str = "asim.hafs") -> Dict[str, Any]:
        assert self.word_vec is not None and self.char_vec is not None
        assert self.domain_clf is not None and self.concept_clf is not None and self.field_clf is not None
        head = verse_key.split(":")[0]
        r = _sura_records(int(head)).get(verse_key) if head.isdigit() and 1 <= int(head) <= 114 else None
        if r is None:
            raise KeyError(f"verse {verse_key} not in stored corpus")
        m = r["level4_auxiliaryMetrics"]
        lf = m["letterFunctionals"]
        ell, alpha = lf["ell"], lf["alpha"]
        d = alpha - ell
        c_tab = _coin_minima(d)
        c_d = c_tab[d]
        text_uth = r["level1_textualFoundation"]["textUthmani"]
        translation = r["level1_textualFoundation"].get("translation") or ""
        feats = translation + " \n " + " ".join(list(normalize_sigma28(text_uth)))
        X = self._vectorize([feats])

        Pd = self._probs(self.domain_clf, X)[0]
        Pc = self._probs(self.concept_clf, X)[0]
        Pf = self._probs(self.field_clf, X)[0]

        domain_names = list(self.domain_mlb.classes)
        concept_names = list(self.concept_mlb.classes)
        field_names = list(self.field_mlb.classes)

        top_domains = [(domain_names[i], float(Pd[i])) for i in np.argsort(Pd)[::-1]
                       if Pd[i] >= self.domain_threshold][:8]
        top_concepts = [(concept_names[i], float(Pc[i])) for i in np.argsort(Pc)[::-1]
                        if Pc[i] >= self.concept_threshold][:10]
        top_fields = [(field_names[i], float(Pf[i])) for i in np.argsort(Pf)[::-1]
                      if Pf[i] >= self.field_threshold]

        # all 57 CQRF fields with their measured bucket
        coverage = _corpus_coverage()
        here = {x["name"]: x for x in layers57(verse_key, r, reading)}
        field_catalogue = []
        pd_state = ((r.get("level2_classicalScholarship") or {}).get("reception") or {}).get("perDiscipline") or {}
        field_probs = {field_names[i]: float(Pf[i]) for i in range(len(field_names))}
        for row in coverage:
            key = row.get("key")
            entry: Dict[str, Any] = {
                "layer": row.get("layer"), "field": row.get("name"), "key": key,
                "bucket": row.get("bucket"),
                "measuredFrom": row.get("measuredFrom"),
            }
            # "bucket" is about the corpus as a whole; "status" and "evidence" are about this verse
            entry.update(status=here[row["name"]]["status"], evidence=here[row["name"]]["evidence"])
            if key in pd_state:
                entry["verseState"] = pd_state[key]
            if key in field_probs:
                entry["learnedProbability"] = round(field_probs[key], 4)
            field_catalogue.append(entry)

        record_out = {
            "verseKey": verse_key,
            "textUthmani": text_uth,
            "translation": translation,
            "translationProvenance": "third-party translation included in the dataset; not generated here",
            "formalLayer": {
                "status": "EXACT",
                "parikh": m["parikh"].get("nonzero") or {},
                "ell": ell, "alpha": alpha, "d": d, "c(d)": c_d, "slack": ell - c_d,
                "wordCount": m["wordCount"],
                "explicitFormalStatements": FORMAL_STATEMENTS.get(verse_key),
            },
            # The grammar of every verse as one formula over its word positions (grammatical function, not meaning).
            "grammarFormula": math_translation.structure((r.get("wordSciences") or {}).get("irab") or {},
                                                         verse_inputs.for_verse(verse_key)["words"]),
            # Meaning as formulas. None where no rendering has been written yet.
            "mathLayer": (fatiha_master.translate(verse_key, reading)
                          if verse_key in fatiha_master.VERSES else None),
            # Al-Fātiḥa only: 31 layers routed by kind, sound, pauses.
            "layerModel": ({k: v for k, v in fatiha_master.verse(verse_key, reading).items() if k != "math"}
                           if verse_key in fatiha_master.VERSES else None),
            # The wording and the commentaries as proved formulas, where the sura is encoded.
            "formulas": qverse.meaning(verse_key, reading),
            "meaningLayer": {
                "status": "LEARNED_FROM_REPOSITORY_LABELS",
                "domainProfile": [{"domain": n, "probability": round(p, 4)} for n, p in top_domains],
                "conceptProfile": [{"concept": n, "probability": round(p, 4)} for n, p in top_concepts],
                "abstained": not top_domains and not top_concepts,
                "note": ("probabilities over the repository's own ontology labels; "
                         "not tafsīr, not a ruling, not a claim about divine intent"),
            },
            "sciencesLayer": {
                "status": "DESCRIPTIVE + LEARNED_WHERE_VARIABLE",
                "learnedVariableFields": [{"field": n, "probability": round(p, 4)} for n, p in top_fields],
                "note": ("constant fields are reported from the stored reception layer, "
                         "not learned; the learned head only covers fields that vary"),
            },
            "fieldLayer": field_catalogue,
            "tafsirCitations": _citations(r),
            "provenance": {
                "modelVersion": MODEL_VERSION,
                "trainedAt": self.trained_at,
                "labelProvenance": self.metrics.get("labelProvenance"),
                "dataSha": {
                    "dataset": "114 stored sūrah datasets",
                    "ontology": str(ONTOLOGY_FILE.relative_to(ROOT)),
                },
            },
            "disclaimer": ("mathematical and learned representation only; "
                           "no ḥukm, no spiritual score, no tafsīr generation"),
        }
        assert_epistemologically_safe(record_out)
        return record_out

    def translate_surah(self, surah: int, reading: str = "asim.hafs") -> List[Dict[str, Any]]:
        records = _load_records()
        keys = sorted((k for k in records if k.startswith(f"{surah}:")),
                      key=lambda k: int(k.split(":")[1]))
        return [self.translate_verse(k, reading) for k in keys]


def train(model_path: Path = DEFAULT_MODEL_PATH,
          metrics_path: Path = DEFAULT_METRICS_PATH) -> Dict[str, Any]:
    t = QuranMathTranslator()
    metrics = t.fit()
    t.save(model_path, metrics_path)
    return metrics
