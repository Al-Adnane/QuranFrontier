"""Golden-case harness for CQRF v4 — no soft-pass, no fabricated expectations."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from .constitution import ClaimStatus
from .engine import Orchestrator


@dataclass
class GoldenCase:
    query: str
    verse_key: str
    expected: ClaimStatus
    description: str


GOLDEN = [
    GoldenCase(
        "letter metrics only",
        "2:2",
        ClaimStatus.VALIDATED,
        "L1+L4 with offline text; no fake L2 → VALIDATED",
    ),
    GoldenCase(
        "tafsir citations and letter metrics",
        "2:2",
        ClaimStatus.IKHTILAF_DETECTED,
        "2:2 has two real tafsir rows offline → ikhtilaf preserved",
    ),
    GoldenCase(
        "text only",
        "2:1",
        ClaimStatus.OMEGA_BOUNDARY,
        "2:1 is muqattaat → omega boundary",
    ),
    GoldenCase(
        "letter metrics only",
        "1:1",
        ClaimStatus.VALIDATED,
        "Basmalah offline metrics without invented ikhtilaf",
    ),
]


async def run_golden() -> int:
    orch = Orchestrator()
    passed = 0
    for case in GOLDEN:
        state, _ = await orch.run(case.query, case.verse_key)
        ok = state.final_status == case.expected
        passed += int(ok)
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] {case.verse_key} {case.query!r} → {state.final_status.value} (expected {case.expected.value})")
        if not ok:
            print(f"       reason: {state.critic_reason}")
            print(f"       evidence: {[e.source_id for e in state.evidence]}")
    print(f"{passed}/{len(GOLDEN)} golden cases ok")
    return passed


if __name__ == "__main__":
    raise SystemExit(0 if asyncio.run(run_golden()) == len(GOLDEN) else 1)
