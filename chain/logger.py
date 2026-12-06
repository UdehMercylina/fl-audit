import sys, os, json, time, argparse
from web3 import Web3

p = argparse.ArgumentParser()
p.add_argument("--results", default="results/fed_fedavg_alpha100.0.json")
p.add_argument("--out", default="results/chain_state.json")
args = p.parse_args()

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
art = json.load(open(os.path.join(root, "chain/artifacts/contracts/AuditLog.sol/AuditLog.json")))

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))
assert w3.is_connected(), "Cannot reach the local chain. Is `npx hardhat node` running?"
acct = w3.eth.accounts[0]

contract = w3.eth.contract(abi=art["abi"], bytecode=art["bytecode"])
rcpt = w3.eth.wait_for_transaction_receipt(contract.constructor().transact({"from": acct}))
audit = w3.eth.contract(address=rcpt.contractAddress, abi=art["abi"])
print("Contract deployed at", rcpt.contractAddress)

data = json.load(open(args.results))
rounds_out = []
for entry in data["log"]:
    hashes = [bytes.fromhex(h) for h in entry["client_hashes"]]
    gh = bytes.fromhex(entry["global_hash"])
    t0 = time.time()
    tx = audit.functions.logRound(entry["round"], hashes, gh).transact({"from": acct})
    r = w3.eth.wait_for_transaction_receipt(tx)
    rounds_out.append({"round": entry["round"], "gas": r.gasUsed, "seconds": round(time.time() - t0, 4)})
    print(f"round {entry['round']:2d} logged | gas {r.gasUsed} | block {r.blockNumber}")

json.dump({"address": rcpt.contractAddress, "results": args.results, "rounds": rounds_out},
          open(args.out, "w"), indent=2)
print("Saved", args.out)
