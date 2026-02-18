"""
Gate 6: Verify PancakeSwap V3 QuoterV2 is callable on BSC Mainnet.

FIXED vs pre-prd.md spec:
  - Uses V2 struct interface: params dict, not positional args
  - Returns 4-tuple: (amountOut, sqrtPriceX96After, ticksCrossed, gasEstimate)
  - Correct QuoterV2 address from abi/addresses.json
"""
import json, os, sys
from pathlib import Path
from web3 import Web3

BASE = Path(__file__).parent.parent

def load_env():
    p = BASE / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()

abi_dir = BASE / "abi"
if not (abi_dir / "quoter_v3.json").exists():
    print("Gate 6 FAILED: abi/quoter_v3.json not found. Run gate5_write_abis.py first.")
    sys.exit(1)

addrs      = json.loads((abi_dir / "addresses.json").read_text())
quoter_abi = json.loads((abi_dir / "quoter_v3.json").read_text())

rpc = os.environ.get("BSC_RPC_URL", "https://bsc-dataseed.binance.org/")
w3  = Web3(Web3.HTTPProvider(rpc, request_kwargs={"timeout": 10}))

WBNB   = w3.to_checksum_address(addrs["WBNB"])
CAKE   = w3.to_checksum_address(addrs["CAKE"])
QUOTER = w3.to_checksum_address(addrs["QUOTER_V3"])

quoter = w3.eth.contract(address=QUOTER, abi=quoter_abi)

print(f"[INFO] QuoterV2: {QUOTER}")
print(f"[INFO] RPC:      {rpc}")
print()

amount_in = w3.to_wei(0.01, "ether")  # 0.01 BNB test
success   = False

for fee in [500, 2500, 10000]:
    try:
        # V2 struct call — returns (amountOut, sqrtPriceX96After, ticksCrossed, gasEst)
        result = quoter.functions.quoteExactInputSingle({
            "tokenIn":           WBNB,
            "tokenOut":          CAKE,
            "amountIn":          amount_in,
            "fee":               fee,
            "sqrtPriceLimitX96": 0,
        }).call()
        cake_out = result[0] / 1e18
        print(f"  [OK] fee={fee:5d}: 0.01 BNB → {cake_out:.4f} CAKE  "
              f"(gas est: {result[3]:,})")
        success = True
    except Exception as e:
        print(f"  [--] fee={fee:5d}: {str(e)[:80]}")

print()
if not success:
    print("Gate 6 FAILED: Quoter returned no valid quote on any fee tier.")
    print("Possible causes:")
    print("  - Quoter address wrong (check abi/addresses.json QUOTER_V3)")
    print("  - RPC connectivity issue (re-run gate3)")
    sys.exit(1)

print("Gate 6 PASSED. QuoterV2 is callable. Live prices confirmed.")
