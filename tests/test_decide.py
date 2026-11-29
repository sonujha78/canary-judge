from judge.decide import *

R = Rules()
STABLE = Side(up=True, n=10000, errors=10, p95=0.05, p99=0.08)


def run(canary):
    d = decide(evaluate(STABLE, canary, R))
    return d, gate_code(d)


def test_healthy_promotes():
    assert run(Side(True, 2000, 2, 0.05, 0.09)) == (PROMOTE, 0)


def test_noisy_but_healthy_not_rolled_back():
    assert run(Side(True, 2000, 3, 0.06, 0.10)) == (PROMOTE, 0)


def test_error_regression_rolls_back():
    assert run(Side(True, 2000, 30, 0.05, 0.09)) == (ROLLBACK, 2)


def test_p99_regression_rolls_back_even_if_p95_fine():
    assert run(Side(True, 2000, 2, 0.05, 1.0)) == (ROLLBACK, 2)


def test_no_traffic_is_inconclusive_never_promote():
    assert run(Side(True, 0, 0, 0.0, 0.0)) == (INCONCLUSIVE, 1)


def test_crash_loop_rolls_back_without_samples():
    assert run(Side(False, 0, 0, 0.0, 0.0)) == (ROLLBACK, 2)


def test_memory_leak_rolls_back():
    assert run(Side(True, 2000, 2, 0.05, 0.09, mem=50 * 1024 * 1024)) == (ROLLBACK, 2)
