#!/usr/bin/env python3.14
"""arxiv_scan.py — scan arXiv new-listings for Millennium-problem keywords.

Queries the public arXiv API (no key, no MCP server required) and writes
a receipt to research/cqrf/data/millennium_literature.json.

Honest scope: this collects metadata (title, authors, summary, category,
published/updated dates, arxiv id, links) for candidate papers. It does
NOT assess correctness, verify proofs, or update any ledger status. It
is purely a literature index.

Usage:
    python3.14 -m research.cqrf.problems.millennium.tooling.arxiv_scan --write
    python3.14 -m research.cqrf.problems.millennium.tooling.arxiv_scan --check
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

# arXiv Atom API base
ARXIV_API = "https://export.arxiv.org/api/query"

# Search queries per Millennium problem id.  Keywords are chosen to be
# problem-specific while accepting noise; every returned entry must be
# read by hand before any status change is contemplated.
QUERIES = {
    "PNP": [
        "all:%22P%20versus%20NP%22+AND+cat:cs.CC",
        "all:%22P%20vs%20NP%22+AND+cat:cs.CC",
        "all:%22complexity%20class%22+AND+cat:cs.CC",
    ],
    "HODGE": [
        "all:%22Hodge%20conjecture%22",
        "all:%22algebraic%20cycle%22+AND+cat:math.AG",
    ],
    "RH": [
        "all:%22Riemann%20hypothesis%22",
        "all:%22zeta%20function%22+AND+cat:math.NT",
    ],
    "BSD": [
        "all:%22Birch%20and%20Swinnerton-Dyer%22",
        "all:%22BSD%20conjecture%22+AND+cat:math.NT",
    ],
    "YM": [
        "all:%22Yang-Mills%22+AND+%22mass%20gap%22",
        "all:%22Yang%20Mills%22+AND+%22existence%22+AND+cat:math-ph",
    ],
    "NS": [
        "all:%22Navier%20Stokes%22+AND+%22smoothness%22+AND+cat:math.AP",
        "all:%22Navier%20Stokes%22+AND+%22existence%22+AND+cat:math.AP",
    ],
    "POINCARE": [
        "all:%22Poincar%C3%A9%20conjecture%22",
    ],
}

NS_MAP = {
    "PNP": "PNP",
    "HODGE": "HODGE",
    "RH": "RH",
    "BSD": "BSD",
    "YM": "YM",
    "NS": "NS",
    "POINCARE": "POINCARE",
}

ATOM_NS = "{http://www.w3.org/2005/Atom}"


def _fetch(url: str, timeout: int = 30) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "QuranFrontier-arxiv-scan/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def _parse_feed(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    entries = []
    for e in root.findall(f"{ATOM_NS}entry"):
        entry = {
            "id": _text(e, "id"),
            "title": _text(e, "title").strip().replace("\n", " "),
            "summary": _text(e, "summary").strip().replace("\n", " "),
            "published": _text(e, "published"),
            "updated": _text(e, "updated"),
            "primary_category": None,
            "authors": [a.find(f"{ATOM_NS}name").text for a in e.findall(f"{ATOM_NS}author")],
            "links": [l.attrib.get("href") for l in e.findall(f"{ATOM_NS}link")],
        }
        cat = e.find(f"{ATOM_NS}category")
        if cat is not None:
            entry["primary_category"] = cat.attrib.get("term")
        entries.append(entry)
    return entries


def _text(element, tag: str) -> str:
    node = element.find(f"{ATOM_NS}{tag}")
    return node.text or "" if node is not None else ""


def scan_problem(problem_id: str) -> dict:
    queries = QUERIES.get(problem_id, [])
    papers = []
    for q in queries:
        url = f"{ARXIV_API}?search_query={q}&start=0&max_results=20"
        try:
            xml = _fetch(url)
            batch = _parse_feed(xml)
            for p in batch:
                p["matched_query"] = q
            papers.extend(batch)
        except urllib.error.URLError as exc:
            print(f"WARNING: arXiv query failed for {problem_id} [{q}]: {exc}", file=sys.stderr)
        except ET.ParseError as exc:
            print(f"WARNING: arXiv XML parse failed for {problem_id} [{q}]: {exc}", file=sys.stderr)
    # de-duplicate by arxiv id
    seen = set()
    unique = []
    for p in papers:
        aid = p["id"]
        if aid not in seen:
            seen.add(aid)
            unique.append(p)
    return {
        "problem": problem_id,
        "queries": queries,
        "papers": unique,
        "count": len(unique),
        "establishes": "metadata for candidate literature only",
        "doesNotEstablish": "any claim status, proof correctness, or solution",
    }


def build_receipt() -> dict:
    problems = {}
    all_papers = []
    for pid in QUERIES:
        result = scan_problem(pid)
        problems[pid] = {
            "count": result["count"],
            "queries": result["queries"],
            "papers": [
                {
                    "id": p["id"],
                    "title": p["title"],
                    "published": p["published"],
                    "category": p.get("primary_category"),
                }
                for p in result["papers"]
            ],
            "establishes": result["establishes"],
            "doesNotEstablish": result["doesNotEstablish"],
        }
        all_papers.extend(result["papers"])

    body = {
        "schema": "M-1.0",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "problems": problems,
        "total_papers": len(all_papers),
        "source": "export.arxiv.org/api/query",
    }
    # stable digest over body excluding generatedAt/digest
    digest_input = json.dumps(
        {k: v for k, v in body.items() if k not in ("generatedAt", "digest")},
        sort_keys=True,
    )
    body["digest"] = hashlib.sha256(digest_input.encode()).hexdigest()
    return body


def main() -> None:
    ap = argparse.ArgumentParser(description="Scan arXiv new-listings for Millennium-problem literature")
    ap.add_argument("--write", action="store_true", help="write receipt to research/cqrf/data/millennium_literature.json")
    ap.add_argument("--check", action="store_true", help="verify receipt exists and matches expected keys")
    args = ap.parse_args()

    if args.write:
        receipt = build_receipt()
        path = "research/cqrf/data/millennium_literature.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(receipt, f, indent=2, ensure_ascii=False)
        print(json.dumps({"ok": True, "path": path, "digest": receipt["digest"], "total_papers": receipt["total_papers"]}, indent=2))
    elif args.check:
        path = "research/cqrf/data/millennium_literature.json"
        try:
            with open(path, encoding="utf-8") as f:
                receipt = json.load(f)
        except FileNotFoundError:
            print(json.dumps({"ok": False, "error": f"{path} not found"}), file=sys.stderr)
            sys.exit(1)
        ok = "digest" in receipt and "problems" in receipt and "generatedAt" in receipt
        print(json.dumps({"ok": ok, "path": path, "digest": receipt.get("digest")}))
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
