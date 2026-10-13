"""Unit tests for practice modules."""
import pytest
from core.islamic.qf_core.practice.qibla import Qibla
from core.islamic.qf_core.practice.tajweed import TajweedNoonSakin
from core.islamic.qf_core.practice.crowd import HajjCrowd
from core.islamic.qf_core.practice.adhan import AdhanCoverage
from core.islamic.qf_core.practice.fasting import FastingMetabolism


class TestQibla:
    def test_kaaba(self):
        q = Qibla()
        r = q.compute(21.4225, 39.8262)
        assert r["distance_km"] < 1

    def test_casablanca(self):
        q = Qibla()
        r = q.compute(33.5731, -7.5898)
        assert 85 <= r["qibla_bearing_deg"] <= 100

    def test_verify(self):
        assert Qibla().verify()


class TestTajweed:
    def test_izhar(self):
        t = TajweedNoonSakin()
        assert t.compute("ه")["rule"] == "izhar"
        assert t.compute("ع")["rule"] == "izhar"

    def test_iqlab(self):
        t = TajweedNoonSakin()
        assert t.compute("ب")["rule"] == "iqlab"

    def test_ikhfa(self):
        t = TajweedNoonSakin()
        assert t.compute("ت")["rule"] == "ikhfa"

    def test_verify(self):
        assert TajweedNoonSakin().verify()


class TestHajjCrowd:
    def test_safe(self):
        h = HajjCrowd()
        r = h.compute(1.0, 10.0)
        assert r["status"] == "safe"

    def test_dangerous(self):
        h = HajjCrowd()
        r = h.compute(7.0, 10.0)
        assert r["status"] == "dangerous_stop_entry"

    def test_verify(self):
        assert HajjCrowd().verify()


class TestAdhanCoverage:
    def test_quiet_vs_noisy(self):
        a = AdhanCoverage()
        quiet = a.compute(50.0, ambient_noise_db=45.0)
        noisy = a.compute(50.0, ambient_noise_db=65.0)
        assert quiet["intelligible_radius_m"] > noisy["intelligible_radius_m"]

    def test_verify(self):
        assert AdhanCoverage().verify()


class TestFastingMetabolism:
    def test_early_fed(self):
        f = FastingMetabolism()
        r = f.compute(4)
        assert r["phase"] == "fed_glucose"

    def test_late_ketosis(self):
        f = FastingMetabolism()
        r = f.compute(18)
        assert r["phase"] == "ketosis_onset"

    def test_verify(self):
        assert FastingMetabolism().verify()
