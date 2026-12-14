"""A test you can check after every observation without inflating false alarms.

Pair the i-th canary measurement with the i-th baseline measurement and ask whether the
canary was worse. With no real difference that happens with probability at most 1/2.
The statistic is the likelihood ratio against 1/2, averaged over every worse-than-chance
probability in (1/2, 1). It is an e-process, so by Ville's inequality the chance that it
EVER reaches 1/alpha when nothing changed is at most alpha.
"""
import math

from scipy.special import betainc, betaln


class SequentialSignTest:
    def __init__(self, alpha=0.05):
        if not 0 < alpha < 1:
            raise ValueError("alpha must be between 0 and 1")
        self.alpha = alpha
        self.worse = 0
        self.total = 0
        self.alarmed = False

    @property
    def log_evidence(self):
        a, b = self.worse + 1, self.total - self.worse + 1
        upper = 1.0 - betainc(a, b, 0.5)  # posterior mass above 1/2
        if upper <= 0:
            return -math.inf
        return (self.total + 1) * math.log(2) + betaln(a, b) + math.log(upper)

    def update(self, baseline, canary, higher_is_better=False):
        """Add one pair and return True once a regression has been detected."""
        if canary != baseline:  # ties carry no information about direction
            self.total += 1
            self.worse += (canary < baseline) if higher_is_better else (canary > baseline)
            if self.log_evidence >= -math.log(self.alpha):
                self.alarmed = True
        return self.alarmed
