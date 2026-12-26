#!/usr/bin/env python3
"""Build the INTERACTIVE Ayah Pattern demo — a single self-contained HTML file.

This is the alive version of the static rosette prototypes: pick one of the 13
real verses (or type/paste any Arabic) and the rosette derives and draws itself
live in the browser, with the certificate updating as you type.

Honesty is preserved, not weakened:
  * The derivation rules are IMPORTED from render_prototypes.py (which imports
    the product's own fold rule and the repo's verified normalizer), so the live
    numbers are computed by the exact same Python code that produced the 39
    static SVGs. The JS in the page is a port of those rules, and an automated
    node cross-check verifies JS == Python for all 13 preset verses.
  * Verse text is read from seed_packets.json + parables_catalogue.json + the
    Basmala — the same real sources as the static renderer. Nothing invented.
  * The certificate and footer state the one substitution: layer count is derived
    from word length because the verified word corpus (complete_word_corpus.json)
    is not present in this workspace, so the root dimension is unavailable.

Output: deliverable/landing_pages/site/interactive-rosette.html
Usage:  python3.14 deliverable/landing_pages/build_interactive_demo.py
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import render_prototypes as rp  # same rules as the static renderer

OUT = os.path.join(HERE, "site", "interactive-rosette.html")

# The page template. Raw string so JS regex escapes (\u064B, \s, \p{M}) survive
# verbatim. The single placeholder __VERSE_DATA__ is replaced with real JSON.
TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ayah Pattern — Live Geometric Derivation</title>
<style>
  :root{
    --bg:#0a0f18; --bg2:#0d1b2a; --panel:#101a29; --line:#1d2b3f;
    --gold:#D4AF37; --gold-dim:#9fb3c8; --ink:#e8eef6; --muted:#8fa3b8;
  }
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{height:100%}
  body{
    font-family:Georgia,'Times New Roman',serif;
    background:radial-gradient(1200px 700px at 50% -10%,#12233a 0%,var(--bg) 60%);
    color:var(--ink); line-height:1.55; min-height:100%;
  }
  .ar{font-family:'Traditional Arabic','Amiri','Scheherazade New',serif}
  header{padding:34px 20px 10px;text-align:center}
  .eyebrow{letter-spacing:.42em;font-size:.72rem;color:var(--gold);text-transform:uppercase}
  h1{font-size:2rem;font-weight:400;margin:.35rem 0 .2rem;letter-spacing:.02em}
  .sub{color:var(--muted);font-size:.98rem;max-width:640px;margin:0 auto}
  .layout{
    display:grid;grid-template-columns:380px 1fr;gap:26px;
    max-width:1180px;margin:26px auto;padding:0 20px;align-items:start;
  }
  @media(max-width:900px){.layout{grid-template-columns:1fr}}
  .panel{
    background:linear-gradient(180deg,var(--panel),#0c1522);
    border:1px solid var(--line);border-radius:14px;padding:20px;
  }
  .panel h2{font-size:.78rem;letter-spacing:.28em;text-transform:uppercase;
    color:var(--gold);font-weight:400;margin-bottom:14px}
  .chips{display:flex;flex-wrap:wrap;gap:8px}
  .chip{
    background:#0e1a2b;border:1px solid var(--line);color:var(--ink);
    border-radius:999px;padding:7px 13px;font-size:.82rem;cursor:pointer;
    font-family:inherit;transition:border-color .2s,background .2s,transform .1s;
  }
  .chip:hover{border-color:var(--gold);transform:translateY(-1px)}
  .chip.active{background:#1a2a41;border-color:var(--gold);color:#F4D98A}
  .chip .k{color:var(--gold);margin-right:.4em;font-size:.9em}
  textarea{
    width:100%;min-height:96px;margin-top:14px;resize:vertical;
    background:#0b1420;border:1px solid var(--line);border-radius:10px;
    color:var(--ink);padding:12px;font-size:1.25rem;line-height:1.9;
    font-family:'Traditional Arabic','Amiri',serif;direction:rtl;text-align:right;
  }
  textarea:focus{outline:none;border-color:var(--gold)}
  .hint{color:var(--muted);font-size:.8rem;margin-top:8px}
  .stage{position:relative;text-align:center}
  .stage svg{max-width:100%;height:auto;filter:drop-shadow(0 0 14px rgba(212,175,55,.14))}
  .cert{margin-top:4px}
  .cert .row{display:flex;justify-content:space-between;gap:12px;
    padding:9px 2px;border-bottom:1px dashed var(--line);font-size:.92rem}
  .cert .row:last-of-type{border-bottom:none}
  .cert .lab{color:var(--muted)}
  .cert .val{color:#F4D98A;font-variant-numeric:tabular-nums}
  .note{
    margin-top:14px;background:#0b1420;border:1px solid var(--line);
    border-left:3px solid var(--gold);border-radius:8px;padding:12px 14px;
    color:var(--gold-dim);font-size:.84rem;line-height:1.6;
  }
  .btns{display:flex;gap:10px;margin-top:16px;flex-wrap:wrap}
  .btn{
    background:linear-gradient(180deg,#e8c766,#c9a227);color:#1a1405;border:none;
    border-radius:9px;padding:11px 18px;font-size:.9rem;font-weight:700;
    cursor:pointer;font-family:inherit;letter-spacing:.02em;
  }
  .btn.ghost{background:transparent;color:var(--gold);border:1px solid var(--gold)}
  .btn:hover{filter:brightness(1.08)}
  footer{max-width:1180px;margin:10px auto 40px;padding:0 20px;
    color:var(--muted);font-size:.8rem;line-height:1.7}
  footer code{color:var(--gold-dim);background:#0b1420;padding:1px 5px;border-radius:4px}
  /* draw-in animation */
  svg .draw{stroke-dasharray:1;stroke-dashoffset:1;
    transition:stroke-dashoffset 1.5s cubic-bezier(.4,0,.2,1)}
  svg.rendered .draw{stroke-dashoffset:0}
  .spin{animation:spin 140s linear infinite}
  @keyframes spin{to{transform:rotate(360deg)}}
  @media(prefers-reduced-motion:reduce){
    svg .draw{transition:none;stroke-dashoffset:0}
    .spin{animation:none}
  }
</style>
</head>
<body>

<header>
  <div class="eyebrow">The Provenance Collection</div>
  <h1>Ayah Pattern — live derivation</h1>
  <p class="sub">A geometric rosette computed from the letter &amp; word structure of a
  verse. Pick one of the thirteen real verses, or type any Arabic — the pattern and its
  certificate derive and draw themselves, live, in your browser.</p>
</header>

<div class="layout">
  <div>
    <div class="panel">
      <h2>Choose a verse</h2>
      <div class="chips" id="chips"></div>
      <h2 style="margin-top:22px">Or type any verse</h2>
      <textarea id="ta" class="ar" spellcheck="false"
        placeholder="اكتب آية هنا…"></textarea>
      <div class="hint">The derivation runs on whatever you type. Arabic verse text works
      best; the rule counts letters, so any script will produce a pattern.</div>
    </div>

    <div class="panel cert" style="margin-top:20px">
      <h2>Derivation certificate</h2>
      <div class="row"><span class="lab">Verse</span><span class="val" id="c-key">—</span></div>
      <div class="row"><span class="lab">Fold symmetry</span><span class="val" id="c-fold">—</span></div>
      <div class="row"><span class="lab">Interlocking layers</span><span class="val" id="c-layers">—</span></div>
      <div class="row"><span class="lab">Letters (ℓ)</span><span class="val" id="c-letters">—</span></div>
      <div class="row"><span class="lab">Words</span><span class="val" id="c-words">—</span></div>
      <div class="row"><span class="lab">Spike depth</span><span class="val" id="c-inner">—</span></div>
      <div class="note" id="c-note">Pick a verse to see how the pattern was derived.</div>
      <div class="btns">
        <button class="btn" id="dl">Download print-ready SVG</button>
        <button class="btn ghost" id="copy">Copy certificate</button>
      </div>
    </div>
  </div>

  <div class="stage panel" id="stage" style="padding:10px"></div>
</div>

<footer>
  <strong>How this is built — and what it does not claim.</strong>
  Fold symmetry, layer count and spike depth come from the product's own deterministic
  rule (<code>pattern_engine.py</code>) applied to the real letter/word structure of the
  verse; letter counting uses the product rule, word counting the repo's verified
  normalizer (<code>core.normalizer.normalize_sigma28</code>). The JS here is a port of
  those exact rules, cross-checked against the Python renderer for all thirteen preset
  verses. <strong>The one substitution:</strong> the production engine derives layer count
  from resolved word <em>roots</em>, which needs <code>complete_word_corpus.json</code> —
  not present in this workspace — so layer count here is derived from word length instead,
  and every certificate says so. Quran text is quoted verbatim; nothing is graded or
  interpreted. The slow rotation and draw-in are presentation only; the geometry is
  computed, not decorative.
</footer>

<script>
const VERSES = __VERSE_DATA__;

/* ---------- derivation rules (port of render_prototypes.py) ---------- */
/*__JS_DERIVATION_START__*/
const S28 = new Set("ابتثجحخدذرزسشصضطظعغفقكلمنهوي".split(""));
const FOLD = {"\u0671":"\u0627","\u0622":"\u0627","\u0623":"\u0627","\u0625":"\u0627",
              "\u0621":"\u0627","\u0624":"\u0648","\u0626":"\u064A","\u0649":"\u064A","\u0629":"\u0647"};
const FOLDS = [6,8,10,12,16];

function letterCount(text){
  // product rule (pattern_engine._letter_count): strip BOM, diacritics, tatweel,
  // whitespace; count what remains. (Dagger-alif U+0670 is stripped here — the
  // product's rule, which differs from the normalizer; kept identical on purpose.)
  return text.replace(/\uFEFF/g,"")
             .replace(/[\u064B-\u0652\u0670\u0640]/g,"")
             .replace(/\s+/g,"").length;
}
function normTok(tok){
  // faithful port of normalize_sigma28 for a single token
  let s = tok.replace(/\u0670/g,"\u0627")
             .replace(/[\u064B-\u0652\u0640\u06D6-\u06ED]/g,"");
  let out = "";
  for (const ch of s){
    if (/\p{M}/u.test(ch)) continue;      // skip combining marks
    const f = FOLD[ch] || ch;
    if (S28.has(f)) out += f;
  }
  return out;
}
function wordCount(text){
  const toks = text.split(/\s+/).filter(Boolean);
  let n = 0;
  for (const t of toks) if (normTok(t)) n++;
  return Math.max(n,1);
}
function derive(text){
  const lc = letterCount(text), wc = wordCount(text);
  const fold = FOLDS[lc % 5];
  const layers = Math.max(2, Math.min(5, Math.floor(wc/3) + 1));
  const inner = Math.round((0.35 + 0.05*(wc % 6)) * 1000) / 1000;
  const note = fold + "-fold star: derived from " + lc + " Arabic letters in this verse (" +
    lc + " mod 5 traditional fold-classes). " + layers + " interlocking layers: derived from " +
    "the verse's " + wc + "-word length (root-derived layer count unavailable — verified word " +
    "corpus not present in this build). Spike depth " + inner + ": derived from word-length mod 6.";
  return {letter_count:lc, word_count:wc, fold_symmetry:fold,
          layer_count:layers, inner_ratio:inner, derivation_note:note};
}
/*__JS_DERIVATION_END__*/

/* ---------- rosette geometry (port of render_svg.py / render_prototypes.py) ---------- */
const GOLD = ["#D4AF37","#C9A227","#BE9A2D","#E8C766","#F4D98A"];
const SIZE = 640;

function starPoints(cx,cy,n,rO,rI,rot){
  const pts=[];
  for(let i=0;i<n*2;i++){
    const r=(i%2===0)?rO:rI;
    const th=rot+i*Math.PI/n;
    pts.push((cx+r*Math.sin(th)).toFixed(2)+","+(cy-r*Math.cos(th)).toFixed(2));
  }
  return pts.join(" ");
}
function rosetteLayers(p,{animate=true}={}){
  const cx=SIZE/2, cy=SIZE/2, maxR=SIZE*0.34;
  let rings="";
  for(let i=0;i<3;i++){
    rings+='<circle cx="'+cx+'" cy="'+cy+'" r="'+(maxR*(0.7+i*0.12)).toFixed(1)+
           '" fill="none" stroke="#D4AF37" stroke-width="0.75" opacity="0.35"/>';
  }
  let layers="";
  for(let L=0;L<p.layer_count;L++){
    const rO=maxR*(1-L*0.14), rI=rO*p.inner_ratio;
    const rot=L*(Math.PI/p.fold_symmetry)*0.5;
    const color=GOLD[L%GOLD.length];
    const op=(0.9-L*0.12).toFixed(2);
    const sw=(2.5-L*0.3).toFixed(2);
    const cls=animate?' class="draw"':'';
    const delay=animate?' style="transition-delay:'+(L*0.13)+'s"':'';
    layers+='<polygon points="'+starPoints(cx,cy,p.fold_symmetry,rO,rI,rot)+
            '" fill="none" stroke="'+color+'" stroke-width="'+sw+'" opacity="'+op+
            '" pathLength="1"'+cls+delay+'/>';
  }
  return '<g class="spin" style="transform-origin:'+cx+'px '+cy+'px">'+rings+layers+'</g>';
}
function centerVerse(p,text){
  const cx=SIZE/2, cy=SIZE/2, maxR=SIZE*0.34;
  const fs=Math.max(10, 24-Math.floor(p.word_count/3));
  return '<circle cx="'+cx+'" cy="'+cy+'" r="'+(maxR*0.28).toFixed(1)+
         '" fill="#0d1b2a" stroke="#D4AF37" stroke-width="1.5"/>'+
         '<foreignObject x="'+(cx-maxR*0.24)+'" y="'+(cy-maxR*0.24)+'" width="'+
         (maxR*0.48)+'" height="'+(maxR*0.48)+'">'+
         '<div xmlns="http://www.w3.org/1999/xhtml" style="width:100%;height:100%;'+
         'display:flex;align-items:center;justify-content:center;text-align:center;'+
         "font-family:'Traditional Arabic','Amiri',serif;color:#F4D98A;font-size:"+fs+
         'px;line-height:1.6;direction:rtl;overflow:hidden">'+esc(text)+'</div></foreignObject>';
}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");}

function liveSvg(p,text){
  return '<svg viewBox="0 0 '+SIZE+' '+SIZE+'" xmlns="http://www.w3.org/2000/svg" role="img">'+
    '<defs><radialGradient id="bg" cx="50%" cy="45%" r="70%">'+
    '<stop offset="0%" stop-color="#0d1b2a"/><stop offset="100%" stop-color="#050a12"/>'+
    '</radialGradient></defs>'+
    '<rect width="'+SIZE+'" height="'+SIZE+'" fill="url(#bg)"/>'+
    '<rect x="14" y="14" width="'+(SIZE-28)+'" height="'+(SIZE-28)+
    '" fill="none" stroke="#D4AF37" stroke-width="1.2" opacity="0.45"/>'+
    rosetteLayers(p)+centerVerse(p,text)+'</svg>';
}

/* ---------- print-ready download (rosette + certificate strip) ---------- */
function downloadSvg(p,text,key,label){
  const H=SIZE+200;
  return '<?xml version="1.0" encoding="UTF-8"?>\n'+
  '<svg viewBox="0 0 '+SIZE+' '+H+'" xmlns="http://www.w3.org/2000/svg" role="img">'+
  '<title>Ayah Pattern — '+esc(key)+'</title>'+
  '<defs><radialGradient id="bg" cx="50%" cy="40%" r="70%">'+
  '<stop offset="0%" stop-color="#0d1b2a"/><stop offset="100%" stop-color="#050a12"/>'+
  '</radialGradient></defs>'+
  '<rect width="'+SIZE+'" height="'+H+'" fill="url(#bg)"/>'+
  '<rect x="18" y="18" width="'+(SIZE-36)+'" height="'+(SIZE-36)+
  '" fill="none" stroke="#D4AF37" stroke-width="1.5" opacity="0.5"/>'+
  rosetteLayers(p,{animate:false})+centerVerse(p,text)+
  '<text x="'+(SIZE/2)+'" y="'+(SIZE+44)+'" text-anchor="middle" fill="#D4AF37" '+
  'font-family="Georgia,serif" font-size="15" letter-spacing="2">AYAH PATTERN · '+
  esc(key)+' · '+esc(label)+'</text>'+
  '<line x1="'+(SIZE*0.12)+'" y1="'+(SIZE+62)+'" x2="'+(SIZE*0.88)+'" y2="'+(SIZE+62)+
  '" stroke="#D4AF37" stroke-width="0.5" opacity="0.4"/>'+
  '<foreignObject x="'+(SIZE*0.06)+'" y="'+(SIZE+72)+'" width="'+(SIZE*0.88)+'" height="116">'+
  '<div xmlns="http://www.w3.org/1999/xhtml" style="font-family:Georgia,serif;color:#9fb3c8;'+
  'font-size:11px;text-align:center;line-height:1.5">'+esc(p.derivation_note)+'</div>'+
  '</foreignObject></svg>';
}

/* ---------- UI wiring ---------- */
const stage=document.getElementById('stage');
const ta=document.getElementById('ta');
const chips=document.getElementById('chips');
let current=null;

function render(text,key,label){
  if(!text || !text.trim()){stage.innerHTML='<div style="padding:80px 20px;color:#8fa3b8">Type or pick a verse to derive its pattern.</div>';return;}
  const p=derive(text);
  current={p,text,key:key||'custom',label:label||'custom text'};
  stage.innerHTML=liveSvg(p,text);
  const svg=stage.querySelector('svg');
  // retrigger the draw-in animation
  requestAnimationFrame(()=>requestAnimationFrame(()=>svg&&svg.classList.add('rendered')));
  document.getElementById('c-key').textContent=(key||'—')+(label?' · '+label:'');
  document.getElementById('c-fold').textContent=p.fold_symmetry+'-fold';
  document.getElementById('c-layers').textContent=p.layer_count;
  document.getElementById('c-letters').textContent=p.letter_count;
  document.getElementById('c-words').textContent=p.word_count;
  document.getElementById('c-inner').textContent=p.inner_ratio;
  document.getElementById('c-note').textContent=p.derivation_note;
}
function selectChip(btn,v){
  document.querySelectorAll('.chip').forEach(c=>c.classList.remove('active'));
  btn.classList.add('active');
  ta.value=v.text;
  render(v.text,v.key,v.label);
}
VERSES.forEach(v=>{
  const b=document.createElement('button');
  b.className='chip';
  b.innerHTML='<span class="k">'+esc(v.key)+'</span>'+esc(v.label);
  b.addEventListener('click',()=>selectChip(b,v));
  chips.appendChild(b);
});
let deb;
ta.addEventListener('input',()=>{
  document.querySelectorAll('.chip').forEach(c=>c.classList.remove('active'));
  clearTimeout(deb); deb=setTimeout(()=>render(ta.value,null,null),160);
});
document.getElementById('dl').addEventListener('click',()=>{
  if(!current)return;
  const blob=new Blob([downloadSvg(current.p,current.text,current.key,current.label)],
    {type:'image/svg+xml'});
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob);
  a.download='ayah-pattern-'+current.key.replace(':','-')+'.svg';
  a.click(); URL.revokeObjectURL(a.href);
});
document.getElementById('copy').addEventListener('click',()=>{
  if(!current)return;
  const p=current.p;
  const txt='Ayah Pattern derivation — verse '+current.key+' ('+current.label+')\n'+
    'Fold symmetry: '+p.fold_symmetry+'-fold\nLayers: '+p.layer_count+
    '\nLetters: '+p.letter_count+'\nWords: '+p.word_count+'\nSpike depth: '+p.inner_ratio+
    '\n\n'+p.derivation_note;
  navigator.clipboard&&navigator.clipboard.writeText(txt);
});
// load the first verse on open
if(VERSES.length){selectChip(chips.firstChild,VERSES[0]);}
</script>
</body>
</html>
"""


def main():
    rp._load_verses()  # populates rp.VERSE_SOURCES from the real product JSONs
    verses = []
    for vk, (text, label) in sorted(rp.VERSE_SOURCES.items()):
        if not text or not text.strip():
            continue
        p = rp.derive_params(text, vk, label)  # the SAME Python rules as the static renderer
        verses.append({
            "key": vk, "text": text, "label": label,
            "letter_count": p["letter_count"], "word_count": p["word_count"],
            "fold_symmetry": p["fold_symmetry"], "layer_count": p["layer_count"],
            "inner_ratio": p["inner_ratio"],
        })
    data = json.dumps(verses, ensure_ascii=False)
    html = TEMPLATE.replace("__VERSE_DATA__", data)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {OUT}")
    print(f"  {len(verses)} preset verses embedded (real text from product JSONs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())