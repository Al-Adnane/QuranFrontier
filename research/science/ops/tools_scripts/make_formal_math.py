#!/usr/bin/env python3
import json
from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

BASE=Path(str(Path(__file__).resolve().parents[1]))
OUT=BASE/'output'/'pdfs_math_formal'
OUT.mkdir(parents=True, exist_ok=True)

styles=getSampleStyleSheet()
title=ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18)
body=ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, leading=14)

def make_surah2():
    path=OUT/'surah_002_math_framework.pdf'
    doc=SimpleDocTemplate(str(path), pagesize=LETTER)
    story=[]
    story.append(Paragraph('Surah 2 Al-Baqarah – Formal Mathematical Framework F_2', title))
    story.append(Spacer(1,12))
    txt="""
    Let Ω_2 = {a_1,…,a_286} be the ayah set.<br/>
    L1 Measure space:<br/>
    &nbsp;&nbsp;μ^w(a_i)=w_i ,  μ^l(a_i)=l_i<br/>
    &nbsp;&nbsp;p_i^w = w_i / W_2 ,  p_i^l = l_i / L_2<br/>
    &nbsp;&nbsp;H^w = -∑ p_i^w ln p_i^w ,  H^l = -∑ p_i^l ln p_i^l<br/>
    <br/>
    L2 Vocabulary:<br/>
    &nbsp;&nbsp;T_2 = 2285 ,  V_2 = 2285<br/>
    &nbsp;&nbsp;TTR_2 = V_2 / T_2<br/>
    &nbsp;&nbsp;H^T = -∑ f_j ln f_j / T_2<br/>
    &nbsp;&nbsp;ln f_j = a - γ ln r_j<br/>
    <br/>
    L3 Letters:<br/>
    &nbsp;&nbsp;π_c = N_c / L_2 ,  c∈SIGMA28<br/>
    &nbsp;&nbsp;H^C = -∑ π_c ln π_c<br/>
    <br/>
    L4 Sequence:<br/>
    &nbsp;&nbsp;w = (w_1,…,w_286),  μ_w = 21.45 , σ_w = 14.19<br/>
    &nbsp;&nbsp;P_k = |∑ (w_i-μ_w) e^{-2π i k i /n}|^2 / n<br/>
    <br/>
    L5 Graph:<br/>
    &nbsp;&nbsp;G_2 = (V,E),  ρ_2 = 399.75<br/>
    <br/>
    L6 Abjad:<br/>
    &nbsp;&nbsp;A_2 = ∑_{c∈text} α(c) = 1 824 913<br/>
    <br/>
    L7 Position:<br/>
    &nbsp;&nbsp;share^aya = 286/6236 = 0.04586<br/>
    &nbsp;&nbsp;rank_words = 1<br/>
    <br/>
    L8 Multidimensional:<br/>
    &nbsp;&nbsp;Q_2(a)=|{qiraat variants}| ,  T_2(a)=|{tafsir entries}| ,  S_2(a)=asbab theme<br/>
    """
    story.append(Paragraph(txt, body))
    doc.build(story)
    print('done',path)

make_surah2()
