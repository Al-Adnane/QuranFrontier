"""Drive mcp.ansari.chat directly and record exactly what comes back.

Why this exists: Ansari's MCP surface is stateless and exposes ONE tool
(`answer_islamic_question`) with ZERO resources. Asking it "can you do X?" returns its
self-description, which has already been wrong once in this project (it denied having a
verse-level tafsir search, then returned hadith with collection/number/grade when asked
per verse). So the only trustworthy measurement is: send a prompt, store the reply.

Every reply is stored verbatim under `out/` with the prompt that produced it, so a claim
like "Ansari supplied report R for verse V" can be re-checked against the transcript.

    python -m cqrf.tools.ansari_probe --probe 2:255
    python -m cqrf.tools.ansari_probe --jsonl prompts.jsonl --out out/
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

URL = "https://mcp.ansari.chat/mcp"
ALLOWED_HOST = "mcp.ansari.chat"
UA = "cqrf-probe/1.0 (research pipeline)"
DISCLAIMER_MARK = "IT IS ABSOLUTELY CRITICAL"


class AnsariProbeError(RuntimeError):
    pass


def _validate(url: str) -> None:
    from urllib.parse import urlparse
    u = urlparse(url)
    if u.scheme != "https" or u.hostname != ALLOWED_HOST:
        raise AnsariProbeError(f"refusing non-allowlisted URL: {url}")


def _rpc(body: Dict[str, Any], url: str = URL, timeout: float = 180.0) -> Dict[str, Any]:
    _validate(url)
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream",
                 "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", "replace")
        sid = resp.headers.get("mcp-session-id")
    msgs: List[Dict[str, Any]] = []
    for line in raw.splitlines():
        if line.startswith("data: "):
            try:
                msgs.append(json.loads(line[6:]))
            except ValueError:
                continue
    if not msgs:
        msgs = [json.loads(raw)]
    out = msgs[-1]
    if sid:
        out["_sessionId"] = sid
    return out


def ask(question: str, *, timeout: float = 180.0) -> Dict[str, Any]:
    """One consultation. Returns the text plus provenance needed to cite or reject it."""
    t0 = time.time()
    try:
        r = _rpc({"jsonrpc": "2.0", "id": 10, "method": "tools/call",
                  "params": {"name": "answer_islamic_question",
                             "arguments": {"question": question}}}, timeout=timeout)
    except urllib.error.HTTPError as exc:
        raise AnsariProbeError(f"HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:300]}")
    except (urllib.error.URLError, TimeoutError) as exc:
        raise AnsariProbeError(f"transport: {exc}") from exc
    result = r.get("result") or {}
    text = "\n".join(c.get("text", "") for c in (result.get("content") or []))
    clean = text.replace("---", "").strip()
    for line in clean.splitlines():
        if DISCLAIMER_MARK in line:
            clean = clean.replace(line, "").strip()
    return {
        "source": "ansari.chat",
        "endpoint": URL,
        "generatedBy": "model",
        "question": question,
        "answer": clean,
        "isError": bool(result.get("isError")),
        "latencySec": round(time.time() - t0, 1),
        "promptSha256": hashlib.sha256(question.encode("utf-8")).hexdigest()[:16],
        "note": ("model consultation over Ansari's retrieval; NOT a manuscript. Any locator "
                 "in the text (collection + number + grade) is a pointer to be verified "
                 "against the collection itself before it enters Level 2."),
    }


# ---------------------------------------------------------------------------
# Probe battery: what a per-verse query can and cannot yield.
PER_VERSE_TEMPLATE = (
    "For Quran {ref} only — no other verse — answer three things separately and label them A, B, C.\n"
    "A. Any authentic (ṣaḥīḥ or ḥasan) hadith specifically about this verse or revealed about it: "
    "collection, hadith number, grade, one-line content.\n"
    "B. Any statement of the salaf or a named classical mufassir on this verse, with work, volume and page.\n"
    "C. If B is unavailable, write exactly: NO_LOCATED_TAFSIR_PASSAGE.\n"
    "Do not paraphrase tafsir as if quoting it. Do not discuss any other verse."
)

PROBES: Dict[str, str] = {
    "backend": (
        "Factual question about your own plumbing, not about Islam. Which upstream service does "
        "your search_hadith tool query (Kalimat? sunnah.com? another index?) and what is its base "
        "URL? Does it accept a Quran verse reference as a query? Name the service behind "
        "search_usul and search_mawsuah too, with base URLs if you know them."),
    "naskh": (
        "Which verses are abrogated according to Abu Ubayd al-Qasim ibn Sallam in his al-Nasikh "
        "wa-l-Mansukh? For three of them, give book, volume and page as printed in his work. "
        "If you cannot supply volume and page, write NO_LOCATED_PASSAGE."),
    "wujuh": (
        "Yahya ibn Sallam wrote al-Tasarif li-Tafsir al-Quran. For the word 'huda' in the Quran, "
        "give his listed senses with the verses for each, citing work, volume and page. "
        "If you cannot supply volume and page, write NO_LOCATED_PASSAGE."),
    "amthal": (
        "Ibn al-Qayyim's al-Jami fi Amthal al-Quran collects the Quranic parables. List three "
        "parables he treats, with the verses and the volume/page in the printed edition. "
        "If you cannot supply volume and page, write NO_LOCATED_PASSAGE."),
    "qisas": (
        "Ibn Kathir's Qisas al-Anbiya from al-Bidaya wa-l-Nihaya. For the story of Yusuf, which "
        "volume and page does that section begin at in the printed edition? "
        "If you cannot supply volume and page, write NO_LOCATED_PASSAGE."),
    "fawasil": (
        "Give the total ayah count each of the seven counting schools reports, and cite al-Dani's "
        "al-Bayan fi Add Ay al-Quran by volume and page. "
        "If you cannot supply volume and page, write NO_LOCATED_PASSAGE."),
}


def run_probes(keys: Optional[List[str]] = None, *, out_dir: Optional[Path] = None,
               timeout: float = 180.0) -> List[Dict[str, Any]]:
    keys = keys or list(PROBES)
    out_dir = out_dir or Path("out/ansari_probe")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    for k in keys:
        try:
            rec = ask(PROBES[k], timeout=timeout)
        except AnsariProbeError as exc:
            rec = {"source": "ansari.chat", "probe": k, "error": str(exc)}
        rec["probe"] = k
        safe = k.replace(":", "_").replace("/", "_")
        (out_dir / f"{safe}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2),
                                              encoding="utf-8")
        rows.append(rec)
        print(f"[{k}] {rec.get('latencySec', 'ERR')}s "
              f"{'ERROR ' + rec.get('error', '') if 'error' in rec else len(rec.get('answer', ''))} chars",
              file=sys.stderr)
    return rows


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--probe", nargs="*", help="named probes (default: all)")
    ap.add_argument("--verse", nargs="*", help="verse refs, e.g. 2:2 2:255")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    rows: List[Dict[str, Any]] = []
    if a.verse:
        out = a.out or Path("out/ansari_probe")
        out.mkdir(parents=True, exist_ok=True)
        for ref in a.verse:
            rec = ask(PER_VERSE_TEMPLATE.format(ref=ref))
            rec["verse"] = ref
            (out / f"verse_{ref.replace(':', '_')}.json").write_text(
                json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
            rows.append(rec)
    else:
        rows = run_probes(a.probe, out_dir=a.out)

    print(json.dumps(rows, ensure_ascii=False, indent=2) if a.json
          else "\n\n".join(f"### {r.get('probe') or r.get('verse')}\n{r.get('answer') or r.get('error')}"
                           for r in rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
