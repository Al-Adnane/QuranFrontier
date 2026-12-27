#!/usr/bin/env python3.14
"""Task C: Type-checker layer audit for bsd_obligation_grid.json.

Read-only audit (no edits to the grid). Flags type-conflation:
any cell with `"provenance": "machine_bounded"` and `"status": "PROVED"` is a
software-derived claim marked PROVED — a type conflation per Q4/Q15 spec Task C.

Output (additive only): evidence/grid_type_audit.json + run log.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

EVID = Path(__file__).resolve().parents[1] / "evidence"
GRID = EVID / "bsd_obligation_grid.json"
OUT = EVID / "grid_type_audit.json"
LOG = EVID / "grid_type_audit.log"


def _canonical(obj):
    if isinstance(obj, dict):
        return {str(k): _canonical(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, list):
        return [_canonical(v) for v in obj]
    return obj


def main() -> int:
    log_lines: list[str] = []
    grid = json.loads(GRID.read_text(encoding="utf-8"))
    cells = grid["cells"]

    log_lines.append(f"Grid schema: {grid.get('schemaVersion')}")
    log_lines.append(f"Generated: {grid.get('generatedAt')}")
    log_lines.append(f"Total cells: {len(cells)}")
    log_lines.append(f"Status counts: {grid.get('counts')}")
    log_lines.append("")

    # C.1: Grid parses as valid JSON (already done by json.loads above)
    log_lines.append("C.1 Grid parses as valid JSON: PASS")

    # C.2: Every PROVED cell has a provenance field
    proved_cells = [c for c in cells if c.get("status") == "PROVED"]
    log_lines.append(f"C.2 PROVED cells: {len(proved_cells)}")
    missing_provenance = [c["id"] for c in proved_cells if "provenance" not in c]
    if missing_provenance:
        log_lines.append(f"  MISSING provenance: {missing_provenance}")
    else:
        log_lines.append("  Every PROVED cell has a provenance field: PASS")

    # C.3: Every machine_bounded PROVED cell is flagged
    flagged = [
        c for c in proved_cells if c.get("provenance") == "machine_bounded"
    ]
    log_lines.append(f"C.3 machine_bounded PROVED cells flagged: {len(flagged)}")
    for c in flagged:
        log_lines.append(f"  FLAG: {c['id']} | stratum={c['stratum']} | source={c['source'][:90]}...")

    # C.4: Report lists flagged cell IDs with source scripts
    theoretical_proved = [c for c in proved_cells if c.get("provenance") == "theoretical"]
    numerical_proved = [c for c in proved_cells if c.get("provenance") == "numerical"]
    other_provenance = [c for c in proved_cells if c.get("provenance") not in ("machine_bounded", "theoretical", "numerical")]
    log_lines.append(f"  theoretical PROVED: {len(theoretical_proved)}")
    log_lines.append(f"  numerical PROVED: {len(numerical_proved)}")
    if other_provenance:
        log_lines.append(f"  other provenance PROVED: {len(other_provenance)}")
        for c in other_provenance:
            log_lines.append(f"    {c['id']}: provenance={c.get('provenance')}")

    # Additional context: DERIVED cells (derived from machine_bounded cells)
    derived_cells = [c for c in cells if c.get("status") == "DERIVED"]
    log_lines.append("")
    log_lines.append(f"DERIVED cells (for context): {len(derived_cells)}")
    for c in derived_cells:
        log_lines.append(f"  {c['id']} | derivedFrom={c.get('derivedFrom')} | provenance={c.get('provenance')}")

    # Summary
    conflation_count = len(flagged)
    log_lines.append("")
    log_lines.append(f"=== TYPE-CONFLATION SUMMARY ===")
    log_lines.append(f"PROVED cells total: {len(proved_cells)}")
    log_lines.append(f"Flagged (machine_bounded + PROVED): {conflation_count}")
    log_lines.append(f"Not flagged: {len(proved_cells) - conflation_count}")

    # Build audit document
    body = {
        "schemaVersion": grid.get("schemaVersion"),
        "gridGeneratedAt": grid.get("generatedAt"),
        "gridDigest": grid.get("digest"),
        "totalCells": len(cells),
        "statusCounts": grid.get("counts"),
        "provedCellsTotal": len(proved_cells),
        "flaggedCount": conflation_count,
        "notFlaggedCount": len(proved_cells) - conflation_count,
        "flaggedCells": [
            {
                "id": c["id"],
                "stratum": c["stratum"],
                "obligation": c["obligation"],
                "claim": c["claim"],
                "provenance": c.get("provenance"),
                "source": c.get("source"),
                "note": c.get("note"),
                "derivedFrom": c.get("derivedFrom"),
            }
            for c in flagged
        ],
        "c1_gridParsesValidJson": True,
        "c2_everyProvedHasProvenance": len(missing_provenance) == 0,
        "c3_machineBoundedProvedFlagged": conflation_count,
        "c4_reportListsFlaggedIds": True,
    }
    doc = dict(body)
    doc["digest"] = hashlib.sha256(
        json.dumps(_canonical(body), ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    LOG.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    print(json.dumps({k: v for k, v in doc.items() if k != "digest"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
