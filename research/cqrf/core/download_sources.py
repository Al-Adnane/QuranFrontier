"""Idempotent downloader for all CQRF static datasets.

Usage::

    python -m research.cqrf.core.download_sources [all | tanzil | mutashabihat | asbab | heq]

Each command is idempotent: if the target directory already has files, the
download is skipped unless --force is given.  Run with no argument or 'all'
to download every dataset that is not yet present.

Datasets and their sources:
  tanzil       permissive licence (Tanzil Project, tanzil.net)
               → data/external/tanzil/quran_metadata.json
  mutashabihat CC0 (ahmadjz/quran-mutashabihat on GitHub)
               → data/external/mutashabihat/mutashabihat.json
  asbab        MIT (mostafaahmed97/asbab-al-nuzul-dataset on GitHub)
               → data/external/asbab_nuzul/asbab.json
  heq          CC BY-NC 4.0 (HuzhaifaEqbal/HEQ-Werdk-Open on GitHub)
               RESEARCH-ONLY USE — not for commercial distribution.
               → data/external/heq_werdk/   (cloned repo subset)
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
_EXT = _ROOT / "data" / "external"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _skip(dest: Path, label: str, *, force: bool) -> bool:
    if dest.exists() and not force:
        # Only skip if there is real data (not just a .git dir)
        non_git = [p for p in dest.iterdir() if p.name != ".git"]
        if non_git:
            print(f"  [skip] {label} already present at {dest}")
            return True
    return False


def _https_get(url: str, dest_file: Path) -> None:
    from urllib.parse import urlparse
    if urlparse(url).scheme != "https":
        raise ValueError(f"only HTTPS downloads allowed, got: {url!r}")
    dest_file.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "cqrf-research/1.0"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 — HTTPS confirmed
        dest_file.write_bytes(resp.read())
    print(f"  [ok] {dest_file.name} ({dest_file.stat().st_size:,} bytes)")


def _git_sparse_clone(repo_url: str, dest_dir: Path, subdirs: list[str]) -> None:
    """Clone only the specified subdirectory paths from a GitHub repo."""
    from urllib.parse import urlparse
    if urlparse(repo_url).scheme not in ("https",):
        raise ValueError(f"only HTTPS git URLs allowed: {repo_url!r}")
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "clone", "--depth=1", "--filter=blob:none", "--sparse", repo_url, str(dest_dir)],
        check=True, capture_output=True,
    )
    subprocess.run(
        ["git", "-C", str(dest_dir), "sparse-checkout", "set"] + subdirs,
        check=True, capture_output=True,
    )
    print(f"  [ok] cloned {repo_url} → {dest_dir}")


# ---------------------------------------------------------------------------
# Individual downloaders
# ---------------------------------------------------------------------------


def download_tanzil(*, force: bool = False) -> None:
    """Download Tanzil metadata from tanzil.net (permissive licence).

    Downloads:
      - quran_data.js  — sura/juz/page metadata (from tanzil.net directly)
      - quran-uthmani.xml is NOT available via direct HTTP; use alqurancloud.py
        (edition "quran-uthmani") as the live source for waqf-encoded text.
    """
    dest = _EXT / "tanzil"
    if _skip(dest, "tanzil", force=force):
        return
    dest.mkdir(parents=True, exist_ok=True)
    print("Downloading Tanzil metadata…")
    _https_get(
        "https://tanzil.net/res/text/metadata/quran-data.js",
        dest / "quran_data.js",
    )
    print("  note: quran-uthmani XML not fetched — use alqurancloud.verse(s, a, 'quran-uthmani') for waqf text")


def download_mutashabihat(*, force: bool = False) -> None:
    """Clone mutashabihat dataset — per-surah JSON files (CC0).

    Source: ahmadjz/quran-mutashabihat. Data is in data/{001..114}.json,
    one file per surah, each containing similar-verse pairs.
    """
    dest = _EXT / "mutashabihat"
    if _skip(dest, "mutashabihat", force=force):
        return
    print("Cloning mutashabihat dataset…")
    _git_sparse_clone(
        "https://github.com/ahmadjz/quran-mutashabihat.git",
        dest,
        ["data"],
    )


def download_asbab(*, force: bool = False) -> None:
    """Clone asbab al-nuzul dataset — per-surah JSON files (MIT licence).

    Source: mostafaahmed97/asbab-al-nuzul-dataset.
    Data is in data/structured/json/{002..114}.json.
    """
    dest = _EXT / "asbab_nuzul"
    if _skip(dest, "asbab_nuzul", force=force):
        return
    print("Cloning asbab al-nuzul dataset…")
    _git_sparse_clone(
        "https://github.com/mostafaahmed97/asbab-al-nuzul-dataset.git",
        dest,
        ["data/structured/json"],
    )


def download_heq(*, force: bool = False) -> None:
    """Clone HEQ-Werdk-Open tajweed + waqf data (CC BY-NC 4.0 — research only)."""
    dest = _EXT / "heq_werdk"
    if _skip(dest, "heq_werdk", force=force):
        return
    print("Cloning HEQ-Werdk-Open (CC BY-NC 4.0 — research-only use)…")
    _git_sparse_clone(
        "https://github.com/HuzhaifaEqbal/HEQ-Werdk-Open.git",
        dest,
        ["data", "tajweed", "waqf"],
    )
    # Write a licence notice
    (dest / "LICENCE_NOTICE.txt").write_text(
        "HEQ-Werdk-Open by HuzhaifaEqbal, licenced CC BY-NC 4.0.\n"
        "This dataset is for NON-COMMERCIAL RESEARCH ONLY.\n"
        "Do not redistribute or use in commercial products.\n"
        "Source: https://github.com/HuzhaifaEqbal/HEQ-Werdk-Open\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
_COMMANDS = {
    "tanzil": download_tanzil,
    "mutashabihat": download_mutashabihat,
    "asbab": download_asbab,
    "heq": download_heq,
}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Download CQRF static datasets idempotently."
    )
    parser.add_argument(
        "datasets",
        nargs="*",
        default=["all"],
        choices=[*_COMMANDS.keys(), "all"],
        help="Dataset(s) to download (default: all).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download even if target already exists.",
    )
    args = parser.parse_args(argv)
    targets = list(_COMMANDS.keys()) if "all" in args.datasets else args.datasets
    for name in targets:
        try:
            _COMMANDS[name](force=args.force)
        except Exception as exc:  # noqa: BLE001
            print(f"  [error] {name}: {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
