"""qf_core command-line interface.

Usage:
    python -m qf_core.cli list
    python -m qf_core.cli verify
    python -m qf_core.cli run <module> '<json-args>'
    python -m qf_core.cli qiraat [--type juristic] [--reader Hafs] [--corrections]
    python -m qf_core.cli hadith <surah> <ayah>

Examples:
    python -m qf_core.cli run faraid '{"value":300000,"wives":1,"sons":2,"daughters":1}'
    python -m qf_core.cli run qibla  '{"lat":33.57,"lon":-7.59}'
    python -m qf_core.cli run gharar '{"total_attributes":4,"unspecified_attributes":4,"outcome_mean":100,"outcome_std":500}'
    python -m qf_core.cli qiraat --type juristic
    python -m qf_core.cli hadith 2 208
"""
import json
import sys

import core.islamic.qf_core
from core.islamic.qf_core.fiqh.faraid import Estate
from core.islamic.qf_core.verify.qiraat_graph import QiraatGraph
from core.islamic.qf_core.verify.qiraat_complete import QiraatComplete
from core.islamic.qf_core.verify.quran_hadith_linker import QuranHadithLinker


def _run(module: str, args: dict):
    if module not in qf_core.REGISTRY:
        raise SystemExit(f"unknown module {module!r}; try `list`")
    cls = qf_core.REGISTRY[module]
    if module == "faraid":
        return cls().compute(Estate(**args))
    return cls().compute(**args)


def _jsonable(obj):
    from fractions import Fraction
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}"
    if isinstance(obj, dict):
        return {k: _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_jsonable(v) for v in obj]
    if hasattr(obj, "__dict__"):
        return _jsonable(vars(obj))
    return obj


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]

    if cmd == "list":
        for name, cls in qf_core.REGISTRY.items():
            print(f"  {name:12s}  [{cls.kind}]  {cls.source}")
        return 0

    if cmd == "verify":
        bad = [n for n, c in qf_core.REGISTRY.items() if not c().verify()]
        print("FAIL: " + ", ".join(bad) if bad
              else f"OK - all {len(qf_core.REGISTRY)} modules verify")
        return 1 if bad else 0

    if cmd == "run":
        if len(rest) < 2:
            raise SystemExit("usage: run <module> '<json-args>'")
        result = _run(rest[0], json.loads(rest[1]))
        print(json.dumps(_jsonable(result), indent=2, ensure_ascii=False))
        return 0

    if cmd == "qiraat":
        g = QiraatGraph()
        loci = g.all()
        if "--corrections" in rest:
            loci = g.corrections()
        if "--type" in rest:
            loci = g.by_consequence_type(rest[rest.index("--type") + 1])
        if "--reader" in rest:
            loci = g.by_reader(rest[rest.index("--reader") + 1])
        print(json.dumps({"stats": g.stats(),
                          "loci": [l["id"] + ": " + l["context"] for l in loci]},
                         indent=2, ensure_ascii=False))
        return 0

    if cmd == "hadith":
        if len(rest) < 2:
            raise SystemExit("usage: hadith <surah> <ayah>")
        linker = QuranHadithLinker()
        surah, ayah = int(rest[0]), int(rest[1])
        hadith = linker.by_verse(surah, ayah)
        result = {
            "verse": f"{surah}:{ayah}",
            "total_hadith": len(hadith),
            "hadith": [
                {
                    "id": h.get("id"),
                    "text_en": h.get("hadith_text_english", "")[:150],
                    "grade": h.get("grade"),
                    "narrators": len([n for n in (h.get("narrator_chain") or []) if n]),
                    "transmission_strength": linker.chain_strength(h),
                }
                for h in hadith[:5]
            ]
        }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0

    if cmd == "qiraat_all":
        q = QiraatComplete()
        if "--stats" in rest:
            print(json.dumps(q.stats(), indent=2, ensure_ascii=False))
        elif "--high" in rest:
            high = q.by_consequence_confidence("HIGH")
            verses = sorted(set(v.get("verse_key") for v in high))
            print(json.dumps({
                "confidence": "HIGH",
                "count": len(high),
                "verses": verses[:50]
            }, indent=2, ensure_ascii=False))
        elif len(rest) >= 2:
            # qiraat_all <surah> <ayah>
            surah, ayah = int(rest[0]), int(rest[1])
            variants = q.by_verse(surah, ayah)
            print(json.dumps({
                "verse": f"{surah}:{ayah}",
                "variants": [{
                    "hafs_text": v.get("hafs_text")[:100] if v.get("hafs_text") else None,
                    "consequence_confidence": v.get("consequence_confidence"),
                    "readers": list(v.get("variants", {}).keys())[:5]
                } for v in variants]
            }, indent=2, ensure_ascii=False))
        else:
            stats = q.stats()
            print(json.dumps({
                "total_variants": stats["total_variants"],
                "verses": stats["verses"],
                "surahs": stats["surahs"],
                "confidence_dist": stats["confidence_distribution"],
                "usage": "qiraat_all <surah> <ayah> | qiraat_all --stats | qiraat_all --high"
            }, indent=2, ensure_ascii=False))
        return 0

    raise SystemExit(f"unknown command {cmd!r}")


if __name__ == "__main__":
    raise SystemExit(main())
