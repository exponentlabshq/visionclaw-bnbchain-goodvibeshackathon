"""Gate 3: Verify BSC Mainnet RPC connectivity and write working endpoint to .env."""
import os, sys
from pathlib import Path
from web3 import Web3

ENV_PATH = Path(__file__).parent.parent / ".env"

BSC_MAINNET_RPCS = [
    "https://bsc-dataseed.binance.org/",
    "https://bsc-dataseed1.binance.org/",
    "https://bsc-dataseed2.binance.org/",
    "https://bsc-dataseed3.binance.org/",
]


def load_env():
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()


def write_rpc_to_env(rpc: str):
    content = ENV_PATH.read_text() if ENV_PATH.exists() else ""
    lines = content.splitlines()
    new_lines, written = [], False
    for line in lines:
        if line.startswith("BSC_RPC_URL="):
            new_lines.append(f"BSC_RPC_URL={rpc}")
            written = True
        else:
            new_lines.append(line)
    if not written:
        new_lines.append(f"BSC_RPC_URL={rpc}")
    ENV_PATH.write_text("\n".join(new_lines) + "\n")


load_env()
current_rpc = os.environ.get("BSC_RPC_URL", "")
candidates = ([current_rpc] if current_rpc else []) + BSC_MAINNET_RPCS

working = None
for rpc in candidates:
    if not rpc:
        continue
    try:
        w3 = Web3(Web3.HTTPProvider(rpc, request_kwargs={"timeout": 5}))
        if w3.is_connected():
            block = w3.eth.block_number
            chain = w3.eth.chain_id
            if chain == 56 and block > 0:
                print(f"[OK] {rpc}")
                print(f"     Block: {block:,} | Chain ID: {chain} (BSC Mainnet)")
                working = rpc
                break
    except Exception as e:
        print(f"[SKIP] {rpc}: {str(e)[:60]}")

if not working:
    print("Gate 3 FAILED: No BSC Mainnet RPC reachable.")
    sys.exit(1)

write_rpc_to_env(working)
print(f"[OK] BSC_RPC_URL written to .env")
print("Gate 3 PASSED.")
