"""Epistemic Critic — hard gate enforcing L1 ≻ L2 ≻ L3 ≫ L4–20."""

from __future__ import annotations

from .state import (
    AgenticState,
    ClaimStatus,
    EpistemicLevel,
    EvidenceKind,
    SilenceReport,
)


class EpistemicCritic:
    """
    Neuro-symbolic *policy* layer (rules), not a free-form LLM judge.

    Rules:
      1. Auxiliary claims (L4+) without any L1–L3 grounding → REJECT or HUMILITY
      2. Content that claims to derive aḥkām → REJECT
      3. If plan required theology but L1–L2 silent → HUMILITY_SILENCE (L0)
      4. Metrics alone never validate a religious conclusion
    """

    RULING_MARKERS = (
        "derived ruling", "fatwa", "hukm", "wajib", "haram", "obligatory ruling",
        "binding legal", "you must pray", "auto-generated ruling",
    )

    def evaluate(self, state: AgenticState) -> tuple[ClaimStatus, str]:
        if not state.gathered_evidence:
            return ClaimStatus.REJECTED, "No evidence gathered."

        # Hard ban on ruling language anywhere
        for e in state.gathered_evidence:
            low = e.content.lower()
            for m in self.RULING_MARKERS:
                if m in low:
                    return ClaimStatus.REJECTED, (
                        f"Epistemic Violation: evidence {e.source_id} contains ruling language ({m!r}). "
                        "CQRF agents must not issue aḥkām."
                    )

        primary = state.primary_evidence()
        auxiliary = state.auxiliary_evidence()

        # Auxiliary-only computational narrative without grounding
        if auxiliary and not primary:
            # Humility path rather than fake validation
            state.silence = SilenceReport(
                computational_suggestion=state.current_synthesis or "auxiliary signals only",
            )
            return ClaimStatus.HUMILITY_SILENCE, (
                "HUMILITY (L0): Auxiliary models (L4–20) produced signals without L1–L3 grounding. "
                "No theological ruling or binding interpretation may be issued."
            )

        # Synthesis that elevates metrics to meaning
        synth = (state.current_synthesis or "").lower()
        if any(x in synth for x in ("therefore the ruling", "abjad proves", "miracle score implies")):
            return ClaimStatus.REJECTED, "Synthesis attempts to derive religious conclusions from metrics."

        # Validated only as *research index output*, not as fatwa
        return ClaimStatus.VALIDATED, (
            "Synthesis conforms to isolation rule: primary grounding present; "
            "auxiliaries remain descriptive. NOT a religious ruling."
        )
