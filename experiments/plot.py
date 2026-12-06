import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

runs = [
    ("results/fed_fedavg_alpha100.0.json", "FedAvg, IID (alpha=100)"),
    ("results/fed_fedavg_alpha0.5.json", "FedAvg, moderate non-IID (alpha=0.5)"),
    ("results/fed_fedavg_alpha0.1.json", "FedAvg, severe non-IID (alpha=0.1)"),
    ("results/fed_fedprox_alpha0.1.json", "FedProx, severe non-IID (alpha=0.1)"),
]

central = json.load(open("results/centralized.json"))["final_acc"]

plt.figure(figsize=(9, 5.5))
print(f"{'setting':42s} final   best    rounds to 85%")
print(f"{'Centralized':42s} {central:.4f}")
for path, label in runs:
    h = json.load(open(path))["history"]
    first85 = next((i + 1 for i, a in enumerate(h) if a >= 0.85), None)
    print(f"{label:42s} {h[-1]:.4f}  {max(h):.4f}  {first85}")
    plt.plot(range(1, len(h) + 1), h, label=label)

plt.axhline(central, color="black", linestyle="--", label=f"Centralized ({central:.3f})")
plt.xlabel("Communication round")
plt.ylabel("Test accuracy")
plt.title("Federated learning on Fashion-MNIST: effect of non-IID data")
plt.ylim(0.5, 0.95)
plt.grid(alpha=0.3)
plt.legend(loc="lower right")
plt.tight_layout()
os.makedirs("figures", exist_ok=True)
plt.savefig("figures/comparison.png", dpi=150)
print("Saved figures/comparison.png")
