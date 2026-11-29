import pytest
from judge import stats


def test_error_rates_worked_example():
    assert stats.error_rate(10, 10000) == pytest.approx(0.001)
    assert stats.error_rate(30, 2000) == pytest.approx(0.015)


def test_regression_is_flagged():
    # stable 10/10000, canary 30/2000 -> z ~ 9.92 (hand calculated)
    z = stats.two_proportion_z(10, 10000, 30, 2000)
    assert z == pytest.approx(9.92, abs=0.05)
    assert stats.p_value_one_sided(z) < 0.001


def test_identical_rates_not_flagged():
    z = stats.two_proportion_z(10, 10000, 2, 2000)
    assert abs(z) < 0.1
    assert stats.p_value_one_sided(z) > 0.4


def test_zero_errors_no_division_error():
    assert stats.two_proportion_z(0, 1000, 0, 1000) == 0.0


def test_enough_samples():
    assert stats.enough_samples(500, 500) is True
    assert stats.enough_samples(499, 500) is False


def test_blast_radius():
    assert stats.blast_radius_percent(2000, 12000) == pytest.approx(16.667, abs=0.01)


def test_time_to_recover_400_seconds():
    assert stats.seconds_between("2026-11-29T10:00:00", "2026-11-29T10:06:40") == 400
