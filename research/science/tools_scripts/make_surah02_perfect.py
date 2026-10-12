#!/usr/bin/env python3
import json
from pathlib import Path
from collections import defaultdict
from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

BASE = Path(str(Path(__file__).resolve().parents[1]))
OUT_DIR = BASE/'output'/'pdfs_verse_perfect'
OUT_DIR.mkdir(parents=True, exist_ok=True)

verses = json.loads((BASE/'corpus'/'normalized_quran_searchable.json').read_text(encoding='utf-8'))['verses']
verses_by_surah = defaultdict(list)
for v in verses:
    verses_by_surah[v['surah_number']].append(v)

# Qiraat
qfiles=[BASE/'corpus'/'qiraat_variants_1_28.json',BASE/'corpus'/'qiraat_variants_29_57.json',BASE/'corpus'/'qiraat_variants_58_114.json']
qdata=defaultdict(dict)
for fp in qfiles:
    d=json.loads(fp.read_text(encoding='utf-8'))
    for vk,v in d.get('variants',{}).items():
        s,a=map(int,vk.split(':'))
        qdata[s][a]=v

# Asbab
asbab_map=defaultdict(dict)
asbab_raw=json.loads((BASE/'corpus'/'asbab_corpus.json').read_text(encoding='utf-8'))['entries']
for k,v in asbab_raw.items():
    try:
        s,a=map(int,k.split(':'))
    except: continue
    asbab_map[s][a]=v

# Tafsir
tafsir=json.loads((BASE/'corpus'/'normalized_tafsir.json').read_text(encoding='utf-8')).get('tafsirs',[])
tafsir_counts=defaultdict(lambda: defaultdict(int))
for t in tafsir:
    s=t.get('surah'); a=t.get('verse')
    if s and a:
        tafsir_counts[s][a]+=1

from math_framework.quran.alphabet import ABJAD_VALUES, normalize_to_alphabet
def abjad_sum(text):
    return sum(ABJAD_VALUES.get(ch,0) for ch in normalize_to_alphabet(text))

styles=getSampleStyleSheet()
title_style=ParagraphStyle('Title', parent=styles['Heading1'], fontSize=20, spaceAfter=12)
sub_style=ParagraphStyle('Sub', parent=styles['Normal'], fontSize=10, leading=12)

def make_surah02():
    s=2
    vs=verses_by_surah[s]
    path=OUT_DIR/'surah_002_perfect.pdf'
    doc=SimpleDocTemplate(str(path), pagesize=LETTER)
    story=[]
    story.append(Paragraph(f"Surah 2 Al-Baqarah – Per-Verse Mathematical Framework", title_style))
    story.append(Spacer(1,12))
    story.append(Paragraph("F_{2,a} = ( w(a), l(a), A(a), Q(a), T(a), S(a) )  for a = 1..286", sub_style))
    story.append(Spacer(1,12))
    # summary
    data=[['Ay','w(a)','l(a)','A(a)','|Q(a)|','|T(a)|','S_theme']]
    for v in vs:
        a=v['ayah_number']
        txt=v['text_ar_searchable']
        w=len(txt.split())
        l=sum(1 for c in txt if c.isalpha())
        A=abjad_sum(txt)
        qcnt=len(qdata.get(s,{}).get(a,{}).get('variants',{}))
        tcnt=tafsir_counts[s][a]
        theme=asbab_map.get(s,{}).get(a,{}).get('theme','')
        if len(theme)>28:
            theme=theme[:25]+'...'
        data.append([str(a),str(w),str(l),str(A),str(qcnt),str(tcnt),theme])
    # split into chunks of 50 rows
    chunk_size=48
    for i in range(0,len(data),chunk_size):
        chunk=data[i:i+chunk_size+1]
        tbl=Table(chunk, colWidths=[25,40,45,60,45,45,180], repeatRows=1)
        tbl.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#2c3e50')),
            ('TEXTCOLOR',(0,0),(-1,0),colors.white),
            ('ALIGN',(0,0),(-1,-1),'CENTER'),
            ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(-1,-1),8),
            ('GRID',(0,0),(-1,-1),0.25,colors.grey),
        ]))
        story.append(tbl)
        story.append(PageBreak())
    doc.build(story)
    print('done',path)

make_surah02()
