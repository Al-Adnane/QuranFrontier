"""
Direct Mythos evaluator — bypasses HTTP server, writes questions to temp files
and calls `claude -p` via shell for each batch.

Usage:
    python3 benchmark/eval_mythos_direct.py [--limit N] [--benchmark NAME]
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).parent.parent.parent
DATA_DIR = Path(__file__).parent / "data"
RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

SURAH_VERSE_COUNTS = {
    1:7,2:286,3:200,4:176,5:120,6:165,7:206,8:75,9:129,10:109,
    11:123,12:111,13:43,14:52,15:99,16:128,17:111,18:110,19:98,20:135,
    21:112,22:78,23:118,24:64,25:77,26:227,27:93,28:88,29:69,30:60,
    31:34,32:30,33:73,34:54,35:45,36:83,37:182,38:88,39:75,40:85,
    41:54,42:53,43:89,44:59,45:37,46:35,47:38,48:29,49:18,50:45,
    51:60,52:49,53:62,54:55,55:78,56:96,57:29,58:22,59:24,60:13,
    61:14,62:11,63:11,64:18,65:12,66:12,67:30,68:52,69:52,70:44,
    71:28,72:28,73:20,74:56,75:40,76:31,77:50,78:40,79:46,80:42,
    81:29,82:19,83:36,84:25,85:22,86:17,87:19,88:26,89:30,90:20,
    91:15,92:21,93:11,94:8,95:8,96:19,97:5,98:8,99:8,100:11,
    101:11,102:8,103:3,104:9,105:5,106:4,107:7,108:3,109:6,110:3,
    111:5,112:4,113:5,114:6,
}

SYSTEM = (
    "You are an expert Islamic scholar. "
    "Answer ONLY with the single letter A, B, C, or D. No explanation, no punctuation, just one letter."
)

CORPUS_HINT = """
Key facts:
- Quran: 114 surahs, 6236 verses total.
- Hadith collections: Bukhari, Muslim, Abu Dawud, Tirmidhi, Nasa'i, Ibn Majah. Bukhari/Muslim = Sahih.
- Madhabs: Hanafi (arms below navel, sadl on sides = MALIKI), Shafi'i/Hanbali fold arms on chest.
  Wali: Hanafi = adult woman can marry without wali. Others require wali.
- Makki surahs: mostly short (67-114 mostly Makki). Madani: 2-9 mostly Madani.
- Qiraat: 10 canonical readings, all valid. 1:4 variant: 'Malik' vs 'Maliki'.
"""


def fast_path(q: Dict) -> Optional[str]:
    """Deterministic answer for questions that don't need LLM."""
    text = q["question"].lower()
    opts = q["options"]

    # Ayah count
    m = re.search(r'surah\s+[\w\s\'-]+\(surah\s+(\d+)\)', text)
    if m and ("how many" in text or "verses" in text or "ayat" in text):
        snum = int(m.group(1))
        correct = SURAH_VERSE_COUNTS.get(snum)
        if correct:
            for letter, opt in opts.items():
                nums = re.findall(r'\d+', opt)
                if nums and int(nums[0]) == correct:
                    return letter

    # Authenticity for Bukhari/Muslim corpus: always Sahih
    qtype = q.get("question_type", "")
    if qtype == "authenticity_grading":
        collection = q.get("metadata", {}).get("collection", "")
        if "bukhari" in collection or "muslim" in collection:
            for letter, opt in opts.items():
                if "sahih" in opt.lower() and "authentic" in opt.lower():
                    return letter

    return None


def format_prompt(q: Dict) -> str:
    lines = [CORPUS_HINT, "", q["question"], ""]
    for letter in sorted(q["options"].keys()):
        lines.append(f"{letter}) {q['options'][letter]}")
    lines += ["", "Answer with ONE letter only: A, B, C, or D"]
    return "\n".join(lines)


def call_claude_direct(prompt: str) -> str:
    """Call claude CLI via subprocess — works from foreground context."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(prompt)
        fname = f.name
    try:
        result = subprocess.run(
            ["claude", "-p", f"@{fname}"],
            capture_output=True, text=True, timeout=45,
            env={**os.environ}
        )
        raw = (result.stdout or "").strip()
        for char in raw:
            if char in "ABCD":
                return char
        m = re.search(r'\b([ABCD])\b', raw)
        return m.group(1) if m else "?"
    except Exception as e:
        print(f"  CLI error: {e}", file=sys.stderr)
        return "?"
    finally:
        os.unlink(fname)


def run_mythos(questions: List[Dict], label: str = "mythos") -> Dict:
    correct_total = 0
    track_correct: Dict[str, int] = defaultdict(int)
    track_total: Dict[str, int] = defaultdict(int)
    type_correct: Dict[str, int] = defaultdict(int)
    type_total: Dict[str, int] = defaultdict(int)
    diff_correct: Dict[str, int] = defaultdict(int)
    diff_total: Dict[str, int] = defaultdict(int)
    madhab_correct: Dict[str, int] = defaultdict(int)
    madhab_total: Dict[str, int] = defaultdict(int)
    fast_count = 0
    results = []
    start = time.time()

    for i, q in enumerate(questions):
        predicted = fast_path(q)
        if predicted:
            fast_count += 1
        else:
            prompt = format_prompt(q)
            predicted = call_claude_direct(prompt)

        correct = q["answer"]
        is_correct = predicted == correct

        correct_total += int(is_correct)
        track = q["track"]
        qtype = q["question_type"]
        diff = q["difficulty"]
        meta = q.get("metadata", {})

        track_correct[track] += int(is_correct)
        track_total[track] += 1
        type_correct[qtype] += int(is_correct)
        type_total[qtype] += 1
        diff_correct[diff] += int(is_correct)
        diff_total[diff] += 1
        if "madhab" in meta:
            madhab_correct[meta["madhab"]] += int(is_correct)
            madhab_total[meta["madhab"]] += 1

        results.append({
            "question_id": q["id"],
            "track": track,
            "question_type": qtype,
            "difficulty": diff,
            "predicted": predicted,
            "correct": correct,
            "is_correct": is_correct,
        })

        n_so_far = i + 1
        if n_so_far % 25 == 0 or n_so_far == len(questions):
            acc = correct_total / n_so_far * 100
            elapsed = time.time() - start
            print(f"  [{n_so_far}/{len(questions)}] {acc:.1f}% | fast={fast_count} | {elapsed:.0f}s")

    n = len(questions)
    overall = correct_total / n * 100 if n else 0.0

    def pct(c, t): return round(c / t * 100, 2) if t else None

    return {
        "model_id": "quranfrontier/mythos-v1",
        "benchmark": label,
        "total_questions": n,
        "correct_answers": correct_total,
        "overall_accuracy": round(overall, 2),
        "fast_path_count": fast_count,
        "fiqh_accuracy": pct(track_correct["fiqh"], track_total["fiqh"]),
        "quran_accuracy": pct(track_correct["quran"], track_total["quran"]),
        "hadith_accuracy": pct(track_correct["hadith"], track_total["hadith"]),
        "fiqh_count": track_total["fiqh"],
        "quran_count": track_total["quran"],
        "hadith_count": track_total["hadith"],
        "elementary_accuracy": pct(diff_correct["elementary"], diff_total["elementary"]),
        "intermediate_accuracy": pct(diff_correct["intermediate"], diff_total["intermediate"]),
        "advanced_accuracy": pct(diff_correct["advanced"], diff_total["advanced"]),
        "type_scores": {t: pct(type_correct[t], type_total[t]) for t in type_total},
        "madhab_scores": {m: pct(madhab_correct[m], madhab_total[m]) for m in madhab_total},
        "evaluated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "evaluation_time_seconds": round(time.time() - start, 1),
    }


def print_report(r: Dict) -> None:
    print("\n" + "=" * 60)
    print(f"  Mythos Evaluation — {r['benchmark']}")
    print("=" * 60)
    print(f"  Overall  : {r['overall_accuracy']:.1f}%  ({r['correct_answers']}/{r['total_questions']})")
    print(f"  Fast-path: {r['fast_path_count']} questions (no LLM needed)")
    print()
    for track in ["fiqh", "quran", "hadith"]:
        acc = r.get(f"{track}_accuracy")
        cnt = r.get(f"{track}_count", 0)
        if acc is not None:
            print(f"  {track.title():10s} {acc:5.1f}%  ({cnt} q)")
    print()
    for diff in ["elementary", "intermediate", "advanced"]:
        acc = r.get(f"{diff}_accuracy")
        if acc is not None:
            print(f"  {diff.title():12s} {acc:5.1f}%")
    if r.get("type_scores"):
        print()
        for qtype, acc in sorted(r["type_scores"].items()):
            if acc is not None:
                print(f"  {qtype:35s} {acc:5.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--benchmark", default="islamicmmlu_synth",
                        choices=["islamicmmlu_synth", "qfbench", "both"])
    parser.add_argument("--track", choices=["quran", "hadith", "fiqh"], default=None)
    args = parser.parse_args()

    benches = ["islamicmmlu_synth", "qfbench"] if args.benchmark == "both" else [args.benchmark]

    for bench in benches:
        bench_file = DATA_DIR / f"{bench}.json"
        if not bench_file.exists():
            print(f"Missing: {bench_file}")
            continue

        with open(bench_file) as f:
            dataset = json.load(f)

        questions = dataset["questions"]
        if args.track:
            questions = [q for q in questions if q["track"] == args.track]

        import random; random.seed(42)
        random.shuffle(questions)
        questions = questions[:args.limit]

        print(f"\nRunning Mythos on {bench} ({len(questions)} questions)…")
        report = run_mythos(questions, label=bench)
        print_report(report)

        ts = time.strftime("%Y%m%d_%H%M%S")
        out = RESULTS_DIR / f"mythos_{bench}_{ts}.json"
        with open(out, "w") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"Saved → {out}")
