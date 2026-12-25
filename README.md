# canary-check

Is the new release (or process setting) worse than the current one? And can you keep checking while data arrives without fooling yourself?

Running an ordinary significance test every few samples raised false alarms to **23%** in simulation, against a 5% target. This repo implements two safer options.

## Quick start

    pip install -e .
    canary examples/baseline.csv examples/canary.csv --higher-is-better throughput

Exit code 0 means promote, 1 means hold, 2 means bad input, so it can gate a pipeline.

## Methods

- **Fixed sample:** one-sided Mann-Whitney U per metric, Holm correction across metrics, and a minimum practical change (Hodges-Lehmann shift).
- **Sequential** (`SequentialSignTest`): a mixture likelihood ratio on paired comparisons. It is an e-process, so by Ville's inequality the chance of ever raising a false alarm is at most alpha, however often you look. It assumes independent, identically distributed measurements.

## Results

2000 simulated rollouts per row, up to 500 samples, lognormal latency, target false alarm rate 5%.
Each cell: share of rollouts that alarmed, and median samples when it did.

| true slowdown | peek every 20 | test once at the end | sequential (this repo) |
|---|---|---|---|
| none (false alarms) | 22.8% at 80 | 4.5% at 500 | 3.3% at 20 |
| 5% | 66.0% at 140 | 44.6% at 500 | 12.3% at 85 |
| 10% | 95.7% at 100 | 91.3% at 500 | 38.5% at 234 |
| 20% | 100.0% at 40 | 100.0% at 500 | 95.5% at 154 |
| 40% | 100.0% at 20 | 100.0% at 500 | 100.0% at 43 |

![alarms](results/alarms.png)

The trade-off is real: the sequential test keeps false alarms under control and reacts early to large slowdowns, but it only uses *which value was larger*, so it misses small slowdowns far more often than a single test at the end.

Reproduce with `python -m benchmarks.run`.

## Limitations

The command line uses the fixed-sample method; the sequential test is a library class. Simulated latency is independent lognormal, while real traffic drifts and autocorrelates.

## Further reading

Johari et al., "Always Valid Inference". Google Cloud, [Introducing Kayenta](https://cloud.google.com/blog/products/gcp/introducing-kayenta-an-open-automated-canary-analysis-tool-from-google-and-netflix).

## Development

    pip install -e '.[dev]'
    ruff check .
    pytest

## License

MIT

## Magnitude-Aware Always-Valid Inference (`v0.2`)

- **`MSPRTTest` (`canary.msprt`)**: Implements the Mixture Sequential Probability Ratio Test (Johari et al.) using Welford's online variance and a Gaussian mixture prior. Unlike `SequentialSignTest`, `MSPRTTest` uses the actual magnitude of paired latency shifts, which may detect smaller regressions sooner (not yet benchmarked). Because the variance is estimated from the data, the false-alarm bound of $\alpha$ is approximate, not guaranteed.
