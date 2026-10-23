"""Ask ansari.chat to review every scholarly claim the model makes, and keep the answers.

    python3 -m research.cqrf.tools.ansari_review              # run pending claims
    python3 -m research.cqrf.tools.ansari_review --all        # re-ask every claim
    python3 -m research.cqrf.tools.ansari_review --report     # write ANSARI_REVIEW.md

Claims live in `data/ansari_claims.json`: one record per claim the code depends on, with its
Arabic statement first, the English statement, and the code location that relies on it.
Each answer is stored verbatim in `data/ansari_review.json` with its time, and the verdict
is read from the answer's first line ("VERDICT: correct | incorrect | partly"). An answer
with no parseable verdict is stored as `unparsed`, never guessed.

Ansari is a reviewer here, not an authority over the sources: a verdict decides whether
the claim may stand as written in the code, and its reasoning is quoted with
attribution ("per ansari.chat"), as the service asks.

**Ansari is stateless and not deterministic.** On 2026-10-23 it confirmed the Baṣrī total
6,204 in one call and gave 6,219 in another, and it judged numeric theological degrees "not
appropriate" in one call and "permissible with transparency" in the next. So each claim is
asked `--samples` times (default 3) in independent calls. The verdict is the majority, and
`stable` records whether every sample agreed. An unstable verdict is reported as such, and
where the repository holds the primary text (al-Dānī's counts, for one), that text outranks
any single answer.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parents[1]
CLAIMS = HERE / "data" / "ansari_claims.json"
LEDGER = HERE / "data" / "ansari_review.json"
REPORT = HERE / "ANSARI_REVIEW.md"
API = "https://api.ansari.chat/api/v2/mcp-complete"

PROMPT = (
    "You are reviewing a claim made by a computational Qur'an research index, which cites "
    "classical sources and must not misstate the tradition.\n\n"
    "Claim (Arabic): {ar}\nClaim (English): {en}\n\n"
    "Begin your answer with exactly one line of the form\n"
    "VERDICT: correct\nor VERDICT: incorrect\nor VERDICT: partly\n"
    "Then explain briefly, naming the classical works or scholars your judgement rests on, "
    "and if the claim is not fully correct, state the corrected claim on a line beginning "
    "'CORRECTION:'."
)


def ask(question: str, timeout: float = 240.0) -> str:
    """One stateless call, made with curl as the Ansari skill specifies (the endpoint
    refuses Python's default HTTP client with 403)."""
    body = json.dumps({"messages": [{"role": "user", "content": question}]})
    r = subprocess.run(["curl", "-s", "-f", "-m", str(int(timeout)), "-X", "POST", API,
                        "-H", "Content-Type: application/json", "--data-binary", "@-"],
                       input=body.encode(), capture_output=True)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"curl exit {r.returncode}: {r.stderr.decode()[:200]}")
    return r.stdout.decode("utf-8")


def parse(answer: str) -> Dict[str, Optional[str]]:
    m = re.search(r"VERDICT:\s*\**\s*(correct|incorrect|partly)", answer, re.I)
    c = re.search(r"CORRECTION:\s*(.+?)(?:\n\n|\Z)", answer, re.S)
    return {"verdict": m.group(1).lower() if m else "unparsed",
            "correction": c.group(1).strip() if c else None}


def _load(p: Path, default):
    return json.loads(p.read_text("utf-8")) if p.is_file() else default


def run(redo: bool = False, workers: int = 3, samples: int = 3) -> Dict[str, Any]:
    claims = _load(CLAIMS, {"claims": []})["claims"]
    ledger = _load(LEDGER, {"source": "ansari.chat", "reviews": {}})
    def complete(cid: str) -> bool:
        r = ledger["reviews"].get(cid) or {}
        return len([s for s in r.get("samples", []) if s["verdict"] != "error"]) >= samples

    todo = [c for c in claims if redo or not complete(c["id"])]

    def one(c):
        q = PROMPT.format(ar=c["ar"], en=c["en"])
        err = ""
        for attempt in range(4):
            try:
                a = ask(q)
                return c["id"], {"answer": a, **parse(a), "askedAt":
                                 time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            except Exception as exc:  # network: retried, then recorded as an error
                err = str(exc)
                time.sleep(8 * (attempt + 1))
        return c["id"], {"verdict": "error", "error": err[:300]}

    jobs = []
    for c in todo:
        rec = ledger["reviews"].setdefault(c["id"], {})
        rec["samples"] = [] if redo else [s for s in rec.get("samples", [])
                                          if s["verdict"] != "error"]
        rec.update({"claimEn": c["en"], "claimAr": c["ar"]})
        jobs += [c] * (samples - len(rec["samples"]))

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for f in as_completed([ex.submit(one, c) for c in jobs]):
            cid, s = f.result()
            rec = ledger["reviews"][cid]
            rec["samples"].append(s)
            _summarise(rec)
            LEDGER.write_text(json.dumps(ledger, ensure_ascii=False, indent=1), "utf-8")
            print(f"{cid}: {s['verdict']}", flush=True)
    return ledger


def _summarise(rec: Dict[str, Any]) -> None:
    from collections import Counter
    vs = [s["verdict"] for s in rec["samples"] if s["verdict"] not in ("error", "unparsed")]
    if not vs:
        rec.update(verdict="error", stable=None, agreement=None, correction=None)
        return
    top, n = Counter(vs).most_common(1)[0]
    tied = sum(1 for v in Counter(vs).values() if v == n) > 1
    rec["verdict"] = "unstable" if tied else top
    rec["agreement"] = f"{n}/{len(vs)}"
    rec["stable"] = len(set(vs)) == 1
    corr = [s.get("correction") for s in rec["samples"] if s.get("correction")
            and s["verdict"] == top]
    rec["correction"] = corr[0] if corr else None


def report() -> str:
    cdoc = _load(CLAIMS, {"claims": []})
    claims = cdoc["claims"]
    rev = _load(LEDGER, {"reviews": {}})["reviews"]
    from collections import Counter
    tally = Counter(rev.get(c["id"], {}).get("verdict", "pending") for c in claims)
    lines = ["# مراجعة أنصاري · Ansari review of the model's claims", "",
             "Every scholarly claim the code depends on, put to ansari.chat, with the answer "
             "kept verbatim in `data/ansari_review.json`. The information in the answers came "
             "from ansari.chat; full references are available there on request.", "",
             "", "**Protocol.** " + cdoc.get("protocol", ""), "",
             "| verdict | claims |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in sorted(tally.items())]
    unstable = [c["id"] for c in claims if rev.get(c["id"], {}).get("stable") is False]
    lines += ["", f"**Unstable across independent calls ({len(unstable)}):** "
              + (", ".join(unstable) or "none")
              + ". A claim whose samples disagree is not treated as validated."]
    for c in claims:
        r = rev.get(c["id"], {})
        lines += ["", f"## {c['id']} — {r.get('verdict', 'pending')}"
                  f" ({r.get('agreement') or '–'}{'' if r.get('stable') in (None, True) else ', unstable'})", "",
                  f"**{c['ar']}**", "", c["en"], "", f"*Relied on by:* `{c['code']}`"]
        if r.get("correction"):
            lines += ["", f"**Correction (per ansari.chat):** {r['correction']}"]
        if c.get("action"):
            lines += ["", f"**Action taken:** {c['action']}"]
    text = "\n".join(lines) + "\n"
    REPORT.write_text(text, "utf-8")
    return text


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--samples", type=int, default=3)
    a = ap.parse_args(argv)
    if a.report:
        report()
        return 0
    run(redo=a.all, samples=a.samples)
    report()
    return 0


if __name__ == "__main__":
    sys.exit(main())
