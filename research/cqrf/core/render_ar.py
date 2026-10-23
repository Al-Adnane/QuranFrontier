"""The verse record as an Arabic-first, right-to-left page, and as Arabic plain text.

Order follows the record: the text, then the transmitted tradition, then the sciences of
the verse. Everything shown is a citation or a labelled computation; a section with nothing
in the stores says so rather than disappearing. The page is self-contained (no external
assets) and works in light and dark mode.
"""
from __future__ import annotations

import html
from typing import Any, Dict, List

from research.cqrf.core import arabic as AR

_CSS = """
:root{--bg:#fbfaf7;--fg:#1d1b16;--muted:#6b6457;--line:#e4dfd3;--accent:#0f5c4d;--card:#fff}
@media (prefers-color-scheme:dark){:root{--bg:#14130f;--fg:#ece7da;--muted:#a59d8c;
 --line:#2e2b24;--accent:#6cc4ae;--card:#1c1a15}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);
 font-family:"Amiri","Noto Naskh Arabic","Geeza Pro","Traditional Arabic",serif;line-height:1.9}
main{max-width:860px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:1.15rem;color:var(--muted);font-weight:normal;margin:0 0 8px}
.ayah{font-size:2rem;line-height:2.4;padding:16px 0;border-bottom:1px solid var(--line)}
h2{font-size:1.25rem;color:var(--accent);margin:32px 0 8px}
section{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:12px 0}
.k{color:var(--muted);font-size:.9rem}.en{direction:ltr;text-align:left;color:var(--muted);font-size:.85rem;font-family:system-ui,sans-serif}
table{width:100%;border-collapse:collapse}td,th{padding:4px 6px;border-bottom:1px solid var(--line);text-align:right;vertical-align:top}
details summary{cursor:pointer;color:var(--accent)}.disc{font-size:.85rem;color:var(--muted);margin-top:24px}
.tag{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:0 10px;margin:2px;font-size:.9rem}
"""


def _e(x: Any) -> str:
    return html.escape("" if x is None else str(x))


def _tradition(rec: Dict[str, Any]) -> List[str]:
    t = rec["2_tradition"]
    out = []
    works = [(k, v) for k, v in t["local"].items()] + [(k, v) for k, v in t["tafsirApp"].items()]
    works += [(k, v) for k, v in t["tafsirAppJson"].items() if v.get("status") == "present"]
    if not works:
        return ["<p>لا نص تفسير محفوظ لهذه الآية.</p>"]
    for k, v in works:
        name = AR.WORK_AR.get(k) or v.get("work") or k
        body = v.get("text")
        loc = v.get("locator")
        page = f" · ص {v['printedPage']}" if v.get("printedPage") else ""
        head = f"{_e(name)} <span class='k'>— {_e(v.get('author'))}{_e(page)} · {v.get('chars') or 0} حرفاً</span>"
        if loc:
            head += f" <a href='{_e(loc)}' class='k'>المصدر</a>"
        out.append(f"<details><summary>{head}</summary><p>{_e(body)}</p></details>"
                   if body else f"<p>{head}</p>")
    return out


def _qiraat(d: Dict[str, Any]) -> str:
    rows = [f"<tr><td>{_e(q.get('word'))}</td><td>{_e(q.get('readers'))}</td><td>{_e(q.get('reading'))}</td></tr>"
            for q in (d.get("qiraatDiverging") or []) if isinstance(q, dict)]
    taw = d["tawjih"]
    notes = "".join(f"<p><b>توجيه (الكلمة {n['word']}):</b> {_e(n['tawjih'])}</p>" for n in taw["notes"])
    if taw.get("kirmani"):
        notes += f"<details><summary>مفاتيح الأغاني للكرماني</summary><p>{_e(taw['kirmani']['text'])}</p></details>"
    status = AR.label(taw["status"])
    table = f"<table><tr><th>الكلمة</th><th>القراء</th><th>القراءة</th></tr>{''.join(rows)}</table>" if rows else ""
    return f"<p class='k'>{_e(status)}</p>{table}{notes}"


def render_html(rec: Dict[str, Any]) -> str:
    d = rec["3_disciplines"]
    t = rec["1_text"]
    fs = d["fawasil"]
    totals = fs["surahCounting"]["statedTotals"]
    fawasil = ("<table>" + "".join(f"<tr><td>{_e(AR.SCHOOL_AR[k])}</td><td>{v}</td></tr>"
                                    for k, v in totals.items()) + "</table>"
               f"<p>الفاصلة: <b>{_e(fs['verse']['word'])}</b> · حرف الروي: <b>{_e(fs['verse']['letter'])}</b> "
               f"<span class='k'>(محسوب من النص)</span></p>"
               + ("".join(f"<p>موضع خلاف: {{{_e(x['quote'])}}} — عدّه: "
                          f"{'، '.join(AR.SCHOOL_AR[s] for s in x['countedBy'])}</p>"
                          for x in fs["disputedHere"]))
               + f"<p class='k'>المصدر: {_e(fs['source'])} لأبي عمرو الداني</p>")
    wm = d.get("waqfMarks", {}).get("marks", [])
    marks_html = "".join(f"<span class='tag'>{_e(m['afterWord'])} {_e(m['sign'])} — {_e(m['ar'])}</span>"
                         for m in wm)
    marks_html = (f"<p><b>علامات الوقف في المصحف:</b></p>{marks_html}" if wm else "")
    waqf = "".join(f"<span class='tag'>{_e(p['position'])} — {_e(AR.label(p['polarity']))}"
                   f"{'' if p['tier']=='unspecified' else ' · ' + _e(p['tier'])}</span>"
                   for p in d["waqf"]) or "<p class='k'>لا موضع وقف منصوص في المصادر المحفوظة.</p>"
    muta = d["mutashabihLafzi"]
    mut = "".join(f"<p>{_e(p['b'] if p['a']==rec['verseKey'] else p['a'])} — "
                  f"{'، '.join(sorted({AR.MUTASHABIH_TYPE_AR.get(x['type'], x['type']) for x in p['differences']}))}"
                  f" <span class='k'>(نسبة التشابه {p['ratio']})</span></p>" for p in muta["pairs"])
    if muta["repeatedIn"]:
        mut += f"<p>تتكرر بلفظها في: {_e('، '.join(muta['repeatedIn']))}</p>"
    mut = (mut or "<p class='k'>لا آية تشابهها لفظاً.</p>") + \
        "<p class='k'>مقارنة محسوبة؛ وأما علة الاختلاف فتُطلب من كتب المتشابه.</p>"
    sig = "".join(f"<span class='tag'>{_e(AR.SIGNAL_AR.get(x['signal'], x['signal']))}"
                  f"{' · ' + _e(x.get('wordText')) if x.get('wordText') else ''}"
                  f"{' · ' + _e(x.get('formula')) if x.get('formula') else ''}</span>"
                  for x in d["usulFormSignals"]["signals"]) or "<p class='k'>لا صيغة.</p>"
    sig += "<p class='k'>صيغ لفظية فقط: الحكم (وجوب أو ندب، عموم أو خصوص) اجتهاد له مذهب ودليل.</p>"
    lex = []
    for slug, block in d["lexicons"].items():
        if block.get("status") == "not_fetched":
            continue
        hw = [f"{_e(r)}→{_e(e.get('headword'))}" for r, e in block["roots"].items() if e.get("headword")]
        if hw:
            lex.append(f"<p><b>{_e(AR.WORK_AR.get(slug, slug))}:</b> {' · '.join(hw)}</p>")
    numbers = t.get("numbers") or {}
    return f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>الآية {_e(rec['verseKey'])}</title><style>{_CSS}</style></head><body><main>
<h1>الآية {_e(rec['verseKey'])} <span class="k">· رواية حفص عن عاصم</span></h1>
<div class="ayah">{_e(t['textUthmani'])}</div>
<p class="k">{numbers.get('words', '')} كلمة · {numbers.get('lettersSigma28', '')} حرفاً (الألف الخنجرية معدودة)</p>
<h2>{AR.LAYER_AR['2_tradition']}</h2>{''.join(_tradition(rec))}
<h2>{AR.LAYER_AR['qiraat']} وتوجيهها</h2><section>{_qiraat(d)}</section>
<h2>{AR.LAYER_AR['fawasil']}</h2><section>{fawasil}</section>
<h2>{AR.LAYER_AR['waqf']}</h2><section>{marks_html}{waqf}<p class="k">علامات الوقف من المصحف المطبوع ومعناها من معجم علوم القرآن للجرمي (١/١٩٤). أما أنواع الوقف عند الداني (التام والكافي والحسن) فلا تُنسب إلا عن كتاب وقف.</p></section>
<h2>{AR.LAYER_AR['mutashabihLafzi']}</h2><section>{mut}</section>
<h2>{AR.LAYER_AR['usulFormSignals']}</h2><section>{sig}</section>
<h2>{AR.LAYER_AR['lexiconHeadwords']}</h2><section>{''.join(lex) or "<p class='k'>لا مدخل.</p>"}</section>
<p class="disc">{_e(AR.DISCLAIMER_AR)}</p>
<p class="disc en">{_e(rec['disclaimer'])}</p>
</main></body></html>"""


def render_text(rec: Dict[str, Any]) -> str:
    """A compact Arabic summary for the terminal."""
    d = rec["3_disciplines"]
    t2 = rec["2_tradition"]
    n_works = len(t2["local"]) + len(t2["tafsirApp"]) + sum(
        1 for v in t2["tafsirAppJson"].values() if v.get("status") == "present")
    lines = [f"الآية {rec['verseKey']}", rec["1_text"]["textUthmani"], "",
             f"• {AR.LAYER_AR['2_tradition']}: {n_works} كتاباً",
             f"• {AR.LAYER_AR['tawjih']}: {AR.label(d['tawjih']['status'])}",
             f"• الفاصلة: {d['fawasil']['verse']['word']} (حرف الروي {d['fawasil']['verse']['letter']})",
             f"• {AR.LAYER_AR['waqf']}: {len(d['waqf'])}",
             f"• {AR.LAYER_AR['mutashabihLafzi']}: {len(d['mutashabihLafzi']['pairs'])} آية",
             f"• {AR.LAYER_AR['usulFormSignals']}: "
             + ("، ".join(sorted({AR.SIGNAL_AR.get(x['signal'], x['signal'])
                                  for x in d['usulFormSignals']['signals']})) or "لا شيء"),
             "", AR.DISCLAIMER_AR]
    return "\n".join(lines)
