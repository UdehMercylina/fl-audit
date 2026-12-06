import sys, os, json, time, argparse, hashlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset
from torchvision import datasets
from models.cnn import SmallCNN
from data.partition import dirichlet_partition

p = argparse.ArgumentParser()
p.add_argument("--alpha", type=float, default=100.0)
p.add_argument("--clients", type=int, default=10)
p.add_argument("--rounds", type=int, default=20)
p.add_argument("--local-epochs", type=int, default=1)
p.add_argument("--strategy", choices=["fedavg", "fedprox"], default="fedavg")
p.add_argument("--mu", type=float, default=0.1)
p.add_argument("--lr", type=float, default=0.01)
p.add_argument("--seed", type=int, default=42)
args = p.parse_args()

torch.manual_seed(args.seed)
torch.set_num_threads(4)


def load(train):
    ds = datasets.FashionMNIST("data/raw", train=train, download=True)
    x = (ds.data.float() / 255 - 0.2860) / 0.3530
    return x.unsqueeze(1), ds.targets


def state_hash(sd):
    h = hashlib.sha256()
    for k in sorted(sd.keys()):
        h.update(k.encode())
        h.update(sd[k].cpu().numpy().tobytes())
    return h.hexdigest()


def evaluate(model, x, y):
    model.eval()
    correct = 0
    with torch.no_grad():
        for i in range(0, len(x), 1000):
            correct += (model(x[i:i + 1000]).argmax(1) == y[i:i + 1000]).sum().item()
    return correct / len(x)


def local_train(model, global_sd, loader, epochs, lr, mu):
    model.load_state_dict(global_sd)
    model.train()
    gparams = [q.detach().clone() for q in model.parameters()]
    opt = torch.optim.SGD(model.parameters(), lr=lr, momentum=0.9)
    loss_fn = torch.nn.CrossEntropyLoss()
    for _ in range(epochs):
        for xb, yb in loader:
            opt.zero_grad()
            loss_fn(model(xb), yb).backward()
            if mu > 0:  # FedProx: pull weights toward the global model
                for q, g in zip(model.parameters(), gparams):
                    q.grad.add_(q.detach() - g, alpha=mu)
            opt.step()
    return {k: v.detach().clone() for k, v in model.state_dict().items()}


x_train, y_train = load(True)
x_test, y_test = load(False)
parts = dirichlet_partition(y_train.numpy(), args.clients, args.alpha, args.seed)

print(f"strategy={args.strategy} alpha={args.alpha} clients={args.clients} rounds={args.rounds}")
for i, idx in enumerate(parts):
    counts = np.bincount(y_train[idx].numpy(), minlength=10)
    print(f"client {i}: {len(idx):5d} samples | per-class {counts.tolist()}")

loaders = [
    DataLoader(TensorDataset(x_train[idx], y_train[idx]), batch_size=64, shuffle=True)
    for idx in parts
]
sizes = np.array([len(idx) for idx in parts], dtype=np.float64)
weights = sizes / sizes.sum()

model = SmallCNN()
global_sd = {k: v.clone() for k, v in model.state_dict().items()}
mu = args.mu if args.strategy == "fedprox" else 0.0

history, log = [], []
for rnd in range(1, args.rounds + 1):
    t0 = time.time()
    updates, client_hashes = [], []
    for c in range(args.clients):
        sd = local_train(model, global_sd, loaders[c], args.local_epochs, args.lr, mu)
        updates.append(sd)
        client_hashes.append(state_hash(sd))
    global_sd = {k: sum(w * u[k] for w, u in zip(weights, updates)) for k in global_sd}
    model.load_state_dict(global_sd)
    acc = evaluate(model, x_test, y_test)
    history.append(acc)
    log.append({"round": rnd, "client_hashes": client_hashes, "global_hash": state_hash(global_sd)})
    print(f"round {rnd:2d} | test acc {acc:.4f} | {time.time() - t0:.0f}s")

os.makedirs("results", exist_ok=True)
name = f"results/fed_{args.strategy}_alpha{args.alpha}_mu{mu}_seed{args.seed}.json"
json.dump({"config": vars(args), "history": history, "final_acc": history[-1], "log": log},
          open(name, "w"))
print("Saved", name)
