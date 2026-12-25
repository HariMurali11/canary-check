import numpy as np

from canary.msprt import MSPRTTest


def test_msprt_detects_clear_regression() -> None:
    rng = np.random.default_rng(42)
    test = MSPRTTest(alpha=0.05, tau=0.1, min_samples=20)
    for _ in range(100):
        base = float(rng.normal(1.0, 0.1))
        canary = float(rng.normal(1.25, 0.1))
        test.update(base, canary)
    assert test.should_alarm
    assert test.p_value <= 0.05


def test_msprt_holds_on_identical_distribution() -> None:
    rng = np.random.default_rng(7)
    test = MSPRTTest(alpha=0.05, tau=0.05, min_samples=20)
    for _ in range(150):
        base = float(rng.normal(1.0, 0.1))
        canary = float(rng.normal(1.0, 0.1))
        test.update(base, canary)
    assert not test.should_alarm


def test_msprt_alarm_is_not_withdrawn() -> None:
    test = MSPRTTest()
    for i in range(30):
        test.update(0.0, 0.1 + 0.001 * (i % 3))
    assert test.should_alarm
    for _ in range(100):
        test.update(0.0, -0.2)
    assert test.should_alarm
