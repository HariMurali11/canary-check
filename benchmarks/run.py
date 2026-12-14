"""Measure false alarms and detection speed by simulating thousands of rollouts."""
from pathlib import Path

import matplotlib
import numpy as np
from scipy.stats import mannwhitneyu

from canary import SequentialSignTest

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).parent.parent / "results"
MAX, EVERY, RUNS, ALPHA = 500, 20, 2000, 0.05


def one_run(rng, slowdown):
    """Return the sample count at which each method alarms (None if it never does)."""
    base = rng.lognormal(0, 0.5, MAX)
    new = rng.lognormal(0, 0.5, MAX) * (1 + slowdown)
    peek = next((n for n in range(EVERY, MAX + 1, EVERY)
                 if mannwhitneyu(new[:n], base[:n], alternative="greater").pvalue < ALPHA), None)
    once = MAX if mannwhitneyu(new, base, alternative="greater").pvalue < ALPHA else None
    test = SequentialSignTest(ALPHA)
    pairs = enumerate(zip(base, new, strict=True))
    seq = next((i + 1 for i, (b, c) in pairs if test.update(b, c)), None)
    return peek, once, seq


def main():
    OUT.mkdir(exist_ok=True)
    names = ["peek every 20", "test once at the end", "sequential (this repo)"]
    slowdowns = [0.0, 0.05, 0.10, 0.20, 0.40]
    rng = np.random.default_rng(0)
    table = []
    for slowdown in slowdowns:
        runs = [one_run(rng, slowdown) for _ in range(RUNS)]
        row = []
        for i in range(3):
            hits = [r[i] for r in runs if r[i] is not None]
            row.append((len(hits) / RUNS, float(np.median(hits)) if hits else None))
        table.append(row)
    lines = [f"{RUNS} simulated rollouts per row, up to {MAX} samples, lognormal latency, "
             f"target false alarm rate {ALPHA:.0%}.",
             "Each cell: share of rollouts that alarmed, and median samples when it did.", "",
             "| true slowdown | " + " | ".join(names) + " |", "|---|---|---|---|"]
    for slowdown, row in zip(slowdowns, table, strict=True):
        label = "none (false alarms)" if slowdown == 0 else f"{slowdown:.0%}"
        cells = [f"{rate:.1%}" + (f" at {n:.0f}" if n else "") for rate, n in row]
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    (OUT / "benchmark.md").write_text("\n".join(lines) + "\n")

    plt.figure(figsize=(8, 4))
    for i, name in enumerate(names):
        plt.plot([s * 100 for s in slowdowns], [row[i][0] for row in table], marker="o",
                 label=name)
    plt.axhline(ALPHA, color="grey", linestyle="--", linewidth=1)
    plt.xlabel("true slowdown (%)")
    plt.ylabel("share of rollouts that alarmed")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT / "alarms.png", dpi=150)
    print((OUT / "benchmark.md").read_text())


if __name__ == "__main__":
    main()
