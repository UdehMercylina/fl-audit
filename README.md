
## Limitations
- Results are from single runs with one seed (42) unless stated otherwise. The FedProx vs FedAvg gap at alpha=0.1 (1.76 points) may partly be noise, since centralized training varied by about 1 point between epochs. Findings are reported as "in these runs".
- FedProx was tested only with mu=0.1 and was not tuned.
- Future work: multiple seeds, mu tuning, differential privacy, secure aggregation.

## Results across seeds (alpha=0.1, 20 rounds, 10 clients)
| Strategy | Seed 42 | Seed 1 | Seed 2 | Mean |
|---|---|---|---|---|
| FedAvg | 84.37 | 86.92 | 84.91 | 85.40 |
| FedProx (mu=0.1) | 82.61 | 85.07 | 82.80 | 83.49 |

In these runs FedProx (mu=0.1, untuned) scored lower than FedAvg on all three seeds, by 1.76 to 2.11 points. Three seeds is a small sample, and results vary by about 2.5 points across seeds because the seed also changes the client data split. The earlier note about single-seed results applies to the alpha=100 and alpha=0.5 runs.
