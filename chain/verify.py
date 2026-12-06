import os, json, argparse
from web3 import Web3

p = argparse.ArgumentParser()
p.add_argument("--results", default=None, help="result file to check (default: the one that was logged)")
p.add_argument("--state", default="results/chain_state.json")
args = p.parse_args()

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
art = json.load(open(os.path.join(root, "chain/artifacts/contracts/AuditLog.sol/AuditLog.json")))
state = json.load(open(args.state))
path = args.results or state["results"]

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))
assert w3.is_connected(), "Cannot reach the local chain. Is `npx hardhat node` running?"
audit = w3.eth.contract(address=state["address"], abi=art["abi"])

data = json.load(open(path))
problems = []
for entry in data["log"]:
    r = entry["round"]
    if bytes(audit.functions.globalModel(r).call()).hex() != entry["global_hash"]:
        problems.append(f"round {r}: global model hash does not match the chain")
    if audit.functions.clientCount(r).call() != len(entry["client_hashes"]):
        problems.append(f"round {r}: number of client updates does not match the chain")
        continue
    for i, h in enumerate(entry["client_hashes"]):
        if bytes(audit.functions.clientUpdate(r, i).call()).hex() != h:
            problems.append(f"round {r}: client {i} update hash does not match the chain")

print("Checked", path)
if problems:
    print("TAMPERED:")
    for line in problems:
        print("  -", line)
else:
    print(f"OK: all {len(data['log'])} rounds match the chain")
