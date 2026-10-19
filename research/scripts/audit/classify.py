"""Classify every file in the inventory into audit buckets and emit a full
file-by-file inventory document plus a machine-readable classification."""
from pathlib import Path
import json
import collections

ROOT = Path(str(Path(__file__).resolve().parents[1]))
AUD = ROOT / "_audit"
inv = json.loads((AUD / "inventory.json").read_text())
dups = json.loads((AUD / "duplicates.json").read_text())

dup_member = set()
for h, paths in dups.items():
    for p in paths[1:]:
        dup_member.add(p)


def bucket(path: str) -> str:
    p = path
    name = Path(p).name
    if name == ".DS_Store":
        return "junk:os"
    if p.endswith(".pyc") or "__pycache__" in p or ".pytest_cache" in p:
        return "junk:cache"
    if p.startswith(".mimosa/"):
        return "tool-state:mimosa"
    if p.startswith(".claude/"):
        return "tool-state:claude-skills"
    if p.startswith("venv/"):
        return "junk:broken-venv"
    if p.startswith("_archive/"):
        return "archived:quarantined"
    if p.startswith("docs/_audit/"):
        return "audit:meta"
    if p.startswith(".git/"):
        return "vcs"
    if p.startswith("research/science/"):
        return "generated:science-templates"
    if p.startswith("products/"):
        if Path(p).name in ("server.py", "product_engine.py") and p in dup_member:
            return "generated:product-wrappers"
        return "source:products"
    if p.startswith("research/science/ops/artifacts/output/"):
        return "generated:output-artifacts"
    if p.startswith("docs/patents/"):
        return "deliverable:patents"
    if p.startswith("corpus/"):
        return "data:corpus-primary"
    if p.startswith(("hadith/", "infra/consolidated_data/", "infra/database/")):
        return "data:islamic-corpus"
    if p.startswith(("quran/", "islamic/quran_core/", "quran-organized/", "corpus_extraction/")):
        return "source+data:quran"
    if p.startswith(("products/", "islamic/traditions/", "nomos/", "islamic/qf_core/", "research/bulma_engine/",
                      "research/science/ai/frontier_neuro_symbolic/", "research/science/ai/unified_model/", "research/science/ops/benchmark/",
                      "research/math/ledger/", "research/math/content/", "infra/integrity/", "infra/etl/",
                      "infra/embeddings/", "infra/verification/", "deliverable/apps/explorer/", "research/science/ai/uccl/",
                      "islamic/corpus_conversation/", "corpus_extraction/", "docs/",
                      "tests/", "deliverable/apps/demo/", "infra/deploy/huggingface_space/", "infra/deploy/kubernetes/",
                      "deliverable/physical_products/", "archive/")):
        return "source"
    if p.endswith((".json", ".db")) and "/" not in p:
        return "generated:root-ledger"
    if "/" not in p:
        return "root-entrypoint"
    return "other"


for r in inv:
    r["bucket"] = bucket(r["path"])
    r["duplicate"] = r["path"] in dup_member

counts = collections.Counter(r["bucket"] for r in inv)
sizes = collections.Counter()
for r in inv:
    sizes[r["bucket"]] += r["size"]

print("=== bucket summary ===")
for b, n in counts.most_common():
    print(f"  {n:6d} files  {sizes[b]/1e6:8.2f} MB  {b}")

(AUD / "classification.json").write_text(json.dumps(inv))

# ---- per-directory markdown inventory ----
by_dir = collections.defaultdict(list)
for r in inv:
    d = str(Path(r["path"]).parent)
    by_dir[d].append(r)

lines = ["# QuranFrontier — Complete File Inventory", ""]
lines.append(f"Every one of the **{len(inv)}** files under the repository root "
             "(excluding `.git` internal objects) is listed below, grouped by "
             "directory. `D` marks a byte-identical duplicate of an earlier file; "
             "`0 B` marks an empty file.")
lines.append("")
for d in sorted(by_dir):
    files = sorted(by_dir[d], key=lambda r: r["path"])
    lines.append(f"## `{d if d != '.' else '<root>'}`  ({len(files)} files)")
    lines.append("")
    for r in files:
        flag = " D" if r["duplicate"] else ""
        lines.append(f"- `{Path(r['path']).name}` — {r['size']} B [{r['bucket']}]{flag}")
    lines.append("")

(AUD / "FILE_INVENTORY.md").write_text("\n".join(lines))
print("\nwrote FILE_INVENTORY.md lines:", len(lines))
