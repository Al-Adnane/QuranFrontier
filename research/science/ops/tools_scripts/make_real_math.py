#!/usr/bin/env python3
from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

BASE=Path(str(Path(__file__).resolve().parents[1]))
OUT=BASE/'output'/'pdfs_math_real'
OUT.mkdir(parents=True, exist_ok=True)

styles=getSampleStyleSheet()
title=ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18)
body=ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, leading=14)

path=OUT/'emergent_protocol_math.pdf'
doc=SimpleDocTemplate(str(path), pagesize=LETTER)
story=[]
story.append(Paragraph('Emergent Protocol, CHSH Coupling and Lifecycle – Real Math', title))
story.append(Spacer(1,12))
txt="""
Definition 5.1 Emergent protocol. Substrates share message space R^d with no imposed schema.<br/>
Encoding E updates by<br/>
E ← E - η ∇_E Î<br/>
where normalised mutual information<br/>
Î = [ H(m) + H(Δx) - H(m, Δx) ] / min(d, d_out) , (4)<br/>
and compositionality c = |∪_j D_j| / d → 1 marks convergence to a code.<br/>
<br/>
Definition 5.2 Mutual-information coupling gate. Substrates are coupled when normalised mutual information exceeds a threshold θ_I:<br/>
Î = [ H(m) + H(Δx) - H(m, Δx) ] / min(d, d_out) > θ_I , (5)<br/>
with fidelity decay F = F0 e^{-γ(t - t0)} triggering re-coupling below θ_F.<br/>
Note: an earlier version of this document used S_CHSH > 2 as the coupling criterion. That condition is impossible for any classical joint distribution (CHSH ≤ 2 always holds classically) and has been replaced by the mutual-information criterion above.<br/>
<br/>
Definition 5.3 Lifecycle. Health assignment is graded over heartbeat metric sets; a failing component is quarantined while its live work moves elsewhere; and each input character gets compute time in proportion to how informative it is.<br/>
<br/>
These definitions are now integrated into the Quran seven-layer + L8 framework as formal constraints on the emergent protocol between text, qiraat, tafsir and asbab substrates.
"""
story.append(Paragraph(txt, body))
doc.build(story)
print('done')
