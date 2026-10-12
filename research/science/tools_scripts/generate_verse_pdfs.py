#!/usr/bin/env python3
import json
from pathlib import Path
from collections import defaultdict
from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

BASE = Path(str(Path(__file__).resolve().parents[1]))
OUT_DIR = BASE/'output'/'pdfs_verse'
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Load data
verses = json.loads((BASE/'corpus'/'normalized_quran_searchable.json').read_text(encoding='utf-8'))['verses']
verses_by_surah = defaultdict(list)
for v in verses:
    verses_by_surah[v['surah_number']].append(v)

# Qiraat variants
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

# Tafsir counts
tafsir=json.loads((BASE/'corpus'/'normalized_tafsir.json').read_text(encoding='utf-8')).get('tafsirs',[])
tafsir_counts=defaultdict(lambda: defaultdict(int))
for t in tafsir:
    s=t.get('surah'); a=t.get('verse')
    if s and a:
        tafsir_counts[s][a]+=1

# Abjad
from math_framework.quran.alphabet import ABJAD_VALUES, normalize_to_alphabet
def abjad_sum(text):
    s=0
    for ch in normalize_to_alphabet(text):
        s+=ABJAD_VALUES.get(ch,0)
    return s

styles=getSampleStyleSheet()
title_style=styles['Heading1']
head_style=styles['Heading2']

def make_surah_pdf(surah_num):
    vs=verses_by_surah.get(surah_num,[])
    if not vs: return
    name_en=vs[0]['surah_name_en']
    name_ar=vs[0]['surah_name_ar']
    path=OUT_DIR/f'surah_{surah_num:03d}_verse.pdf'
    doc=SimpleDocTemplate(str(path), pagesize=LETTER)
    story=[]
    story.append(Paragraph(f"Surah {surah_num} – {name_en} {name_ar}", title_style))
    story.append(Spacer(1,12))
    data=[['Ay', 'Words','Letters','Abjad','Qiraat Var','Tafsir #','Asbab Theme']]
    for v in vs:
        a=v['ayah_number']
        txt=v['text_ar_searchable']
        wc=len(txt.split())
        lc=sum(1 for c in txt if c.isalpha())
        ab=abjad_sum(txt)
        qcnt=len(qdata.get(surah_num,{}).get(a,{}).get('variants',{}))
        tcnt=tafsir_counts[surah_num][a]
        asb=asbab_map.get(surah_num,{}).get(a,{})
        theme=asb.get('theme','')
        # truncate theme
        if len(theme)>30:
            theme=theme[:27]+'...'
        data.append([str(a), str(wc), str(lc), str(ab), str(qcnt), str(tcnt), theme])
    # Build table in chunks to avoid huge size
    table=Table(data, colWidths=[30,50,60,60,60,60,150])
    table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.grey),
        ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
        ('FONTSIZE',(0,0),(-1,-1),8),
        ('GRID',(0,0),(-1,-1),0.25,colors.black),
    ]))
    story.append(table)
    doc.build(story)

for s in range(1,115):
    make_surah_pdf(s)

print('Verse PDFs done')
