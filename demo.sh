#!/bin/bash
cd ~/fl-audit
source .venv/bin/activate

echo "=== 1. Log every round's hashes on the blockchain ==="
python chain/logger.py
read -p "Press Enter to continue..."

echo ""
echo "=== 2. Verify the saved results against the chain (should be OK) ==="
python chain/verify.py
read -p "Press Enter to continue..."

echo ""
echo "=== 3. Tamper with one client hash in round 7 (in a copy) ==="
python - << 'PY'
import json
d = json.load(open("results/fed_fedavg_alpha100.0.json"))
h = d["log"][6]["client_hashes"][3]
d["log"][6]["client_hashes"][3] = ("a" if h[0] != "a" else "b") + h[1:]
json.dump(d, open("results/tampered_copy.json", "w"))
print("Changed round 7, client 3")
PY
read -p "Press Enter to verify the tampered copy..."

echo ""
echo "=== 4. Verify the tampered copy (should say TAMPERED) ==="
python chain/verify.py --results results/tampered_copy.json
rm results/tampered_copy.json
