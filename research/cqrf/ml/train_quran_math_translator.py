"""Train and evaluate QuranMathTranslator on the repository's own labels.

Usage:
    python3 -m research.cqrf.ml.train_quran_math_translator train
    python3 -m research.cqrf.ml.train_quran_math_translator translate 2:255
    python3 -m research.cqrf.ml.train_quran_math_translator translate 1 --math   # al-Fātiḥa, symbols only
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

from . import fatiha_master
from .fatiha_master import symbols_only
from .quran_math_translator import (DEFAULT_METRICS_PATH, DEFAULT_MODEL_PATH,
                                    QuranMathTranslator, train)


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["train", "translate"])
    ap.add_argument("target", nargs="?", default="2:255")
    ap.add_argument("--model", default=str(DEFAULT_MODEL_PATH))
    ap.add_argument("--reading", default="asim.hafs")
    ap.add_argument("--math", action="store_true", help="print only the formulas")
    args = ap.parse_args(argv)

    if args.command == "train":
        metrics = train(Path(args.model))
        print(json.dumps(metrics, indent=1, ensure_ascii=False))
        return 0

    model = QuranMathTranslator.load(Path(args.model))
    record = (model.translate_verse(args.target, args.reading) if ":" in args.target
              else model.translate_surah(int(args.target), args.reading))
    if args.math:
        records = record if isinstance(record, list) else [record]
        missing = [r["verseKey"] for r in records if not r["mathLayer"]]
        if missing:
            ap.error(f"no formulas written yet for {missing[0]}")
        if args.target == "1":                           # the whole sura: the full model, checked
            m = fatiha_master.build(args.reading)
            print(fatiha_master.math_only(m))
            return 0 if all(fatiha_master.verify(m).values()) else 1
        print(symbols_only(records))
        return 0
    print(json.dumps(record, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
