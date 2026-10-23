"""The agentic layer: specialist agents over retrieved evidence, with refusals as output.

Design constraint that shapes everything here: an agent may not generate tafsīr. It gathers
retrieved text, applies classical rules mechanically, and refuses where a rule forbids a
conclusion. `epistemic` holds the rules, `tools` the retrieval, `council` the specialists,
`pipeline` the ordered state machine the tradition itself prescribes.
"""
from .epistemic import (Dalalah, Evidence, Position, Purpose, Synthesis, Thubut,
                        Violation, weigh)
from .pipeline import reason

__all__ = ["Dalalah", "Evidence", "Position", "Purpose", "Synthesis", "Thubut",
           "Violation", "weigh", "reason"]
