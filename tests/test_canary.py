import math
import random

import pytest
from scipy.integrate import quad

from canary import SequentialSignTest, analyze, holm
from canary.__main__ import main

BASE = {"latency": [100 + i % 7 for i in range(40)]}


def test_regression_fails_and_improvement_passes():
    assert analyze(BASE, {"latency": [v * 1.2 for v in BASE["latency"]]})[0].verdict == "fail"
    assert analyze(BASE, {"latency": [v * 0.8 for v in BASE["latency"]]})[0].verdict == "pass"


def test_direction_and_missing_data():
    lower = {"latency": [v * 0.8 for v in BASE["latency"]]}
    assert analyze(BASE, lower, higher_is_better={"latency"})[0].verdict == "fail"
    assert analyze(BASE, {})[0].verdict == "no-data"


def test_holm_matches_a_worked_example():
    assert holm([0.01, 0.04, 0.03, 0.005]) == pytest.approx([0.03, 0.06, 0.06, 0.02])


@pytest.mark.parametrize("worse,total", [(0, 0), (3, 4), (20, 30), (5, 40)])
def test_evidence_matches_numerical_integration(worse, total):
    test = SequentialSignTest()
    test.worse, test.total = worse, total
    area, _ = quad(lambda p: 2 * p**worse * (1 - p) ** (total - worse) / 0.5**total, 0.5, 1)
    assert test.log_evidence == pytest.approx(math.log(area), rel=1e-6)


def test_false_alarm_rate_stays_below_alpha_despite_constant_checking():
    rng = random.Random(0)
    alarms = 0
    for _ in range(1000):
        test = SequentialSignTest(alpha=0.05)
        for _ in range(200):
            test.update(rng.random(), rng.random())
        alarms += test.alarmed
    assert alarms / 1000 <= 0.05


def test_command_line_exit_codes(capsys):
    assert main(["examples/baseline.csv", "examples/canary.csv",
                 "--higher-is-better", "throughput"]) == 1
    assert "HOLD" in capsys.readouterr().out
    assert main(["examples/baseline.csv", "examples/baseline.csv"]) == 0
    assert main(["missing.csv", "missing.csv"]) == 2
