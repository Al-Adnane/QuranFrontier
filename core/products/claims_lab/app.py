#!/usr/bin/env python3
"""
QuranFrontier Claims Lab
Verify Quranic science claims — runs real mathematics, returns scholarly verdicts.
"""
import os, sys, json, importlib.util
from flask import Flask, jsonify, render_template_string, request

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BASE)

app = Flask(__name__)

# ── Module catalogue ──────────────────────────────────────────────
CATALOGUE = [
    {
        "id": "ayah_23_12_14_embryo_six_stages",
        "slug": "embryology",
        "title": "Embryonic Development",
        "claim": "The Quran describes the six stages of embryo development matching modern embryology",
        "verse": "23:12-14",
        "verdict": "SUPPORTED",
        "keywords": ["embryo", "embryology", "fetus", "alaqa", "nutfa", "mudgha", "pregnancy"],
        "plain_math": "Carnegie stage mass model — tracks sulāla→nuṭfa→ʿalaqa→muḍgha→ʿiẓām→laḥm via exponential growth calibrated to real embryo mass data.",
    },
    {
        "id": "ayah_16_69_honey_antimicrobial",
        "slug": "honey",
        "title": "Honey as Healing",
        "claim": "The Quran calls honey a healing (shifāʾ) — is this scientifically grounded?",
        "verse": "16:69",
        "verdict": "SUPPORTED",
        "keywords": ["honey", "healing", "shifa", "antimicrobial", "bee", "medicine"],
        "plain_math": "Osmotic pressure calculation (van't Hoff equation): honey ~80% sugar → 123 atm osmotic pressure → bactericidal via cell dehydration. Minimum inhibitory concentration (MIC) = 10%.",
    },
    {
        "id": "ayah_36_40_orbital_falak_swimming",
        "slug": "orbital",
        "title": "Orbital Motion (Falak)",
        "claim": "كُلٌّ فِى فَلَكٍ يَسْبَحُونَ — 'each swimming in an orbit' describes celestial mechanics",
        "verse": "36:40",
        "verdict": "SUPPORTED",
        "keywords": ["orbit", "falak", "sun", "moon", "celestial", "astronomy", "swimming"],
        "plain_math": "Kepler's third law: T²=4π²a³/GM. Earth orbital velocity = 29,788 m/s. Pre-Islamic Arabs used falak (فلك) for circular celestial motion — TIER_1 classically grounded.",
    },
    {
        "id": "ayah_55_19_20_halocline_barrier_seas",
        "slug": "ocean-barrier",
        "title": "Two Seas Barrier (Barzakh)",
        "claim": "The Quran describes a barrier between two seas — confirmed by oceanographic haloclines",
        "verse": "55:19-20",
        "verdict": "SUPPORTED",
        "keywords": ["ocean", "seas", "barrier", "barzakh", "halocline", "salt", "water"],
        "plain_math": "Richardson number Ri = (g·Δρ·h)/(ρ·ΔU²). At Mediterranean/Atlantic junction: Ri = 26.7 >> 0.25, confirming stable stratification. barzakh (بَرْزَخ) = barrier/isthmus in classical Arabic — TIER_1.",
    },
    {
        "id": "ayah_13_12_lightning_heavy_clouds",
        "slug": "lightning",
        "title": "Lightning & Thunder",
        "claim": "The Quran connects thunder and lightning (13:12) to heavy clouds",
        "verse": "13:12",
        "verdict": "SUPPORTED",
        "keywords": ["lightning", "thunder", "cloud", "electricity", "storm", "barq"],
        "plain_math": "Classical capacitor model: E=Q²/2C, cloud-to-ground ΔV ≈ 100 MV. Electric field gradient 30 kV/m triggers stepped leader. barq (بَرْق) = lightning, universally classical.",
    },
    {
        "id": "ayah_24_43_cloud_formation_stages",
        "slug": "clouds",
        "title": "Cloud Formation Stages",
        "claim": "Quran 24:43 describes sequential cloud formation stages matching meteorology",
        "verse": "24:43",
        "verdict": "PARTIALLY_SUPPORTED",
        "keywords": ["cloud", "rain", "weather", "formation", "stages", "meteorology"],
        "plain_math": "Köhler equation for CCN activation, adiabatic lapse rate, Bergeron-Findeisen process. Al-Tabari confirms سَحَاب (saḥāb) = clouds dragged/pulled — sequential stages reading is modern extension.",
    },
    {
        "id": "ayah_8_60_deterrence_game_theory",
        "slug": "deterrence",
        "title": "Deterrence & Game Theory",
        "claim": "Quran 8:60 — 'prepare against them what force you can' — encodes Nash equilibrium deterrence",
        "verse": "8:60",
        "verdict": "PARTIALLY_SUPPORTED",
        "keywords": ["deterrence", "war", "game theory", "nash", "military", "force", "prepare"],
        "plain_math": "2-player zero-sum game. Mixed strategy Nash equilibrium: p* = (d-b)/(a-b-c+d). The game theory mapping is mathematically valid but the Nash equilibrium framing is a modern analogy.",
    },
    {
        "id": "ayah_57_25_iron_extraterrestrial",
        "slug": "iron",
        "title": "Iron & Nucleosynthesis",
        "claim": "وَأَنزَلْنَا الْحَدِيدَ — 'We sent down iron' implies stellar nucleosynthesis",
        "verse": "57:25",
        "verdict": "NOT_SUPPORTED",
        "keywords": ["iron", "steel", "nucleosynthesis", "star", "meteorite", "extraterrestrial"],
        "plain_math": "Fe-56 binding energy = 8.7906 MeV/nucleon (AME2020). The physics of iron is real. But أَنزَلْنَا (anzalnā) = 'sent down' — Ibn Abbas: literal (meteorites) or metaphorical (created). No classical scholar = stellar nucleosynthesis.",
    },
    {
        "id": "barq_lightning_electrostatics",
        "slug": "lightning-electrostatics",
        "title": "Lightning Electrostatics (barq)",
        "claim": "Classical Arabic barq (بَرْق) maps precisely to electromagnetic discharge physics",
        "verse": "13:12, 2:19-20",
        "verdict": "SUPPORTED",
        "keywords": ["lightning", "electricity", "electrostatics", "barq", "electromagnetic"],
        "plain_math": "Maxwell equations + charge separation model. Peak power = V²/R. Channel resistance ≈ 10 kΩ. barq = lightning — universally classical, zero Ijaz risk.",
    },
]

TIER_INFO = {
    "TIER_1_CLASSICAL":    {"label": "Tier 1 — Classical",    "color": "#22c55e", "desc": "Classical Arabic and pre-modern tafsir directly support this reading"},
    "TIER_1_APPLIED":      {"label": "Tier 1 — Applied",      "color": "#4ade80", "desc": "The phenomenon is classically described; modern science confirms the physics"},
    "TIER_2_MATHEMATICAL": {"label": "Tier 2 — Mathematical", "color": "#facc15", "desc": "Mathematically valid model, but the Quranic connection is a modern analogy"},
    "TIER_2_THEORETICAL":  {"label": "Tier 2 — Theoretical",  "color": "#fb923c", "desc": "Theoretical framework; limited classical support"},
    "TIER_3_EXPLORATORY":  {"label": "Tier 3 — Exploratory",  "color": "#f87171", "desc": "Modern speculation; no classical Arabic or tafsir support"},
}

VERDICT_INFO = {
    "SUPPORTED":           {"label": "✓ Classically Supported",       "color": "#22c55e", "bg": "rgba(34,197,94,.1)"},
    "PARTIALLY_SUPPORTED": {"label": "◐ Partially Supported",         "color": "#facc15", "bg": "rgba(250,204,21,.1)"},
    "NOT_SUPPORTED":       {"label": "✗ Claim Not Supported",         "color": "#f87171", "bg": "rgba(248,113,113,.1)"},
}

def _load_and_run(module_id, user_inputs=None):
    py = os.path.join(BASE, 'science', module_id, f'{module_id}.py')
    if not os.path.exists(py):
        return None, "Module file not found"
    try:
        spec = importlib.util.spec_from_file_location(module_id, py)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cls = None
        for attr in dir(mod):
            obj = getattr(mod, attr)
            if isinstance(obj, type) and hasattr(obj, 'compute') and attr not in ('object',):
                cls = obj; break
        if not cls:
            return None, "No compute class found"
        inst = cls()
        result = inst.compute(user_inputs or {})
        meta = {
            'tier': str(getattr(inst, 'SCHOLARLY_TIER', None) or getattr(cls, 'SCHOLARLY_TIER', 'UNKNOWN')),
            'islamic_source': str(getattr(inst, 'islamic_source', None) or getattr(cls, 'islamic_source', '') or ''),
            'model_id': str(getattr(inst, 'model_id', module_id) or module_id),
            'name': str(getattr(inst, 'name', cls.__name__) or cls.__name__),
        }
        return result, meta
    except Exception as e:
        return None, str(e)

def _format_result(raw):
    """Convert raw compute() output into human-readable key facts."""
    if not isinstance(raw, dict):
        return [{"key": "Result", "val": str(raw)}]
    facts = []
    priority = ['result', 'score', 'status', 'verdict', 'explanation', 'shifa_index',
                'bactericidal', 'osmotic_pressure_atm', 'orbital_velocity_m_s',
                'richardson_number', 'density_difference', 'stage', 'mass_mg',
                'nash_equilibrium', 'computation_valid']
    shown = set()
    for k in priority:
        if k in raw:
            v = raw[k]
            if isinstance(v, float): v = round(v, 4)
            facts.append({"key": k.replace('_', ' ').title(), "val": v})
            shown.add(k)
    for k, v in raw.items():
        if k in shown or isinstance(v, (dict, list)): continue
        if len(facts) >= 8: break
        if isinstance(v, float): v = round(v, 4)
        facts.append({"key": k.replace('_', ' ').title(), "val": v})
    return facts

# ── API ───────────────────────────────────────────────────────────
@app.route('/api/catalogue')
def api_catalogue():
    return jsonify([{k:v for k,v in m.items() if k != 'id'} | {'slug': m['slug']} for m in CATALOGUE])

@app.route('/api/run/<slug>')
def api_run(slug):
    entry = next((m for m in CATALOGUE if m['slug'] == slug), None)
    if not entry:
        return jsonify({'error': f'Unknown module: {slug}'}), 404
    inputs = {}
    for k, v in request.args.items():
        try: inputs[k] = float(v)
        except: inputs[k] = v
    raw, meta = _load_and_run(entry['id'], inputs)
    if raw is None:
        return jsonify({'error': str(meta)}), 500
    tier_data = TIER_INFO.get(meta['tier'], {"label": meta['tier'], "color": "#64748b", "desc": ""})
    verdict_data = VERDICT_INFO.get(entry['verdict'], {"label": entry['verdict'], "color": "#64748b", "bg": "rgba(100,116,139,.1)"})
    return jsonify({
        'slug': slug,
        'title': entry['title'],
        'claim': entry['claim'],
        'verse': entry['verse'],
        'plain_math': entry['plain_math'],
        'verdict': entry['verdict'],
        'verdict_info': verdict_data,
        'tier': meta['tier'],
        'tier_info': tier_data,
        'islamic_source': meta['islamic_source'],
        'model_id': meta['model_id'],
        'key_facts': _format_result(raw),
        'raw': raw,
    })

@app.route('/api/search')
def api_search():
    q = request.args.get('q', '').lower().strip()
    if not q:
        return jsonify(CATALOGUE)
    results = []
    for m in CATALOGUE:
        score = 0
        if q in m['title'].lower(): score += 3
        if q in m['claim'].lower(): score += 2
        if any(q in kw for kw in m['keywords']): score += 2
        if q in m['verse']: score += 1
        if score: results.append((score, m))
    results.sort(key=lambda x: -x[0])
    return jsonify([m for _, m in results])

# ── UI ────────────────────────────────────────────────────────────
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>QuranFrontier — Claims Lab</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#080d1a;--surface:#0f1828;--card:#141f33;--border:#1e2d4a;
  --accent:#4f8ef7;--gold:#c9a227;--green:#22c55e;--red:#f87171;
  --yellow:#facc15;--text:#e2e8f0;--muted:#64748b;--radius:10px;
}
body{background:var(--bg);color:var(--text);font-family:system-ui,sans-serif;min-height:100vh}

/* Hero */
.hero{background:linear-gradient(160deg,#06102a 0%,#0d1b40 40%,#091428 100%);
  padding:52px 32px 44px;text-align:center;border-bottom:1px solid var(--border);
  position:relative;overflow:hidden}
.hero::before{content:'';position:absolute;inset:0;
  background:radial-gradient(ellipse 60% 40% at 50% 80%,rgba(79,142,247,.08),transparent)}
.hero-tag{display:inline-block;background:rgba(79,142,247,.15);color:var(--accent);
  border:1px solid rgba(79,142,247,.3);border-radius:20px;
  font-size:11px;font-weight:700;letter-spacing:1px;text-transform:uppercase;
  padding:5px 14px;margin-bottom:20px}
.hero h1{font-size:clamp(28px,5vw,52px);font-weight:900;line-height:1.1;
  background:linear-gradient(135deg,#fff 30%,#c9a227 70%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:16px}
.hero p{color:var(--muted);font-size:15px;max-width:560px;margin:0 auto 32px;line-height:1.7}
.search-wrap{max-width:580px;margin:0 auto;position:relative}
.search-input{width:100%;background:rgba(255,255,255,.05);border:1px solid var(--border);
  color:var(--text);padding:16px 56px 16px 20px;border-radius:12px;font-size:15px;
  transition:border-color .2s,box-shadow .2s}
.search-input:focus{outline:none;border-color:var(--accent);
  box-shadow:0 0 0 3px rgba(79,142,247,.15)}
.search-input::placeholder{color:var(--muted)}
.search-icon{position:absolute;right:18px;top:50%;transform:translateY(-50%);
  color:var(--muted);font-size:18px;pointer-events:none}

/* Module grid */
.grid-section{max-width:1100px;margin:0 auto;padding:40px 24px}
.section-label{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;
  color:var(--muted);margin-bottom:20px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px}
.module-card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);
  padding:20px;cursor:pointer;transition:all .18s;position:relative;overflow:hidden}
.module-card::before{content:'';position:absolute;inset:0;opacity:0;
  background:radial-gradient(circle at 50% 0%,rgba(79,142,247,.08),transparent 70%);
  transition:opacity .2s}
.module-card:hover{border-color:rgba(79,142,247,.5);transform:translateY(-2px);
  box-shadow:0 8px 24px rgba(0,0,0,.3)}
.module-card:hover::before{opacity:1}
.card-header{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:12px}
.card-title{font-size:15px;font-weight:700;line-height:1.3}
.verdict-badge{padding:3px 10px;border-radius:20px;font-size:10px;font-weight:700;
  white-space:nowrap;flex-shrink:0;margin-top:1px}
.card-verse{font-size:11px;color:var(--accent);font-weight:600;margin-bottom:8px}
.card-claim{font-size:12px;color:var(--muted);line-height:1.6}
.card-footer{display:flex;align-items:center;justify-content:space-between;
  margin-top:14px;padding-top:14px;border-top:1px solid var(--border)}
.card-tier{font-size:10px;font-weight:600;padding:2px 8px;border-radius:4px}
.card-run{font-size:11px;color:var(--accent);font-weight:700;
  background:rgba(79,142,247,.1);padding:5px 12px;border-radius:6px;
  border:1px solid rgba(79,142,247,.2);transition:all .15s}
.card-run:hover{background:rgba(79,142,247,.2)}

/* Result panel */
.result-overlay{display:none;position:fixed;inset:0;background:rgba(8,13,26,.85);
  backdrop-filter:blur(8px);z-index:100;padding:24px;overflow-y:auto}
.result-overlay.open{display:flex;align-items:flex-start;justify-content:center}
.result-panel{background:var(--surface);border:1px solid var(--border);
  border-radius:16px;width:100%;max-width:720px;margin:auto;overflow:hidden}
.rp-header{padding:24px 28px;border-bottom:1px solid var(--border);
  background:linear-gradient(135deg,var(--card),var(--surface))}
.rp-back{font-size:12px;color:var(--muted);cursor:pointer;margin-bottom:16px;
  display:inline-flex;align-items:center;gap:6px;transition:color .15s}
.rp-back:hover{color:var(--text)}
.rp-title{font-size:22px;font-weight:800;margin-bottom:6px}
.rp-verse{font-size:12px;color:var(--accent);font-weight:600;margin-bottom:12px}
.rp-claim{font-size:13px;color:var(--muted);line-height:1.6;max-width:560px}
.rp-body{padding:24px 28px}

/* Verdict block */
.verdict-block{border-radius:10px;padding:16px 20px;margin-bottom:24px;
  border:1px solid}
.verdict-label{font-size:16px;font-weight:800;margin-bottom:6px}
.verdict-sub{font-size:12px;line-height:1.6;opacity:.85}

/* Tier block */
.tier-block{background:var(--card);border:1px solid var(--border);
  border-radius:8px;padding:14px 16px;margin-bottom:20px;
  display:flex;align-items:flex-start;gap:12px}
.tier-dot{width:10px;height:10px;border-radius:50%;flex-shrink:0;margin-top:4px}
.tier-label{font-size:12px;font-weight:700;margin-bottom:3px}
.tier-desc{font-size:11px;color:var(--muted);line-height:1.5}

/* Math section */
.math-block{background:var(--card);border:1px solid var(--border);
  border-radius:8px;padding:16px;margin-bottom:20px}
.math-title{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.8px;
  color:var(--muted);margin-bottom:10px}
.math-text{font-size:13px;line-height:1.7;color:var(--text)}

/* Key facts */
.facts-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px;margin-bottom:20px}
.fact-card{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:12px 14px}
.fact-key{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;margin-bottom:4px}
.fact-val{font-size:16px;font-weight:700;color:var(--accent);word-break:break-all}
.fact-val.bool-true{color:var(--green)}
.fact-val.bool-false{color:var(--red)}

/* Source */
.source-block{font-size:11px;color:var(--muted);padding:12px 14px;
  background:rgba(79,142,247,.05);border:1px solid rgba(79,142,247,.15);
  border-radius:6px;line-height:1.6}
.source-label{font-weight:700;color:var(--accent);margin-bottom:4px;font-size:10px;text-transform:uppercase}

/* Loading */
.loading-dots{display:flex;gap:6px;justify-content:center;padding:40px}
.loading-dots span{width:8px;height:8px;border-radius:50%;background:var(--accent);
  animation:bounce .8s ease-in-out infinite}
.loading-dots span:nth-child(2){animation-delay:.15s}
.loading-dots span:nth-child(3){animation-delay:.3s}
@keyframes bounce{0%,80%,100%{transform:scale(0)}40%{transform:scale(1)}}

/* Empty */
.empty{text-align:center;padding:60px 24px;color:var(--muted)}
.empty h3{font-size:18px;margin-bottom:8px;color:var(--text)}

/* Honest disclaimer */
.disclaimer{max-width:1100px;margin:0 auto 40px;padding:0 24px}
.disclaimer-box{background:rgba(201,162,39,.06);border:1px solid rgba(201,162,39,.2);
  border-radius:8px;padding:14px 18px;font-size:12px;color:var(--muted);line-height:1.6}
.disclaimer-box b{color:var(--gold)}
</style>
</head>
<body>

<div class="hero">
  <div class="hero-tag">QuranFrontier · Claims Lab</div>
  <h1>Does the Quran<br>predict modern science?</h1>
  <p>Every claim runs real mathematics and is checked against classical Qurashi Arabic.
     We give you the actual scholarly verdict — not hype.</p>
  <div class="search-wrap">
    <input class="search-input" type="text" id="searchInput"
      placeholder="Search: embryology, honey, lightning, ocean barrier…"
      oninput="handleSearch(this.value)">
    <span class="search-icon">⌕</span>
  </div>
</div>

<div class="grid-section">
  <div class="disclaimer">
    <div class="disclaimer-box">
      <b>Methodology:</b> Each module runs real equations (Köhler, van't Hoff, Nash, Kepler, Maxwell…)
      on the phenomenon described, then cross-checks the Arabic terminology against Lisan al-Arab,
      Al-Sihah, and classical tafsir (Ibn Abbas, Al-Tabari, Al-Baghawi).
      Verdicts follow the classical Arabic — not the modern claim.
    </div>
  </div>
  <div class="section-label" id="gridLabel">9 modules available</div>
  <div class="grid" id="moduleGrid"></div>
  <div class="empty" id="emptyState" style="display:none">
    <h3>No matches</h3>
    <p>Try: embryo, honey, orbit, ocean, iron, lightning, deterrence, cloud</p>
  </div>
</div>

<!-- Result panel -->
<div class="result-overlay" id="resultOverlay" onclick="closeResult(event)">
  <div class="result-panel" onclick="event.stopPropagation()">
    <div class="rp-header">
      <div class="rp-back" onclick="closeResultPanel()">← Back to all claims</div>
      <div class="rp-title" id="rpTitle">—</div>
      <div class="rp-verse" id="rpVerse">—</div>
      <div class="rp-claim" id="rpClaim">—</div>
    </div>
    <div class="rp-body" id="rpBody">
      <div class="loading-dots"><span></span><span></span><span></span></div>
    </div>
  </div>
</div>

<script>
const VERDICTS = {
  SUPPORTED:           {label:'✓ Classically Supported',  color:'#22c55e', bg:'rgba(34,197,94,.1)'},
  PARTIALLY_SUPPORTED: {label:'◐ Partially Supported',    color:'#facc15', bg:'rgba(250,204,21,.1)'},
  NOT_SUPPORTED:       {label:'✗ Claim Not Supported',    color:'#f87171', bg:'rgba(248,113,113,.1)'},
};

let catalogue = [];

async function init() {
  const res = await fetch('/api/catalogue');
  catalogue = await res.json();
  renderGrid(catalogue);
}

function renderGrid(items) {
  const grid = document.getElementById('moduleGrid');
  const empty = document.getElementById('emptyState');
  const label = document.getElementById('gridLabel');
  if (!items.length) {
    grid.innerHTML = ''; empty.style.display = 'block';
    label.textContent = 'No results'; return;
  }
  empty.style.display = 'none';
  label.textContent = `${items.length} module${items.length!==1?'s':''} available`;
  grid.innerHTML = items.map(m => {
    const v = VERDICTS[m.verdict] || {label:m.verdict, color:'#64748b', bg:'rgba(100,116,139,.1)'};
    return `<div class="module-card" onclick="openModule('${m.slug}')">
      <div class="card-header">
        <div class="card-title">${m.title}</div>
        <div class="verdict-badge" style="background:${v.bg};color:${v.color};border:1px solid ${v.color}44">${v.label}</div>
      </div>
      <div class="card-verse">Quran ${m.verse}</div>
      <div class="card-claim">${m.claim}</div>
      <div class="card-footer">
        <span></span>
        <span class="card-run">Run the maths →</span>
      </div>
    </div>`;
  }).join('');
}

function handleSearch(q) {
  if (!q.trim()) { renderGrid(catalogue); return; }
  const ql = q.toLowerCase();
  const filtered = catalogue.filter(m =>
    m.title.toLowerCase().includes(ql) ||
    m.claim.toLowerCase().includes(ql) ||
    m.verse.includes(q) ||
    (m.keywords && m.keywords.some(k => k.includes(ql)))
  );
  renderGrid(filtered);
}

async function openModule(slug) {
  const overlay = document.getElementById('resultOverlay');
  overlay.classList.add('open');
  document.getElementById('rpTitle').textContent = '…';
  document.getElementById('rpVerse').textContent = '';
  document.getElementById('rpClaim').textContent = '';
  document.getElementById('rpBody').innerHTML = '<div class="loading-dots"><span></span><span></span><span></span></div>';

  const res = await fetch('/api/run/' + slug);
  const data = await res.json();
  if (data.error) {
    document.getElementById('rpBody').innerHTML = `<div style="color:#f87171;padding:20px">${data.error}</div>`;
    return;
  }

  document.getElementById('rpTitle').textContent = data.title;
  document.getElementById('rpVerse').textContent = 'Quran ' + data.verse;
  document.getElementById('rpClaim').textContent = data.claim;

  const v = data.verdict_info;
  const t = data.tier_info;

  const factsHTML = (data.key_facts || []).map(f => {
    let valClass = '';
    let val = f.val;
    if (val === true) { val = 'Yes'; valClass = 'bool-true'; }
    else if (val === false) { val = 'No'; valClass = 'bool-false'; }
    return `<div class="fact-card">
      <div class="fact-key">${f.key}</div>
      <div class="fact-val ${valClass}">${val}</div>
    </div>`;
  }).join('');

  document.getElementById('rpBody').innerHTML = `
    <div class="verdict-block" style="background:${v.bg};border-color:${v.color}44">
      <div class="verdict-label" style="color:${v.color}">${v.label}</div>
      <div class="verdict-sub">${verdictExplanation(data.verdict, data.tier)}</div>
    </div>

    <div class="tier-block">
      <div class="tier-dot" style="background:${t.color}"></div>
      <div>
        <div class="tier-label" style="color:${t.color}">${t.label}</div>
        <div class="tier-desc">${t.desc}</div>
      </div>
    </div>

    ${data.plain_math ? `<div class="math-block">
      <div class="math-title">The Mathematics</div>
      <div class="math-text">${data.plain_math}</div>
    </div>` : ''}

    ${factsHTML ? `<div class="math-title" style="margin-bottom:10px">Computed Results</div>
    <div class="facts-grid">${factsHTML}</div>` : ''}

    ${data.islamic_source ? `<div class="source-block">
      <div class="source-label">Islamic Sources</div>
      ${data.islamic_source}
    </div>` : ''}

    <div style="margin-top:16px;font-size:11px;color:var(--muted);line-height:1.6;
      padding-top:16px;border-top:1px solid var(--border)">
      Module: ${data.model_id} · Running live Python computation
    </div>
  `;
}

function verdictExplanation(verdict, tier) {
  if (verdict === 'SUPPORTED')
    return 'The classical Qurashi Arabic term directly supports this reading, and the mathematics of the phenomenon is confirmed by real data.';
  if (verdict === 'PARTIALLY_SUPPORTED')
    return 'The classical Arabic partially supports this reading. The modern scientific extension goes beyond what the classical sources say.';
  return 'The classical Arabic does not support this modern interpretation. The Qurashi Arabic term has a different primary meaning per classical scholars (Ibn Abbas, Al-Tabari, Al-Baghawi).';
}

function closeResult(e) {
  if (e.target === document.getElementById('resultOverlay')) closeResultPanel();
}
function closeResultPanel() {
  document.getElementById('resultOverlay').classList.remove('open');
}

init();
</script>
</body>
</html>"""

@app.route('/')
def index():
    return render_template_string(HTML)

if __name__ == '__main__':
    print("QuranFrontier Claims Lab → http://localhost:7478")
    app.run(port=7478, debug=False)
