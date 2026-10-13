"""engine — the grounded conversation layer.

Takes a question, retrieves the relevant primary-source passages, audits the
evidence with the repository's existing engines, and returns an answer whose
every sentence is tied to a citation.

Design:

1. **Retrieve** primary-source passages (Quran / hadith / tafsir).
2. **Audit** them with the repository's own machinery:
   * ``ClaimProvenanceEngine`` scores each passage's contribution to the answer
     (a product of authority x recency x interpretation confidence);
   * the **unified math model** fuses the evidence into a single bounded
     confidence using the verified primitives (confidence product, entropy,
     BFT).
3. **Compose** a grounded answer: the retrieved text, verbatim, with citations
   and an explicit epistemic tier.

It never invents religious content and never issues a fatwa. If retrieval is
weak it says so instead of guessing.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Sequence

from core.islamic.corpus_conversation.corpus import (
    Corpus, Passage, content_tokens, tokenize)

# Epistemic tiers mirroring the repository's vocabulary.
TIER = {
    "quran": "QURAN — primary revelation",
    "hadith": "HADITH — authenticated narration (Sahih)",
    "tafsir": "TAFSIR — classical commentary",
}

# Relative authority used by the provenance engine.
AUTHORITY = {"quran": 0.99, "hadith": 0.95, "tafsir": 0.85}


@dataclass
class Citation:
    """One cited piece of evidence."""

    ref: str
    source: str
    tier: str
    text: str
    text_ar: str = ""
    confidence: float = 0.0
    retrieval_score: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Answer:
    """A grounded answer with its full audit trail."""

    question: str
    answer: str
    citations: List[Citation] = field(default_factory=list)
    confidence: float = 0.0
    epistemic_tier: str = "UNSOURCED"
    audit: Dict[str, Any] = field(default_factory=dict)
    warnings: List[str] = field(default_factory=list)
    audit_hash: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def render(self) -> str:
        """Human-readable rendering with citations."""
        lines = [f"Q: {self.question}", "", self.answer, ""]
        if self.citations:
            lines.append("Sources:")
            for c in self.citations:
                lines.append(f"  [{c.tier.split(' — ')[0]}] {c.ref} "
                             f"(conf {c.confidence:.2f})")
        lines += ["", f"Confidence: {self.confidence:.2f}  |  "
                      f"Tier: {self.epistemic_tier}"]
        for w in self.warnings:
            lines.append(f"! {w}")
        return "\n".join(lines)


class ConversationEngine:
    """Ground a question in the primary sources and audit the result."""

    def __init__(self, corpus: Optional[Corpus] = None,
                 min_score: float = 0.05) -> None:
        self.corpus = corpus or Corpus()
        self.min_score = min_score
        self._provenance = None
        self._unified = None

    # ── optional integrations with repo engines ───────────────────────────

    @property
    def provenance(self):
        """Lazily import the repository's claim-provenance engine."""
        if self._provenance is None:
            from core.products.claim_provenance.engine import (
                ClaimProvenanceEngine, Source)
            self._provenance = (ClaimProvenanceEngine(), Source)
        return self._provenance

    @property
    def unified(self):
        """Lazily import the unified math model."""
        if self._unified is None:
            from research.science.ai.unified_model import UnifiedMathModel
            self._unified = UnifiedMathModel()
        return self._unified

    # ── retrieval ─────────────────────────────────────────────────────────

    def retrieve(self, question: str, limit: int = 6,
                 sources: Optional[Sequence[str]] = None
                 ) -> List[Passage]:
        """Retrieve primary-source passages relevant to the question."""
        passages = self.corpus.search(question, limit=limit, sources=sources)
        return [p for p in passages if p.score >= self.min_score]

    # ── audit ─────────────────────────────────────────────────────────────

    def _audit(self, question: str, passages: List[Passage]
               ) -> tuple:
        """Score each passage with the provenance engine.

        Returns ``(citations, audit_dict)``.  Each passage is treated as a
        source supporting the answer; its path confidence is the product of
        authority and interpretation-confidence, exactly the weakest-link rule
        the repository's engines use.
        """
        engine, Source = self.provenance
        q_tokens = set(content_tokens(question))
        if not q_tokens:
            q_tokens = set(tokenize(question))
        citations: List[Citation] = []
        interpretation: List[float] = []

        for p in passages:
            # how cleanly does this passage address the question? measured by
            # the fraction of the question's *content* words present.
            ptok = set(tokenize(p.text) + tokenize(p.text_ar))
            overlap = len(q_tokens & ptok) / max(len(q_tokens), 1)
            # floor at 0.5: a passage that the retriever surfaced at all is
            # already topically relevant; the overlap only modulates it.
            interpretation.append(round(max(0.5, min(1.0, 0.5 + overlap)), 4))

        sources = [
            Source(
                id=p.ref,
                text=p.text or p.text_ar,
                authority=AUTHORITY.get(p.source, 0.6),
                recency_score=1.0,
                domain=p.source,
                verified=True,
            )
            for p in passages
        ]

        if not sources:
            return [], {"provenance": None}

        result = engine.score(
            claim=question,
            sources=sources,
            interpretation_confidence=interpretation,
        )

        for p, path in zip(passages, result.paths):
            citations.append(Citation(
                ref=p.ref,
                source=p.source,
                tier=TIER.get(p.source, p.source.upper()),
                text=p.text,
                text_ar=p.text_ar,
                confidence=path.path_confidence,
                retrieval_score=round(p.score, 6),
            ))

        audit = {
            "provenance": {
                "verdict": result.verdict,
                "min_confidence": result.min_confidence,
                "avg_confidence": result.avg_confidence,
                "max_confidence": result.max_confidence,
                "risk_flags": result.risk_flags,
                "audit_hash": result.audit_hash,
            }
        }
        return citations, audit

    def _fuse_confidence(self, citations: List[Citation],
                         question: str) -> tuple:
        """Fuse evidence into one bounded confidence.

        Only the two domains that actually bear on retrieval are activated
        (provenance + reasoning audit); the corpus layer contributes a breadth
        term and a reading distribution.  Parallel corroborating citations are
        aggregated by *breadth* (how many independent sources support the
        answer), not by multiplication — the product rule in this repository
        models a dependency chain, not a set of independent witnesses.
        """
        if not citations:
            return 0.0, {}

        model = self.unified
        weights = [c.confidence for c in citations]
        uni = model.evaluate({
            "weights": weights,
            "steps": weights,
            "probabilities": self._reading_distribution(weights),
            "n": len(citations),
            "faults": 0,
        }, domains=["claim_provenance", "reasoning_audit", "interpretation"])

        dr = uni.domain_results
        prov_conf = dr.get("claim_provenance", {}).get("signals", {}) \
            .get("chain_confidence", 0.0)
        audit_conf = dr.get("reasoning_audit", {}).get("signals", {}) \
            .get("chain_confidence", prov_conf)

        # strongest single citation (a dependency chain of length 1)
        best = max(weights)
        # corroboration breadth: how many independent sources clear a
        # relevance bar.  Parallel witnesses add strength, not weakness.
        agreeing = sum(1 for w in weights if w >= 0.60)
        breadth = min(1.0, agreeing / 3.0)   # 3 witnesses saturate
        # both audit stages must hold
        chain = min(prov_conf, audit_conf)

        # Relevance gate.  Two conditions must hold before we will report a
        # confident, on-topic answer:
        #
        #  1. COVERAGE — the retrieval must actually address the question's
        #     topical content words, not merely latch onto one incidental
        #     word.  A single "rates" match must not make a stock-market
        #     question look well-grounded in a religious corpus.
        #  2. STRENGTH — the best passage must clear a lexical bar.
        #
        # Without (1) the engine will happily answer an unrelated question at
        # high confidence, because *some* passage always matches *something*.
        best_retrieval = max(c.retrieval_score for c in citations)
        q_content = set(content_tokens(question)) or set(tokenize(question))
        best_cov = 0.0
        for c in citations:
            ptok = set(tokenize(c.text) + tokenize(c.text_ar))
            if q_content:
                best_cov = max(best_cov, len(q_content & ptok) / len(q_content))

        # A short, focused question should be fully covered; a longer compound
        # question needs a clear majority of its topical terms present in the
        # cited passage.  The bar rises with question length because a longer
        # question is easier to satisfy incidentally.
        need_cov = 1.0 if len(q_content) <= 2 else 0.6
        if best_cov >= need_cov:
            coverage_ok = 1.0
        elif best_cov >= need_cov * 0.5:
            coverage_ok = 0.5
        else:
            coverage_ok = 0.0

        if best_retrieval < 0.15:
            relevance = 0.0
        elif best_retrieval < 0.35:
            relevance = 0.35
        else:
            relevance = 1.0

        relevance *= coverage_ok

        # The answer is as strong as its best evidenced path, lifted by how
        # many independent witnesses agree, and capped by how relevant the
        # retrieval actually was.  We deliberately do NOT damp by
        # reading-distribution entropy: several distinct verses agreeing on a
        # theme is corroboration, not disagreement.
        evidence_strength = max(best, chain)
        fused = min(1.0, evidence_strength * (0.7 + 0.3 * breadth) * relevance)

        unified_dict = {
            "fused_score": round(fused, 6),
            "claim_provenance": round(prov_conf, 6),
            "reasoning_audit": round(audit_conf, 6),
            "breadth": round(breadth, 6),
            "best_citation": round(best, 6),
            "best_retrieval": round(best_retrieval, 6),
            "content_coverage": round(best_cov, 6),
            "coverage_ok": coverage_ok,
            "relevance_gate": relevance,
            "n_agreeing_sources": agreeing,
            "audit_hash": uni.audit_hash,
        }
        return round(fused, 4), unified_dict

    @staticmethod
    def _reading_distribution(weights: List[float]) -> List[float]:
        """Normalise confidences into a probability distribution over sources."""
        total = sum(weights) or 1.0
        return [w / total for w in weights]

    # ── composition ───────────────────────────────────────────────────────

    def _compose(self, question: str, citations: List[Citation]) -> str:
        """Build a grounded answer from the retrieved passages.

        The answer presents the sources; it does not synthesise new religious
        claims.  Each contributing passage is quoted with its citation.
        """
        if not citations:
            return ("No primary-source passage in the corpus matched this "
                    "question closely enough to answer it.")

        quran = [c for c in citations if c.source == "quran"]
        hadith = [c for c in citations if c.source == "hadith"]
        other = [c for c in citations if c.source not in ("quran", "hadith")]

        parts: List[str] = []
        if quran:
            parts.append("From the Quran:")
            for c in quran[:4]:
                quote = (c.text or c.text_ar).strip()
                parts.append(f'  • "{quote}" — {c.ref}')
        if hadith:
            parts.append("From authentic hadith:")
            for c in hadith[:3]:
                quote = (c.text or c.text_ar).strip()
                parts.append(f'  • "{quote}" — {c.ref}')
        if other:
            parts.append("From tafsir / commentary:")
            for c in other[:3]:
                quote = (c.text or c.text_ar).strip()
                parts.append(f'  • "{quote}" — {c.ref}')
        return "\n".join(parts)

    # ── public API ────────────────────────────────────────────────────────

    def ask(self, question: str, limit: int = 6,
            sources: Optional[Sequence[str]] = None) -> Answer:
        """Answer a question grounded in the primary sources, with an audit."""
        if not question.strip():
            raise ValueError("question cannot be empty")

        passages = self.retrieve(question, limit=limit, sources=sources)

        # De-duplicate identical texts (the corpus contains repeated passages).
        seen_text: set = set()
        unique: List[Passage] = []
        for p in passages:
            key = (p.text or p.text_ar)[:200]
            if key in seen_text:
                continue
            seen_text.add(key)
            unique.append(p)
        passages = unique

        citations, audit = self._audit(question, passages)
        fused, unified_dict = self._fuse_confidence(citations, question)
        answer_text = self._compose(question, citations)

        warnings: List[str] = []
        if not citations:
            warnings.append(
                "No supporting primary source found; answer withheld as "
                "UNSOURCED.")
        else:
            gate = unified_dict.get("relevance_gate", 1.0)
            if gate == 0.0:
                warnings.append(
                    "Retrieval found no strong lexical match; confidence "
                    "suppressed to zero. Treat the passages below as "
                    "exploratory, not as an answer.")
            elif gate < 1.0:
                warnings.append(
                    "Weak lexical match to the corpus; confidence reduced "
                    "accordingly.")
            if any(c.source == "tafsir" for c in citations):
                warnings.append(
                    "Includes classical commentary; commentary is "
                    "interpretation, not primary text.")

        audit["unified"] = unified_dict
        audit_hash = hashlib.sha256(
            json.dumps({"q": question, "c": [c.ref for c in citations]},
                       sort_keys=True).encode()).hexdigest()

        # Tier reflects what we are actually willing to stand behind.  If the
        # relevance gate withheld confidence (0.0) the evidence is exploratory
        # only, so the answer is reported as UNSOURCED even though passages
        # were mechanically retrieved.
        gate = unified_dict.get("relevance_gate", 1.0)
        has_q = any(c.source == "quran" for c in citations)
        has_h = any(c.source == "hadith" for c in citations)
        if gate <= 0.0 or not citations:
            tier = "UNSOURCED"
        elif has_q and has_h:
            tier = "PRIMARY (Quran + hadith)"
        elif has_q:
            tier = "QURAN"
        elif has_h:
            tier = "HADITH"
        else:
            tier = "COMMENTARY"

        return Answer(
            question=question,
            answer=answer_text,
            citations=citations,
            confidence=fused,
            epistemic_tier=tier,
            audit=audit,
            warnings=warnings,
            audit_hash=audit_hash,
        )