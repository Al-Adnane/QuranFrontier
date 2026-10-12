"""Remove regenerable junk (.DS_Store, .pyc, __pycache__, .pytest_cache) and
record a manifest so the action is auditable. Nothing else is touched."""
from pathlib import Path
import json
import shutil

ROOT = Path(str(Path(__file__).resolve().parents[1])).resolve()
AUD = ROOT / "_audit"

removed = []
for p in list(ROOT.rglob("*")):
    rp = p.resolve()
    if ROOT not in rp.parents:
        continue
    rel = rp.relative_to(ROOT).as_posix()
    if rel.startswith(".git/") or rel.startswith("docs/_audit/"):
        continue
    name = p.name
    junk_dir = name in ("__pycache__", ".pytest_cache")
    junk_file = name == ".DS_Store" or p.suffix == ".pyc"
    if junk_dir and p.is_dir():
        n = sum(1 for _ in p.rglob("*") if _.is_file())
        removed.append({"path": rel, "kind": "dir", "files": n})
        shutil.rmtree(p, ignore_errors=True)
    elif junk_file and p.is_file():
        removed.append({"path": rel, "kind": "file", "files": 1})
        p.unlink(missing_ok=True)

(AUD / "junk_cleanup_manifest.json").write_text(json.dumps(removed, indent=1))
print("removed entries:", len(removed),
      "files:", sum(r["files"] for r in removed))
