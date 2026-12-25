from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class MSPRTTest:
    """Mixture Sequential Probability Ratio Test (Johari et al., Always Valid Inference)."""

    alpha: float = 0.05
    tau: float = 0.05
    min_samples: int = 20

    def __post_init__(self) -> None:
        if self.min_samples < 20:
            raise ValueError("min_samples must be at least 20: the variance is estimated")
        self.n: int = 0
        self._mean: float = 0.0
        self._m2: float = 0.0
        self._max_lambda: float = 1.0

    def update(self, baseline: float, canary: float) -> float:
        diff = canary - baseline
        self.n += 1
        delta = diff - self._mean
        self._mean += delta / self.n
        self._m2 += delta * (diff - self._mean)
        return self.p_value

    @property
    def variance(self) -> float:
        if self.n < 2:
            return 1.0
        return max(self._m2 / (self.n - 1), 1e-12)

    @property
    def likelihood_ratio(self) -> float:
        if self.n < self.min_samples or self._mean <= 0.0:
            return self._max_lambda  # keep earlier evidence; an alarm is never withdrawn
        v = self.variance
        tau2 = self.tau ** 2
        denom = v + self.n * tau2
        exponent = (self.n ** 2 * tau2 * (self._mean ** 2)) / (2.0 * v * denom)
        exponent = min(exponent, 700.0)
        lr = math.sqrt(v / denom) * math.exp(exponent)
        self._max_lambda = max(self._max_lambda, lr)
        return self._max_lambda

    @property
    def p_value(self) -> float:
        return min(1.0, 1.0 / max(self.likelihood_ratio, 1.0))

    @property
    def should_alarm(self) -> bool:
        return self.p_value <= self.alpha