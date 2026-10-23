"""Every connector in one registry: what it provides, which layers it feeds, is it live.

The framework grew connectors one at a time — quran.com, tafsir.app, surahapp, Turath,
Kalimat, Ansari, the Quran Foundation OAuth client, plus five local stores. Nothing listed
them together, so "do we have a source for X?" was answered by reading code. This module is
that list, and `health()` checks it.

    from research.cqrf.core import sources
    sources.health()                  # local stores checked always; network opt-in
    sources.health(network=True)      # also probe the live endpoints
    sources.by_layer("naskh")         # every connector that feeds a layer

Design rules, learned the hard way in this repository:

  * an unavailability is reported with its reason — "no key", "403", "not fetched" — never
    as an empty success, because "no data" and "not authorised" are different facts;
  * a connector that needs a credential says which variable and where to get it;
  * a connector known to be refused (mcp.quran.ai answers nginx 403 from here) is listed
    with that status rather than quietly dropped.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[3]
CQRF_DATA = Path(__file__).resolve().parents[1] / "data"


def _exists(p: Path) -> bool:
    return p.exists()


def _dir_count(p: Path, pattern: str = "*.json") -> int:
    """Recursive: the stores are nested per work (alrazi/001.json), so a single-level
    glob reported three populated stores as empty."""
    return len(list(p.rglob(pattern))) if p.is_dir() else 0


# ---------------------------------------------------------------------------
# Local stores: always testable, no network.
LOCAL: Dict[str, Dict[str, Any]] = {
    "quran_tafsircenter": {
        "path": ROOT / "data" / "external" / "quran_tafsircenter.db",
        "provides": ["verse text", "i'rāb", "ṣarf", "tajwīd", "qirā'āt", "rasm",
                     "word meanings", "asbāb (201)", "five tafsīr works"],
        "layers": ["tafsir", "irab", "tajweed", "qiraat", "asbab", "gharib", "usulSignals"],
        "licence": "CC BY 4.0 (Tafsir Center)",
    },
    "tafsir_app_spans": {
        "path": ROOT / "research" / "data" / "tafsir_app",
        "provides": ["8 classical works per verse", "printed pagination"],
        "layers": ["tafsir", "balagha", "kalam", "maqasid", "munasabat", "ahkam"],
    },
    "tafsir_app_json": {
        "path": ROOT / "research" / "data" / "tafsir_app_json",
        "provides": ["aḥkām works (al-Jaṣṣāṣ, Ibn al-ʿArabī)", "Makkī al-Īḍāḥ",
                     "al-Kirmānī", "four lexicons"],
        "layers": ["ahkam", "naskh", "tawjih", "gharib"],
    },
    "classical_families": {
        "path": ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "data"
                / "classical_corpus.json",
        "provides": ["naskh (Ibn Ḥazm)", "wujūh", "amthāl", "qiṣaṣ"],
        "layers": ["naskh", "wujuh", "amthal", "qisas"],
    },
    "naskh_makki": {
        "path": CQRF_DATA / "naskh_makki.json",
        "provides": ["466 determinations from Makkī's al-Īḍāḥ, with stance"],
        "layers": ["naskh"],
    },
    "waqf_tiers_snapshot": {
        "path": CQRF_DATA / "waqf_tiers_snapshot.json",
        "provides": ["tiers from Manāzil al-Qurʾān fī al-Wuqūf, with page"],
        "layers": ["waqf"],
    },
    "hadith_cache": {
        "path": ROOT / "research" / "data" / "hadith_cache",
        "provides": ["7 collections, two numbering systems"],
        "layers": ["hadith"],
    },
    "family_scans": {
        "path": ROOT / "data" / "quran" / "corpus_extraction" / "classical" / "sources"
                / "cache",
        "pattern": "*.xml",
        "provides": ["OCR scans for the classical families"],
        "layers": ["wujuh", "amthal", "qisas"],
    },
}

# ---------------------------------------------------------------------------
# Network connectors.
NETWORK: Dict[str, Dict[str, Any]] = {
    "quran.com-rest": {
        "url": "https://api.quran.com/api/v4",
        "auth": None,
        "provides": ["Uthmānic text", "20 tafsīr editions", "126 translations"],
        "layers": ["tafsir", "text"],
        "status": "open",
    },
    "tafsir.app": {
        "url": "https://tafsir.app",
        "auth": None,
        "provides": ["per-verse classical works", "JSON endpoints", "whole-edition files"],
        "layers": ["tafsir", "balagha", "kalam", "maqasid", "munasabat", "ahkam", "naskh"],
        "status": "open",
    },
    "surahapp": {
        "url": "https://dev.surahapp.com/api/v1",
        "auth": None,
        "provides": ["18 projects", "counting schools", "ṣaḥīḥ asbāb", "i'rāb per word",
                     "taṣrīf", "tajwīd"],
        "layers": ["fawasil", "asbab", "irab", "sarf", "tajweed", "makki_madani"],
        "status": "open, throttles bursts",
    },
    "turath.io": {
        "url": "https://api.turath.io",
        "auth": None,
        "provides": ["classical corpus search", "whole-edition JSON by book id"],
        "layers": ["naskh", "wujuh", "amthal", "qisas", "fawasil", "waqf", "mutashabih"],
        "status": "open; search results vary between runs, so snapshots are pinned",
    },
    "kalimat": {
        "url": "https://api.kalimat.dev/api/v2",
        "auth": "KALIMAT_API_KEY (in .env)",
        "provides": ["ḥadīth with grade", "isnād text", "semantic search + filters"],
        "layers": ["hadith", "asbab"],
        "status": "live",
    },
    "ansari.chat": {
        "url": "https://mcp.ansari.chat/mcp",
        "auth": None,
        "provides": ["scholarly consultation", "ḥadīth pointers with grade",
                     "methodological rulings"],
        "layers": ["hadith", "method"],
        "status": "live (one tool, no resources)",
    },
    "quran-foundation": {
        "url": "https://apis.quran.foundation/content/api/v4",
        "auth": "QF_CLIENT_ID + QF_CLIENT_SECRET (in .env)",
        "provides": ["ḥadīth↔verse references", "qirāʾāt junctures", "answers"],
        "layers": ["hadith", "qiraat"],
        "status": "awaiting credentials; 401 without a JWT",
        "register": "https://dev-console.quran.foundation/projects/new",
    },
    "mcp.quran.ai": {
        "url": "https://mcp.quran.ai",
        "auth": None,
        "provides": ["quran.ai tool surface (fetch_tafsir, morphology, concordance)"],
        "layers": ["tafsir", "irab"],
        "status": "REFUSED from this network: nginx 403 on every request incl. /documentation",
    },
}


def _local_status(key: str, spec: Dict[str, Any]) -> Dict[str, Any]:
    p: Path = spec["path"]
    if not p.exists():
        return {"status": "absent", "reason": "not fetched", "path": str(p)}
    if p.is_dir():
        n = _dir_count(p, spec.get("pattern", "*.json"))
        return {"status": "present" if n else "empty", "files": n, "path": str(p)}
    return {"status": "present", "bytes": p.stat().st_size, "path": str(p)}


def _probe(url: str, timeout: float = 12.0) -> Dict[str, Any]:
    import urllib.error
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "cqrf-probe/1.0"},
                                 method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return {"status": "reachable", "http": r.status}
    except urllib.error.HTTPError as exc:
        return {"status": "reachable" if exc.code < 500 else "refused", "http": exc.code}
    except Exception as exc:                            # noqa: BLE001
        return {"status": "unreachable", "error": f"{type(exc).__name__}: {exc}"[:120]}


def health(*, network: bool = False) -> Dict[str, Any]:
    """Status of every connector. Local stores always; network only when asked."""
    local = {k: {**{kk: vv for kk, vv in v.items() if kk in ("provides", "layers", "licence")},
                 **_local_status(k, v)} for k, v in LOCAL.items()}
    net: Dict[str, Any] = {}
    for k, v in NETWORK.items():
        base = {"provides": v["provides"], "layers": v["layers"], "auth": v["auth"],
                "declared": v["status"]}
        if "register" in v:
            base["register"] = v["register"]
        if k == "kalimat":
            from . import kalimat as K
            base["status"] = "available" if K.available() else "no key"
        elif k == "quran-foundation":
            from . import qf_auth as Q
            base["status"] = "available" if Q.available() else "no credentials"
        elif network:
            base.update(_probe(v["url"]))
        else:
            base["status"] = v["status"]
        net[k] = base
    return {
        "local": local,
        "network": net,
        "localPresent": sum(1 for v in local.values() if v["status"] == "present"),
        "layersCovered": sorted({l for v in {**LOCAL, **NETWORK}.values() for l in v["layers"]}),
        "note": ("local status is checked every call; network status is the declared state "
                 "unless network=True. An absent connector is reported with its reason."),
    }


def by_layer(layer: str) -> Dict[str, List[str]]:
    """Every connector that feeds a layer, local and network."""
    out: Dict[str, List[str]] = {"local": [], "network": []}
    for name, spec in LOCAL.items():
        if layer in spec["layers"]:
            out["local"].append(name)
    for name, spec in NETWORK.items():
        if layer in spec["layers"]:
            out["network"].append(name)
    return out
