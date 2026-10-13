"""Tests for the unified mathematical model.

Covers all four layers: primitive laws, the base measure space, the domain
operator algebra, and the fused model's theorems.  No network or heavy data
is required; the repository model is built from an explicit fixture.
"""

import math
import os
import sys
from fractions import Fraction

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from research.science.ai.unified_model.primitives import (  # noqa: E402
    confidence_product,
    dependable_fraction,
    bft_certified,
    exact_share,
    gini,
    shannon_entropy,
    cosine_similarity,
    euler_characteristic,
    balance_score,
    kuramoto_order_parameter,
    weighted_chain_hash,
    verify_all,
    PRIMITIVE_REGISTRY,
)
from research.science.ai.unified_model.core import RepositoryModel, FileMeasure  # noqa: E402
from research.science.ai.unified_model.domains import (  # noqa: E402
    DOMAIN_REGISTRY,
    all_domains,
    domains_for_layer,
    DomainResult,
)
from research.science.ai.unified_model import UnifiedMathModel  # noqa: E402


# ── fixtures ──────────────────────────────────────────────────────────────

@pytest.fixture
def repo():
    return RepositoryModel({
        "corpus/quran/data.json": 1_000_000,
        "islamic/qf_core/fiqh/faraid.py": 5_000,
        "products/claim_provenance/engine.py": 8_000,
        "research/science/dhikr_oscillatory_coherence/x.py": 3_000,
        "nomos/reasoning/solver.py": 4_000,
        "tools/entrypoints/inference_server.py": 20_000,
    })


@pytest.fixture
def model(repo):
    return UnifiedMathModel(repo=repo)


# ── layer 2: primitives ───────────────────────────────────────────────────

def test_all_primitive_proofs_pass():
    proofs = verify_all()
    assert set(proofs) == set(PRIMITIVE_REGISTRY)
    assert all(proofs.values()), proofs


def test_confidence_product_weakest_link():
    assert confidence_product([0.9, 0.8, 0.7]) == pytest.approx(0.504)
    assert confidence_product([1.0, 1.0]) == 1.0
    assert confidence_product([0.9, 0.8]) >= confidence_product([0.9, 0.8, 0.7])


def test_confidence_product_rejects_out_of_range():
    with pytest.raises(ValueError):
        confidence_product([1.5])


def test_bft_boundary():
    assert dependable_fraction(20) == 6
    assert bft_certified(20, 6)["certified"] is True
    assert bft_certified(20, 7)["certified"] is False
    with pytest.raises(ValueError):
        dependable_fraction(0)


def test_exact_share_awl_and_radd():
    awl = exact_share([Fraction(1, 2), Fraction(2, 3), Fraction(1, 6)])
    assert awl["awl"] is True and awl["total"] == 1
    radd = exact_share([Fraction(1, 4), Fraction(1, 6)])
    assert radd["radd"] is True and radd["total"] == 1
    plain = exact_share([Fraction(1, 4), Fraction(3, 4)])
    assert not plain["awl"] and not plain["radd"]


def test_gini_properties():
    assert gini([5, 5, 5, 5]) == 0.0
    assert 0.0 < gini([1, 2, 3, 4]) < 1.0
    assert gini([]) == 0.0


def test_entropy_properties():
    assert shannon_entropy([1, 1, 1, 1]) == pytest.approx(math.log(4))
    assert shannon_entropy([1, 0, 0]) == 0.0
    assert shannon_entropy([0, 0]) == 0.0


def test_cosine_similarity_properties():
    assert cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)
    assert cosine_similarity([0, 0], [1, 1]) == 0.0
    with pytest.raises(ValueError):
        cosine_similarity([1], [1, 2])


def test_euler_characteristic_triangle_boundary():
    assert euler_characteristic([0, 0, 0, 1, 1, 1]) == 0
    assert balance_score(0) == pytest.approx(1.0)
    assert balance_score(2) < 1.0


def test_kuramoto_order_parameter_bounds():
    assert kuramoto_order_parameter([0.2, 0.2, 0.2]) == pytest.approx(1.0)
    uniform = [0.0, math.pi / 2, math.pi, 3 * math.pi / 2]
    assert kuramoto_order_parameter(uniform) == pytest.approx(0.0, abs=1e-9)
    assert kuramoto_order_parameter([]) == 0.0


def test_chain_hash_deterministic_and_sensitive():
    assert weighted_chain_hash(["a", "b"]) == weighted_chain_hash(["a", "b"])
    assert weighted_chain_hash(["a", "b"]) != weighted_chain_hash(["b", "a"])
    assert len(weighted_chain_hash(["x"])) == 64


# ── layer 1: base measure space ───────────────────────────────────────────

def test_file_measure_normalisation():
    m = FileMeasure({"a": 30, "b": 70})
    assert m.total_bytes == 100 and m.count == 2
    assert m.probability("a") == pytest.approx(0.3)
    assert m.mu(["a", "b"]) == 100
    assert m.mu(["missing"]) == 0
    assert m.verify()


def test_file_measure_rejects_negative():
    with pytest.raises(ValueError):
        FileMeasure({"a": -1})


def test_repository_layers_partition(repo):
    assert repo.verify()
    assert repo.layers["corpus"] == 1_000_000
    assert repo.layers["core"] == 5_000
    assert repo.layers["engines"] == 8_000
    assert repo.layers["science"] == 3_000
    assert repo.layers["reasoning"] == 4_000
    assert repo.layers["app"] == 20_000
    assert sum(repo.layers.values()) == repo.measure.total_bytes


def test_repository_layer_probability(repo):
    total = repo.measure.total_bytes
    assert repo.layer_probability("corpus") == pytest.approx(1_000_000 / total)


# ── layer 3: domain algebra ───────────────────────────────────────────────

def test_domain_registry_consistent():
    for name, domain in DOMAIN_REGISTRY.items():
        assert domain.name == name
        assert domain.tier in {"RULE", "VERIFY", "ENGINE", "MODEL", "LOGIC"}
        for prim in domain.primitives:
            assert prim in PRIMITIVE_REGISTRY


def test_domains_for_layer():
    core = domains_for_layer("core")
    assert set(core) == {"faraid", "zakat", "qiraat"}


def test_domain_result_scalar_uses_declared_signals():
    res = DomainResult(
        domain="d", signals={"a": 0.0, "b": 0.9}, confidence=0.5,
        score_signals=["b"])
    assert res.scalar() == pytest.approx(0.9)  # 'a' excluded
    res2 = DomainResult(
        domain="d", signals={"a": 0.5, "b": 0.5}, confidence=0.5)
    assert res2.scalar() == pytest.approx(0.5)  # defaults to all signals


def test_each_domain_operator_runs():
    for name, domain in DOMAIN_REGISTRY.items():
        res = domain.operator({})
        assert isinstance(res, DomainResult)
        assert 0.0 <= res.scalar() <= 1.0
        assert res.primitive_trace, name


# ── layer 4: unified model ────────────────────────────────────────────────

def test_model_catalog(model):
    cat = model.catalog()
    assert cat["version"] == "1.0.0"
    assert cat["repo"]["n_files"] == 6
    assert len(cat["domains"]) == len(DOMAIN_REGISTRY)


def test_model_evaluate_bounds_and_coverage(model):
    result = model.evaluate({})
    assert 0.0 <= result.fused_score <= 1.0
    assert result.coverage == 1.0
    assert len(result.audit_hash) == 64
    assert set(result.layers_used) <= {"corpus", "core", "engines",
                                       "science", "traditions",
                                       "reasoning", "app"}


def test_model_weakest_link_theorem(repo):
    probe = UnifiedMathModel(domains=["claim_provenance"], repo=repo)
    assert probe.evaluate({"weights": [0.9, 0.0, 0.8]}).fused_score == 0.0


def test_model_subset_of_domains(repo):
    m = UnifiedMathModel(domains=["faraid", "qiraat"], repo=repo)
    result = m.evaluate({"shares": [Fraction(1, 2), Fraction(1, 2)],
                         "n": 10, "faults": 0})
    assert set(result.domain_results) == {"faraid", "qiraat"}
    assert result.fused_score > 0.0


def test_model_rejects_unknown_domain(repo):
    with pytest.raises(KeyError):
        UnifiedMathModel(domains=["does_not_exist"], repo=repo)


def test_model_verify(model):
    assert model.verify()


def test_model_report_contains_layers(model):
    text = model.report()
    assert "UNIFIED MATHEMATICAL MODEL" in text
    assert "corpus" in text


def test_model_context_changes_fused_score(repo):
    m = UnifiedMathModel(domains=["dhikr_coherence"], repo=repo)
    coherent = m.evaluate({"phases": [0.1, 0.1, 0.1]}).fused_score
    incoherent = m.evaluate({"phases": [0.0, math.pi, 0.0]}).fused_score
    assert coherent > incoherent


def test_import_surface():
    import research.science.ai.unified_model as um
    for name in um.__all__:
        assert hasattr(um, name)


def test_all_domains_returns_copy():
    d = all_domains()
    d.pop("faraid")
    assert "faraid" in DOMAIN_REGISTRY