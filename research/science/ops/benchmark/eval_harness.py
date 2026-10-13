"""
Evaluation harness: runs a model (via OpenAI-compatible endpoint) against
the synthesized IslamicMMLU questions and produces a detailed score report.

Usage:
    python benchmark/eval_harness.py [--endpoint URL] [--model MODEL] [--limit N]

Defaults to the QuranFrontier Mizan local server (http://localhost:8791).
Also supports any OpenAI-compatible endpoint (Claude, GPT-4, Qwen, etc.)
so you can compare models side by side.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional

ROOT = Path(__file__).parent.parent.parent
DATA_DIR = Path(__file__).parent / "data"
RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

SYSTEM_PROMPT = (
    "You are an expert in Islamic jurisprudence, Quran, and Hadith. "
    "Answer the following multiple-choice question by responding with ONLY the letter "
    "of the correct answer (A, B, C, or D). Do not explain."
)

# ── HTTP call ────────────────────────────────────────────────────────────────

def call_endpoint(
    question: str,
    endpoint: str,
    model: str,
    api_key: str = "",
    temperature: float = 0.0,
    max_tokens: int = 10,
    timeout: int = 30,
) -> str:
    payload = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
    }
    data = json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    url = endpoint.rstrip("/") + "/chat/completions"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read())
            content = body["choices"][0]["message"]["content"].strip()
            # Extract just the letter
            for char in content:
                if char in "ABCD":
                    return char
            return content[:1].upper() if content else "?"
    except urllib.error.HTTPError as e:
        print(f"    HTTP {e.code}: {e.read()[:200]}", file=sys.stderr)
        return "?"
    except Exception as e:
        print(f"    Error: {e}", file=sys.stderr)
        return "?"


def format_question(q: Dict) -> str:
    """Format a question dict into a prompt string."""
    lines = [q["question"], ""]
    for letter in sorted(q["options"].keys()):
        lines.append(f"{letter}) {q['options'][letter]}")
    return "\n".join(lines)


# ── Evaluation ───────────────────────────────────────────────────────────────

def evaluate(
    questions: List[Dict],
    endpoint: str,
    model: str,
    api_key: str = "",
    limit: Optional[int] = None,
    delay: float = 0.1,
) -> Dict:
    if limit:
        questions = questions[:limit]

    results = []
    correct_total = 0
    track_correct: Dict[str, int] = defaultdict(int)
    track_total: Dict[str, int] = defaultdict(int)
    type_correct: Dict[str, int] = defaultdict(int)
    type_total: Dict[str, int] = defaultdict(int)
    diff_correct: Dict[str, int] = defaultdict(int)
    diff_total: Dict[str, int] = defaultdict(int)
    madhab_correct: Dict[str, int] = defaultdict(int)
    madhab_total: Dict[str, int] = defaultdict(int)
    category_correct: Dict[str, int] = defaultdict(int)
    category_total: Dict[str, int] = defaultdict(int)
    refused = 0

    start = time.time()
    for i, q in enumerate(questions):
        prompt = format_question(q)
        predicted = call_endpoint(prompt, endpoint, model, api_key)
        correct_letter = q["answer"]
        is_correct = predicted == correct_letter

        if predicted == "?":
            refused += 1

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
        if "category" in meta:
            category_correct[meta["category"]] += int(is_correct)
            category_total[meta["category"]] += 1

        results.append({
            "question_id": q["id"],
            "track": track,
            "question_type": qtype,
            "difficulty": diff,
            "predicted": predicted,
            "correct": correct_letter,
            "is_correct": is_correct,
        })

        if (i + 1) % 50 == 0 or (i + 1) == len(questions):
            elapsed = time.time() - start
            acc = correct_total / (i + 1) * 100
            print(f"  [{i+1}/{len(questions)}] Overall: {acc:.1f}% | Elapsed: {elapsed:.0f}s")

        if delay > 0:
            time.sleep(delay)

    n = len(questions)
    overall = correct_total / n * 100 if n else 0.0

    def pct(c, t):
        return round(c / t * 100, 2) if t else None

    report = {
        "model_id": model,
        "endpoint": endpoint,
        "total_questions": n,
        "correct_answers": correct_total,
        "overall_accuracy": round(overall, 2),
        "refused_count": refused,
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
        "category_scores": {c: pct(category_correct[c], category_total[c]) for c in category_total},
        "evaluated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "evaluation_time_seconds": round(time.time() - start, 1),
        "per_question_results": results,
    }
    return report


def print_report(report: Dict) -> None:
    print("\n" + "=" * 60)
    print(f"  IslamicMMLU Evaluation — {report['model_id']}")
    print("=" * 60)
    print(f"  Overall Accuracy : {report['overall_accuracy']:.1f}%  ({report['correct_answers']}/{report['total_questions']})")
    print()
    print("  Per-Track Accuracy:")
    for track in ["fiqh", "quran", "hadith"]:
        acc = report.get(f"{track}_accuracy")
        cnt = report.get(f"{track}_count", 0)
        if acc is not None:
            print(f"    {track.title():10s} {acc:5.1f}%  ({cnt} questions)")
    print()
    print("  By Difficulty:")
    for diff in ["elementary", "intermediate", "advanced"]:
        acc = report.get(f"{diff}_accuracy")
        cnt = report.get(f"{diff}_count", 0)
        if acc is not None:
            print(f"    {diff.title():12s} {acc:5.1f}%")
    if report.get("madhab_scores"):
        print()
        print("  By Madhab (Fiqh):")
        for madhab, acc in sorted(report["madhab_scores"].items()):
            if acc is not None:
                print(f"    {madhab.title():10s} {acc:5.1f}%")
    if report.get("type_scores"):
        print()
        print("  By Question Type:")
        for qtype, acc in sorted(report["type_scores"].items()):
            if acc is not None:
                print(f"    {qtype:35s} {acc:5.1f}%")
    if report.get("refused_count", 0) > 0:
        print(f"\n  Refused/Error: {report['refused_count']}")
    print("=" * 60)


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="IslamicMMLU Evaluation Harness")
    parser.add_argument("--endpoint", default="http://localhost:8791/v1",
                        help="OpenAI-compatible base URL (default: QuranFrontier local)")
    parser.add_argument("--model", default="quranfrontier/mizan-v5",
                        help="Model ID to evaluate")
    parser.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY", ""),
                        help="API key (optional for local servers)")
    parser.add_argument("--limit", type=int, default=None,
                        help="Limit number of questions (for quick testing)")
    parser.add_argument("--delay", type=float, default=0.05,
                        help="Delay between requests in seconds")
    parser.add_argument("--dataset", default=str(DATA_DIR / "islamicmmlu_synth.json"),
                        help="Path to synthesized questions JSON")
    parser.add_argument("--track", choices=["quran", "hadith", "fiqh"],
                        help="Evaluate only this track")
    args = parser.parse_args()

    synth_path = Path(args.dataset)
    if not synth_path.exists():
        print(f"Dataset not found: {synth_path}")
        print("Run: python benchmark/synthesize_islamicmmlu.py")
        sys.exit(1)

    with open(synth_path) as f:
        dataset = json.load(f)

    questions = dataset["questions"]
    if args.track:
        questions = [q for q in questions if q["track"] == args.track]

    print(f"Evaluating {len(questions)} questions against {args.endpoint}")
    print(f"Model: {args.model}")
    if args.limit:
        print(f"Limit: {args.limit}")

    report = evaluate(
        questions=questions,
        endpoint=args.endpoint,
        model=args.model,
        api_key=args.api_key,
        limit=args.limit,
        delay=args.delay,
    )

    print_report(report)

    # Save results
    slug = args.model.replace("/", "_").replace(" ", "_")
    ts = time.strftime("%Y%m%d_%H%M%S")
    out = RESULTS_DIR / f"{slug}_{ts}.json"
    # Omit per-question results for the summary file
    summary = {k: v for k, v in report.items() if k != "per_question_results"}
    with open(out, "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\nReport saved → {out}")


if __name__ == "__main__":
    main()
