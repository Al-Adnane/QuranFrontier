"""Unit tests for fiqh modules."""
import pytest
from fractions import Fraction
from core.islamic.qf_core.fiqh.faraid import Faraid, Estate
from core.islamic.qf_core.fiqh.kaffara import Kaffara
from core.islamic.qf_core.fiqh.gharar import Gharar
from core.islamic.qf_core.fiqh.zakat import Zakat
from core.islamic.qf_core.fiqh.rahn import Rahn


class TestFaraid:
    def test_simple_case(self):
        f = Faraid()
        r = f.compute(Estate(value=1000, husband=True, sons=2, daughters=1))
        assert r["total_fraction"] == Fraction(1)
        assert not r["awl_applied"]

    def test_awl(self):
        f = Faraid()
        r = f.compute(Estate(value=1000, husband=True, full_sisters=2, mother=True))
        assert r["awl_applied"]
        assert r["total_fraction"] == Fraction(1)

    def test_radd(self):
        f = Faraid()
        r = f.compute(Estate(value=1000, mother=True, daughters=1))
        assert r["radd_applied"]
        assert r["total_fraction"] == Fraction(1)

    def test_verify(self):
        assert Faraid().verify()


class TestKaffara:
    def test_oath_affordable(self):
        k = Kaffara()
        r = k.compute("oath", {"food_units": 10, "clothing_units": 0,
                              "slaves_owned": 0, "fasting_days": 30})
        assert r["prescribed"] == "feed_ten_poor"
        assert not r["fallback_used"]

    def test_oath_fallback(self):
        k = Kaffara()
        r = k.compute("oath", {"food_units": 0, "clothing_units": 0,
                              "slaves_owned": 0, "fasting_days": 30})
        assert r["prescribed"] == "fast_three_days"
        assert r["fallback_used"]

    def test_verify(self):
        assert Kaffara().verify()


class TestGharar:
    def test_full_spec(self):
        g = Gharar()
        r = g.compute(6, 0, 100.0, 0.0)
        assert r["gharar_score"] == 0.0
        assert r["grade"] == "yasir"

    def test_lottery(self):
        g = Gharar()
        r = g.compute(4, 4, 100.0, 500.0)
        assert r["grade"] == "fahish"
        assert r["verdict"] == "invalid"

    def test_verify(self):
        assert Gharar().verify()


class TestZakat:
    def test_above_nisab(self):
        z = Zakat()
        r = z.compute(50_000, 100.0)
        assert r["obligatory"]
        assert r["zakat_due"] == 1250.0

    def test_below_nisab(self):
        z = Zakat()
        r = z.compute(5_000, 100.0)
        assert not r["obligatory"]
        assert r["zakat_due"] == 0.0

    def test_verify(self):
        assert Zakat().verify()


class TestRahn:
    def test_valid(self):
        r = Rahn()
        res = r.compute(80_000, 100_000, "creditor")
        assert res["valid"]
        assert not res["failures"]

    def test_invalid(self):
        r = Rahn()
        res = r.compute(120_000, 100_000, "debtor", creditor_benefit=500)
        assert not res["valid"]
        assert len(res["failures"]) == 3

    def test_verify(self):
        assert Rahn().verify()
