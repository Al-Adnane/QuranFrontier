"""
Full evaluation pipeline — runs all three stages end to end:

  Stage 1: Synthesize IslamicMMLU-compatible questions from QuranFrontier corpus
  Stage 2: Build QFBench (QuranFrontier-specific benchmark)
  Stage 3: Evaluate model(s) against both benchmarks
  Stage 4: Generate consolidated report

Usage:
    python benchmark/run_eval.py                         # local QuranFrontier server
    python benchmark/run_eval.py --model gpt-4o          # compare against GPT-4o
    python benchmark/run_eval.py --skip-synthesis        # reuse existing questions
    python benchmark/run_eval.py --limit 100             # quick 100-question smoke test
    python benchmark/run_eval.py --track quran           # single track only
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT))

BENCHMARK_DIR = Path(__file__).parent
DATA_DIR = BENCHMARK_DIR / "data"
RESULTS_DIR = BENCHMARK_DIR / "results"
DATA_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)


def banner(msg: str) -> None:
    print("\n" + "─" * 60)
    print(f"  {msg}")
    print("─" * 60)


def stage_1_synthesize(force: bool = False) -> None:
    out = DATA_DIR / "islamicmmlu_synth.json"
    if out.exists() and not force:
        print(f"  Using existing: {out}")
        return
    banner("Stage 1: Synthesizing IslamicMMLU-compatible questions")
    from research.science.ops.benchmark.synthesize_islamicmmlu import synthesize
    synthesize()


def stage_2_qfbench(force: bool = False) -> None:
    out = DATA_DIR / "qfbench.json"
    if out.exists() and not force:
        print(f"  Using existing: {out}")
        return
    banner("Stage 2: Building QFBench (QuranFrontier benchmark)")
    from research.science.ops.benchmark.qfbench import build
    build()


def stage_3_evaluate(
    endpoint: str,
    model: str,
    api_key: str,
    limit: int | None,
    delay: float,
    track: str | None,
    benchmarks: list[str],
) -> dict:
    from research.science.ops.benchmark.eval_harness import evaluate, print_report

    combined_report = {}

    for bench_name in benchmarks:
        bench_file = DATA_DIR / f"{bench_name}.json"
        if not bench_file.exists():
            print(f"  Skipping {bench_name} — file not found")
            continue

        banner(f"Stage 3: Evaluating {model} on {bench_name}")
        with open(bench_file) as f:
            dataset = json.load(f)

        questions = dataset["questions"]
        if track:
            questions = [q for q in questions if q["track"] == track]
        if not questions:
            print(f"  No questions match track={track}")
            continue

        print(f"  {len(questions)} questions → {endpoint}")
        report = evaluate(
            questions=questions,
            endpoint=endpoint,
            model=model,
            api_key=api_key,
            limit=limit,
            delay=delay,
        )
        print_report(report)
        combined_report[bench_name] = report

        # Save individual result
        slug = model.replace("/", "_").replace(" ", "_")
        ts = time.strftime("%Y%m%d_%H%M%S")
        out = RESULTS_DIR / f"{slug}_{bench_name}_{ts}.json"
        summary = {k: v for k, v in report.items() if k != "per_question_results"}
        with open(out, "w") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        print(f"  Saved → {out}")

    return combined_report


def stage_4_report(combined: dict, model: str) -> None:
    if not combined:
        return
    banner("Stage 4: Consolidated Report")

    print(f"\n  Model: {model}\n")
    print(f"  {'Benchmark':25s}  {'Overall':>8}  {'Fiqh':>8}  {'Quran':>8}  {'Hadith':>8}")
    print(f"  {'─'*25}  {'─'*8}  {'─'*8}  {'─'*8}  {'─'*8}")
    for bench_name, report in combined.items():
        overall = report.get("overall_accuracy", 0) or 0
        fiqh = report.get("fiqh_accuracy") or "—"
        quran = report.get("quran_accuracy") or "—"
        hadith = report.get("hadith_accuracy") or "—"
        def fmt(v):
            return f"{v:.1f}%" if isinstance(v, (int, float)) else str(v)
        print(f"  {bench_name:25s}  {fmt(overall):>8}  {fmt(fiqh):>8}  {fmt(quran):>8}  {fmt(hadith):>8}")

    # Analysis
    if "islamicmmlu_synth" in combined and "qfbench" in combined:
        mmlu = combined["islamicmmlu_synth"]
        qf = combined["qfbench"]
        overall_mmlu = mmlu.get("overall_accuracy", 0) or 0
        overall_qf = qf.get("overall_accuracy", 0) or 0
        print(f"\n  IslamicMMLU-style accuracy : {overall_mmlu:.1f}%")
        print(f"  QFBench accuracy           : {overall_qf:.1f}%")
        gap = overall_qf - overall_mmlu
        print(f"  QFBench advantage          : {gap:+.1f}pp")

    # Strengths / weaknesses
    if "islamicmmlu_synth" in combined:
        report = combined["islamicmmlu_synth"]
        type_scores = report.get("type_scores", {})
        if type_scores:
            scored = [(v, k) for k, v in type_scores.items() if v is not None]
            scored.sort(reverse=True)
            if scored:
                print(f"\n  Top question types:")
                for acc, qt in scored[:3]:
                    print(f"    {qt:35s} {acc:.1f}%")
                print(f"\n  Weakest question types:")
                for acc, qt in scored[-3:]:
                    print(f"    {qt:35s} {acc:.1f}%")


def main():
    parser = argparse.ArgumentParser(description="QuranFrontier Full Evaluation Pipeline")
    parser.add_argument("--endpoint", default="http://localhost:8791/v1",
                        help="OpenAI-compatible base URL")
    parser.add_argument("--model", default="quranfrontier/mizan-v5")
    parser.add_argument("--api-key", default=os.environ.get("OPENAI_API_KEY", ""))
    parser.add_argument("--limit", type=int, default=None,
                        help="Max questions per benchmark (default: all)")
    parser.add_argument("--delay", type=float, default=0.05)
    parser.add_argument("--track", choices=["quran", "hadith", "fiqh"], default=None)
    parser.add_argument("--skip-synthesis", action="store_true",
                        help="Skip question synthesis (reuse existing files)")
    parser.add_argument("--force-synthesis", action="store_true",
                        help="Re-synthesize even if files exist")
    parser.add_argument("--benchmark", choices=["islamicmmlu_synth", "qfbench", "both"],
                        default="both", help="Which benchmark(s) to run")
    parser.add_argument("--eval-only", action="store_true",
                        help="Skip synthesis, only run evaluation")
    args = parser.parse_args()

    benchmarks = []
    if args.benchmark in ("islamicmmlu_synth", "both"):
        benchmarks.append("islamicmmlu_synth")
    if args.benchmark in ("qfbench", "both"):
        benchmarks.append("qfbench")

    if not args.skip_synthesis and not args.eval_only:
        stage_1_synthesize(force=args.force_synthesis)
        stage_2_qfbench(force=args.force_synthesis)
    else:
        print("Synthesis skipped — using existing question files")

    combined = stage_3_evaluate(
        endpoint=args.endpoint,
        model=args.model,
        api_key=args.api_key,
        limit=args.limit,
        delay=args.delay,
        track=args.track,
        benchmarks=benchmarks,
    )

    stage_4_report(combined, args.model)
    print("\nDone.\n")


if __name__ == "__main__":
    main()
