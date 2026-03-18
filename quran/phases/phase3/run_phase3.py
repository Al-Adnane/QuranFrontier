"""CLI entry point for Phase 3 parallel verse extraction.

Usage::

    python3 -m quran.phases.phase3.run_phase3 [--workers N] [--batch-size N]

Or directly::

    python3 quran/phases/phase3/run_phase3.py
"""

from __future__ import annotations

import argparse
import logging
import sys

from .coordinator import Phase3Coordinator


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Phase 3: Parallel extraction of all 6,236 Quranic verses.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=8,
        metavar="N",
        help="Maximum number of parallel worker threads.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=195,
        metavar="N",
        help="Number of verses per extraction batch.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        metavar="PATH",
        help="Directory for corpus_*.json output files (default: auto-detected).",
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging verbosity.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    kwargs: dict = {"batch_size": args.batch_size}
    if args.output_dir:
        kwargs["output_dir"] = args.output_dir

    coordinator = Phase3Coordinator(**kwargs)

    print("Starting Phase 3 parallel verse extraction …")
    summary = coordinator.run_extraction(max_workers=args.workers)

    total = summary.get("total_verses_extracted", 0)
    batches = summary.get("total_batches", 0)
    failed = summary.get("failed_batches", 0)

    print(f"Extracted {total} verses across {batches} batches ({failed} failed).")

    if failed > 0:
        print(
            f"WARNING: {failed} batch(es) failed — re-run or inspect logs.",
            file=sys.stderr,
        )
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
