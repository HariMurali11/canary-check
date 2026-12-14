2000 simulated rollouts per row, up to 500 samples, lognormal latency, target false alarm rate 5%.
Each cell: share of rollouts that alarmed, and median samples when it did.

| true slowdown | peek every 20 | test once at the end | sequential (this repo) |
|---|---|---|---|
| none (false alarms) | 22.8% at 80 | 4.5% at 500 | 3.3% at 20 |
| 5% | 66.0% at 140 | 44.6% at 500 | 12.3% at 85 |
| 10% | 95.7% at 100 | 91.3% at 500 | 38.5% at 234 |
| 20% | 100.0% at 40 | 100.0% at 500 | 95.5% at 154 |
| 40% | 100.0% at 20 | 100.0% at 500 | 100.0% at 43 |
