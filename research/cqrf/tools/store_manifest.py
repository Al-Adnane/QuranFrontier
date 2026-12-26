"""The stores the dataset is built from: what they are, where they come from, and their hashes.

    python3 -m research.cqrf.tools.store_manifest            # write data/STORES.json
    python3 -m research.cqrf.tools.store_manifest --verify   # check the local stores against it

The stores are not in git (≈700 MB), so a clone cannot rebuild the dataset until it has
them. This manifest makes that gap exact rather than vague. For each store it records:

    how to obtain it    the command that refetches it, or the statement that it cannot be
    sha256 per file     so a refetched store can be checked byte for byte
    a store digest      one hash over the per-file hashes

The tafsircenter database is credited in the code to "tafsircenter/tafsir-mcp-data
(CC BY 4.0)". That repository did not resolve on GitHub on 2026-10-23, so its row says
the origin is unreachable. Its hash is still recorded, so whoever holds the file can show
it is the same one.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "research" / "cqrf" / "data" / "STORES.json"

STORES: List[Dict[str, Any]] = [
    {"id": "tafsircenter_db", "path": "data/external/quran_tafsircenter.db",
     "obtain": "unreachable: credited origin tafsircenter/tafsir-mcp-data (CC BY 4.0) did not "
               "resolve on 2026-10-23; supply the file and check it against sha256",
     "feeds": "iʿrāb, ṣarf, rasm, qirāʾāt, tajwīd, meanings, al-Dānī's counting, five tafsīrs"},
    {"id": "tafsir_app", "path": "research/data/tafsir_app",
     "obtain": "python3 -m research.cqrf.tools.fetch_tafsir_app",
     "feeds": "ten per-verse tafsīr works from tafsir.app"},
    {"id": "tafsir_app_json", "path": "research/data/tafsir_app_json",
     "obtain": "python3 -m research.cqrf.tools.fetch_tafsir_app_json",
     "feeds": "al-Jaṣṣāṣ, Ibn al-ʿArabī, Makkī, al-Kirmānī, four lexicons"},
    {"id": "turath_books", "path": "research/data/turath",
     "obtain": "python3 -c 'from research.cqrf.core import waqf_tiers; waqf_tiers.fetch_book()' "
               "(files.turath.io/books-v3/30187.json, one request)",
     "feeds": "waqf tiers from al-Sarrāj, Manāzil al-Qurʾān fī al-Wuqūf"},
    {"id": "classical_scans", "path": "data/quran/corpus_extraction/classical/sources/cache",
     "obtain": "python3 -m data.quran.corpus_extraction.classical.build_corpus --all "
               "(downloads the Internet Archive items named in sources/editions.json)",
     "feeds": "naskh, wujūh, qiṣaṣ, amthāl records"},
    {"id": "lk_hadith_bukhari", "path": "data/external/lk_hadith/Bukhari",
     "obtain": "git clone --depth 1 --filter=blob:none --sparse "
               "https://github.com/ShathaTm/LK-Hadith-Corpus && cd LK-Hadith-Corpus && "
               "git sparse-checkout set Bukhari",
     "feeds": "isnād/matn segmentation and bilingual alignment for Bukhari"},
]


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _files(base: Path) -> List[Path]:
    if base.is_file():
        return [base]
    return sorted(p for p in base.rglob("*") if p.is_file()
                  and p.suffix not in (".tmp", ".lock") and p.name not in (".lock", ".DS_Store"))


def build() -> Dict[str, Any]:
    """Recompute the manifest, preserving the record of stores absent from this machine.

    A regeneration on a machine missing a 234 MB store used to overwrite its recorded hashes
    with nulls — losing the only evidence of what that store should contain. Absence is a
    property of the machine (see `verify`), not a reason to forget the manifest.
    """
    previous: Dict[str, Dict[str, Any]] = {}
    if OUT.exists():
        try:
            previous = {s["id"]: s for s in json.loads(OUT.read_text("utf-8"))["stores"]}
        except (KeyError, ValueError):
            previous = {}

    out: Dict[str, Any] = {"schemaVersion": 2, "stores": []}
    for s in STORES:
        base = ROOT / s["path"]
        files = {str(p.relative_to(ROOT)): _sha(p) for p in _files(base)} if base.exists() else {}
        if not files and previous.get(s["id"], {}).get("files"):
            prior = previous[s["id"]]
            out["stores"].append({**s, "fileCount": prior["fileCount"], "bytes": prior["bytes"],
                                  "digest": prior["digest"], "files": prior["files"],
                                  "preservedFromPrevious": True})
            continue
        digest = hashlib.sha256("".join(f"{k}:{v}\n" for k, v in sorted(files.items()))
                                .encode()).hexdigest()
        out["stores"].append({**s, "fileCount": len(files),
                              "bytes": sum((ROOT / k).stat().st_size for k in files),
                              "digest": digest if files else None, "files": files})
    return out


def verify() -> Dict[str, Any]:
    """Compare the recorded manifest with disk: missing, changed, and *added* files.

    `present` is computed, never read: whether a 234 MB store exists is a property of the
    machine, not of the record, and storing it made the manifest claim `present: true` for
    a file that was gone. Extra files matter as much as missing ones — an unrecorded file
    is an input no digest covers.
    """
    want = json.loads(OUT.read_text("utf-8"))
    report = []
    for s in want["stores"]:
        missing, changed = [], []
        for rel, sha in s["files"].items():
            p = ROOT / rel
            if not p.is_file():
                missing.append(rel)
            elif _sha(p) != sha:
                changed.append(rel)
        recorded = set(s["files"])
        on_disk = {str(p.relative_to(ROOT)) for p in _files(ROOT / s["path"])}
        added = sorted(on_disk - recorded) if (ROOT / s["path"]).exists() else []
        landed = sum(1 for rel in recorded if (ROOT / rel).is_file())
        absent = landed == 0                      # wholly absent: a missing download
        complete = bool(recorded) and landed == len(recorded)
        report.append({"id": s["id"], "present": complete, "absent": absent,
                       "files": s["fileCount"], "landed": landed,
                       "missing": len(missing), "changed": len(changed), "added": len(added),
                       "ok": complete and not changed and not added,
                       "obtain": s["obtain"], "examples": (missing + changed + added)[:3]})
    # An absent store is reported, not failed: the gate is "everything present is exact".
    # A *partial* store is a failure — that is a download that stopped mid-way.
    return {"ok": all(r["ok"] or r["absent"] for r in report),
            "absent": [r["id"] for r in report if r["absent"]],
            "stores": report}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args(argv)
    if a.verify:
        r = verify()
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["ok"] else 1
    doc = build()
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf-8")
    for s in doc["stores"]:
        state = "recorded" if s["fileCount"] else "absent"
        print(f"{s['id']:18} {state:9} files={s['fileCount']:5} bytes={s['bytes']:>11,} "
              f"digest={(s['digest'] or '-')[:16]}")
    print("now verify against disk: python3 -m research.cqrf.tools.store_manifest --verify")
    return 0


if __name__ == "__main__":
    sys.exit(main())
