#!/usr/bin/env python3
import json
from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

BASE=Path(str(Path(__file__).resolve().parents[1]))
OUT=BASE/'output'/'pdfs_real_math_all'
OUT.mkdir(parents=True, exist_ok=True)

styles=getSampleStyleSheet()
title=ParagraphStyle('Title', parent=styles['Heading1'], fontSize=16)
body=ParagraphStyle('Body', parent=styles['Normal'], fontSize=9, leading=13)

def fmt(v, nd=4):
    if v is None:
        return '—'
    try:
        return f"{float(v):.{nd}f}"
    except:
        return str(v)

def make_surah(s):
    fp=BASE/'output'/f'surah_{s:03d}.json'
    if not fp.exists():
        return
    d=json.loads(fp.read_text(encoding='utf-8'))
    name_en=d.get('name_en','')
    measure=d.get('measure',{})
    vocab=d.get('vocabulary',{})
    letters=d.get('letters',{})
    seq=d.get('sequence',{})
    graph=d.get('graph',{})
    abjad=d.get('abjad',{})
    pos=d.get('position',{})
    multi=d.get('multidimensional',{})
    path=OUT/f'surah_{s:03d}_real_math.pdf'
    doc=SimpleDocTemplate(str(path), pagesize=LETTER)
    story=[]
    story.append(Paragraph(f'Surah {s} {name_en} – Real Mathematical Framework', title))
    story.append(Spacer(1,12))
    txt=f"""
    F_{s} = (L1, L2, L3, L4, L5, L6, L7, L8)<br/>
    Ω_{s} = {{a_1,…,a_{d['ayah_count']}}}<br/>
    L1: W_{s}={measure.get('word_total')}, L_{s}={measure.get('letter_total')}<br/>
    H^w_nats={fmt(measure.get('word_entropy_nats'))}, H^w_norm={fmt(measure.get('word_entropy_normalized'))}<br/>
    H^l_nats={fmt(measure.get('letter_entropy_nats'))}, H^l_norm={fmt(measure.get('letter_entropy_normalized'))}<br/>
    L2: T_{s}={vocab.get('token_count')}, V_{s}={vocab.get('type_count')}, γ_{s}={fmt(vocab.get('zipf_exponent'))}<br/>
    L3: H^C_norm={fmt(letters.get('entropy_normalized'))}<br/>
    L4: μ_w={fmt(seq.get('mean'),2)}, σ_w={fmt(seq.get('std'),2)}, CV={fmt(seq.get('cv'))}<br/>
    L5: ρ_{s}={fmt(graph.get('spectral_radius'))}<br/>
    L6: A_{s}={abjad.get('text_abjad')}<br/>
    L7: share^aya={fmt(pos.get('ayah_share'),6)}, rank_words={pos.get('rank_by_words')}<br/>
    L8: qiraat_vars={multi.get('qiraat_variants_available')}, qiraat_H={fmt(multi.get('qiraat_ayah_entropy_mean'))}, asbab={multi.get('asbab_label')}<br/>
    <br/>
    Emergent protocol:<br/>
    Î = [H(m)+H(Δx)-H(m,Δx)]/min(d,d_out)<br/>
    Î_coupling > θ_I  [classical mutual-information gate; CHSH > 2 is impossible classically]<br/>
    """
    story.append(Paragraph(txt, body))
    doc.build(story)

for s in range(1,115):
    make_surah(s)
print('All done')
