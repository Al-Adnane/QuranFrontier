# CQRF Agentic State Engine

Asynchronous multi-agent graph with a hard **Epistemic Critic**.

## Hierarchy

L1 ≻ L2 ≻ L3 ≫ L4–20 · L0 = humility/silence

## Answers to design challenges

1. **Neuro-symbolic bridge**  
   L18 (and similar) attach numeric `payload` (e.g. Betti placeholders).  
   Natural-language `content` is descriptive only.  
   A future `SymbolicTranslator` may map tensors → labeled index facts;  
   it must **not** map tensors → aḥkām. Hallucinated meaning is blocked by the Critic.

2. **Contradiction detection**  
   v1 uses rule-based policy (ruling markers, auxiliary-without-primary).  
   Z3/FOL is optional later: only after L2 citations are compiled to *explicit*  
   classical propositions with human-verified predicates — never raw LLM strings alone.

3. **Epistemic humility**  
   `ClaimStatus.HUMILITY_SILENCE` + `SilenceReport` (L0).  
   When auxiliaries fire without L1–L3 grounding, the system **refuses** a ruling  
   and states that transmitted tradition is silent/insufficient for binding conclusions.

## Run

```python
import asyncio
from cqrf.agents import run_query

state = asyncio.run(run_query("letter counts and tafsir for 2:2", ["2:2"]))
print(state.final_status, state.critic_feedback)
```
