"""Fixed-sample comparison: run once, after all the data is in."""
from dataclasses import dataclass

import numpy as np
from scipy.stats import mannwhitneyu


@dataclass(frozen=True)
class MetricReport:
    name: str
    shift: float      # Hodges-Lehmann estimate of canary minus baseline, "worse" positive
    relative: float   # shift divided by the baseline median
    p_value: float    # Holm-adjusted across all metrics
    verdict: str      # pass, fail or no-data


def holm(p_values):
    """Holm step-down adjustment: controls the chance of any false alarm across metrics."""
    order = np.argsort(p_values)
    adjusted, running = [0.0] * len(p_values), 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p_values) - rank) * p_values[i])
        adjusted[i] = min(1.0, running)
    return adjusted


def analyze(baseline, canary, higher_is_better=(), alpha=0.05, tolerance=0.02, minimum=8):
    """A metric fails only if it is worse beyond chance AND by more than `tolerance`."""
    usable, skipped = [], []
    for name, values in baseline.items():
        base = np.asarray(values, float)
        new = np.asarray(canary.get(name, []), float)
        base, new = base[np.isfinite(base)], new[np.isfinite(new)]
        if len(base) < minimum or len(new) < minimum:
            skipped.append(MetricReport(name, float("nan"), float("nan"), 1.0, "no-data"))
            continue
        sign = -1.0 if name in higher_is_better else 1.0
        shift = float(np.median(sign * (new[:, None] - base[None, :])))
        scale = abs(float(np.median(base)))
        if scale:
            relative = shift / scale
        else:
            relative = 0.0 if shift == 0 else float(np.sign(shift)) * np.inf
        p = float(mannwhitneyu(sign * new, sign * base, alternative="greater").pvalue)
        usable.append((name, shift, relative, p))
    adjusted_ps = holm([u[3] for u in usable])
    reports = [
        MetricReport(name, shift, relative, adjusted,
                     "fail" if adjusted < alpha and relative > tolerance else "pass")
        for (name, shift, relative, _), adjusted in zip(usable, adjusted_ps, strict=True)
    ]
    return reports + skipped
