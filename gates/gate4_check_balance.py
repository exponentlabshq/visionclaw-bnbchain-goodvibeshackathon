"""Gate 4: Confirm wallet has enough BNB to proceed (mainnet)."""
import os, sys, time
from pathlib import Path
from web3 import Web3
from eth_account import Account

MIN_BNB = 0.015  # minimum to proceed (covers gas + a test swap)

def load_env():
    p = Path(__file__).parent.parent / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
key = os.environ.get("BSC_PRIVATE_KEY", "")
rpc = os.environ.get("BSC_RPC_URL", "https://bsc-dataseed.binance.org/")

if not key:
    print("Gate 4 FAILED: BSC_PRIVATE_KEY not in .env — run Gate 1 first.")
    sys.exit(1)

account = Account.from_key(key)
w3 = Web3(Web3.HTTPProvider(rpc, request_kwargs={"timeout": 8}))

print(f"[INFO] Address: {account.address}")
print(f"[INFO] Network: BSC Mainnet (chain {w3.eth.chain_id})")
print(f"[INFO] Minimum required: {MIN_BNB} BNB")
print(f"[INFO] BscScan: https://bscscan.com/address/{account.address}")
print(f"[INFO] Polling every 10s... (Ctrl+C to stop)")
print()

for attempt in range(60):  # 10 minutes max
    try:
        balance_wei = w3.eth.get_balance(account.address)
        balance_bnb = float(w3.from_wei(balance_wei, "ether"))
        status = "✓" if balance_bnb >= MIN_BNB else "…"
        print(f"  [{status}] Balance: {balance_bnb:.6f} BNB", end="\r", flush=True)
        if balance_bnb >= MIN_BNB:
            print()
            print(f"[OK] Balance confirmed: {balance_bnb:.6f} BNB")
            print("Gate 4 PASSED.")
            sys.exit(0)
    except Exception as e:
        print(f"  [ERR] {e}", end="\r", flush=True)
    time.sleep(10)

print()
print(f"Gate 4 TIMED OUT after 10 minutes.")
print(f"Send BNB to: {account.address}")
sys.exit(1)
