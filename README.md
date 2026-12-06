# FL Audit: Blockchain-Audited Federated Learning

A federated learning simulation where every client update and global model is hashed and logged to a local blockchain each round, so contributions can be audited and tampering detected. It also measures how non-IID data hurts accuracy.

## How it works
- **Data and model:** Fashion-MNIST, a small CNN, 10 simulated clients.
- **Non-IID splits:** a Dirichlet partition (alpha=100 is near IID, 0.5 moderate skew, 0.1 severe skew).
- **Training:** FedAvg and FedProx in plain PyTorch. Each round, every client update and the new global model is hashed with SHA-256.
- **Audit layer:** a Solidity contract (`AuditLog`) on a local Hardhat chain stores each round's hashes. `chain/logger.py` writes them with web3.py, and `chain/verify.py` compares them to the saved results.
- **Cost:** about 298,000 gas per round (10 client hashes plus 1 global hash).

## Results (seed 42, 20 rounds)
| Setting | Final accuracy |
|---|---|
| Centralized | 89.54% |
| FedAvg, IID (alpha=100) | 89.20% |
| FedAvg, alpha=0.5 | 88.87% |
| FedAvg, alpha=0.1 | 84.37% |
| FedProx (mu=0.1), alpha=0.1 | 82.61% |

![comparison](figures/comparison.png)

## Tamper detection
Changing one stored client hash (round 7, client 3) makes `python chain/verify.py` report `TAMPERED` and name the round and client.

## Run it
1. `python experiments/federated.py --alpha 0.1 --rounds 20`
2. In `chain/`: `npx hardhat node` (keep it running)
3. `python chain/logger.py`, then `python chain/verify.py`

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
- The chain stores hashes of the saved logs. Model weights are not saved, so `verify.py` does not re-hash the weights themselves. Saving each update and re-hashing it is the next step.
- The Hardhat node keeps data in memory, so logged data is lost when it stops. Re-run `logger.py` to log again.
- The blockchain provides auditability and integrity, not privacy.
