"""Task 0 of the NK treewidth plan: the external tools are present, and
drat-trim accepts a valid refutation and rejects a broken one."""

from __future__ import annotations

import subprocess
from pathlib import Path

from research.cqrf.problems.complexity.nk.tools import DRAT_TRIM, tools_present


def _drat_trim(tmp_path: Path, name: str, cnf: str, proof: str) -> str:
    cnf_path = tmp_path / f"{name}.cnf"
    proof_path = tmp_path / f"{name}.drat"
    cnf_path.write_text(cnf)
    proof_path.write_text(proof)
    done = subprocess.run(
        [str(DRAT_TRIM), str(cnf_path), str(proof_path)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return done.stdout


def test_tools_present() -> None:
    assert tools_present() == {"kissat": True, "drat-trim": True, "pysat": True}


def test_broken_proof_rejected(tmp_path: Path) -> None:
    # Unsatisfiable formula; the empty clause follows by unit propagation.
    valid = _drat_trim(tmp_path, "valid", "p cnf 1 2\n1 0\n-1 0\n", "0\n")
    assert "s VERIFIED" in valid

    # Satisfiable formula (x2 = true); "2 0" is a valid lemma, but the empty
    # clause after it is not, so the proof must be rejected.
    broken = _drat_trim(
        tmp_path, "broken", "p cnf 2 2\n1 2 0\n-1 2 0\n", "2 0\n0\n"
    )
    assert "s VERIFIED" not in broken
