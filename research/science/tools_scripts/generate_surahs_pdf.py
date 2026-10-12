#!/usr/bin/env python3
import json
from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT

BASE = Path(str(Path(__file__).resolve().parents[1]))
OUT_DIR = BASE/'output'/'pdfs'
OUT_DIR.mkdir(parents=True, exist_ok=True)

styles = getSampleStyleSheet()
title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, spaceAfter=12)
heading_style = ParagraphStyle('Heading', parent=styles['Heading2'], fontSize=14, spaceAfter=6)
body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=10, leading=12)

def fmt(v):
    if v is None:
        return '—'
    if isinstance(v, float):
        return f"{v:.4f}"
    return str(v)

def make_pdf(surah_num, data):
    path = OUT_DIR / f'surah_{surah_num:03d}.pdf'
    doc = SimpleDocTemplate(str(path), pagesize=LETTER)
    story = []
    name_en = data.get('name_en','')
    name_ar = data.get('name_ar','')
    story.append(Paragraph(f"Surah {surah_num} – {name_en} {name_ar}", title_style))
    story.append(Spacer(1,12))
    # Metadata
    meta = f"""
    Revelation place: {data.get('revelation_place','')}<br/>
    Revelation order: {data.get('revelation_order','')}<br/>
    Ayah count: {data.get('ayah_count','')}<br/>
    Themes: {', '.join(data.get('themes',[]))}
    """
    story.append(Paragraph(meta, body_style))
    story.append(Spacer(1,12))
    # Layers
    layers = [
        ('L1 Measure', data.get('measure',{})),
        ('L2 Vocabulary', data.get('vocabulary',{})),
        ('L3 Letters', data.get('letters',{})),
        ('L4 Sequence', data.get('sequence',{})),
        ('L5 Graph', data.get('graph',{})),
        ('L6 Abjad', data.get('abjad',{})),
        ('L7 Position', data.get('position',{})),
        ('L8 Multidimensional', data.get('multidimensional',{})),
    ]
    for title, obj in layers:
        story.append(Paragraph(title, heading_style))
        if isinstance(obj, dict):
            lines = []
            for k,v in obj.items():
                if isinstance(v, (dict,list)):
                    v = json.dumps(v, ensure_ascii=False)[:200]
                lines.append(f"<b>{k}:</b> {fmt(v)}")
            story.append(Paragraph('<br/>'.join(lines), body_style))
        story.append(Spacer(1,6))
    doc.build(story)

for s in range(1,115):
    fp = BASE/'output'/f'surah_{s:03d}.json'
    if not fp.exists():
        continue
    data = json.loads(fp.read_text(encoding='utf-8'))
    make_pdf(s, data)

print('PDFs generated')
