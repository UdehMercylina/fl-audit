import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import torch
from torch.utils.data import DataLoader
from torchvision import datasets, transforms
from models.cnn import SmallCNN

torch.manual_seed(42)
device = "cpu"
EPOCHS = 10

tfm = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.2860,), (0.3530,))])
train = datasets.FashionMNIST("data/raw", train=True, download=True, transform=tfm)
test = datasets.FashionMNIST("data/raw", train=False, download=True, transform=tfm)
train_loader = DataLoader(train, batch_size=64, shuffle=True)
test_loader = DataLoader(test, batch_size=256)

model = SmallCNN().to(device)
opt = torch.optim.SGD(model.parameters(), lr=0.05, momentum=0.9)
loss_fn = torch.nn.CrossEntropyLoss()


def evaluate():
    model.eval()
    correct = 0
    with torch.no_grad():
        for x, y in test_loader:
            correct += (model(x).argmax(1) == y).sum().item()
    return correct / len(test)


history = []
for epoch in range(1, EPOCHS + 1):
    model.train()
    t0 = time.time()
    for x, y in train_loader:
        opt.zero_grad()
        loss_fn(model(x), y).backward()
        opt.step()
    acc = evaluate()
    history.append(acc)
    print(f"epoch {epoch:2d} | test acc {acc:.4f} | {time.time() - t0:.0f}s")

os.makedirs("results", exist_ok=True)
json.dump({"final_acc": history[-1], "history": history}, open("results/centralized.json", "w"))
print("Saved results/centralized.json")
