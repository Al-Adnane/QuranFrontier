#!/usr/bin/env bash
#
# Regenerate and compile the PA-xx provisional family.
#
#   ./build.sh            regenerate every generated .tex, then compile all
#   ./build.sh --check    compile only, and report per-file error/overfull counts
#
# Requires tectonic (XeTeX):  brew install tectonic
# Run from anywhere; paths are resolved relative to this script.

set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"

if ! command -v tectonic >/dev/null 2>&1; then
  echo "tectonic not found on PATH.  Install with:  brew install tectonic" >&2
  exit 127
fi

if [ "${1:-}" != "--check" ]; then
  echo "== regenerating sources"
  python3 _builder.py >/dev/null || exit 1
fi

echo "== compiling"
fail=0
for tex in PA-*.tex PORTFOLIO.tex; do
  [ -e "$tex" ] || continue
  out="$(tectonic -X compile "$tex" --outfmt pdf 2>&1)"
  errs=$(printf '%s' "$out" | strings | grep -acE '^error' || true)
  over=$(printf '%s' "$out" | strings | grep -acE 'Overfull' || true)
  pdf="${tex%.tex}.pdf"
  kb=$(( $(stat -f%z "$pdf" 2>/dev/null || echo 0) / 1024 ))
  if [ "$errs" -eq 0 ] && [ "$over" -eq 0 ]; then
    printf '  %-4s %-56s %4s KB\n' "ok" "$pdf" "$kb"
  else
    fail=1
    printf '  %-4s %-56s %4s KB   errors=%s overfull=%s\n' "FAIL" "$pdf" "$kb" "$errs" "$over"
    printf '%s' "$out" | strings | grep -aE '^error|Overfull' | sort -u | head -5 | sed 's/^/         /'
  fi
done

# Build artefacts are not deliverables.
rm -rf __pycache__
rm -f ./*.aux ./*.log ./*.out ./*.toc ./*.fls ./*.fdb_latexmk ./*.synctex.gz

exit "$fail"
