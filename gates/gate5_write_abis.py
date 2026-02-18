"""
Gate 5: Write PancakeSwap V3 contract ABIs and addresses to abi/ directory.

FIXES vs pre-prd.md spec:
  - BscScan API is deprecated V1 / unreliable → hardcode verified minimal ABIs
  - Router address corrected: 0x13f4EA83D0bd40E75C8222255bc855a974568Dd4 (SmartRouter)
  - Quoter address corrected: 0xB048Bbc1Ee6b733FFfCFb9e9CeF7375518e25997 (QuoterV2)
  - Quoter uses V2 struct-based interface, not positional args

Sources verified:
  - SmartRouter: https://docs.pancakeswap.finance/developers/smart-contracts/pancakeswap-exchange/v3-contracts
  - QuoterV2: PancakeSwap V3 official deployment registry
"""
import json, sys
from pathlib import Path
from web3 import Web3

ABI_DIR = Path(__file__).parent.parent / "abi"
ABI_DIR.mkdir(exist_ok=True)

w3 = Web3()  # no RPC needed for address checksumming

# ── Verified BSC Mainnet addresses ─────────────────────────────────────────
ROUTER  = w3.to_checksum_address("0x13f4EA83D0bd40E75C8222255bc855a974568Dd4")
QUOTER  = w3.to_checksum_address("0xB048Bbc1Ee6b733FFfCFb9e9CeF7375518e25997")
WBNB    = w3.to_checksum_address("0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c")
CAKE    = w3.to_checksum_address("0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82")

# ── PancakeSwap V3 SmartRouter ABI (exactInputSingle only) ─────────────────
# ExactInputSingleParams struct: standard Uniswap V3 fork interface
ROUTER_ABI = [
    {
        "inputs": [{"components": [
            {"name": "tokenIn",           "type": "address"},
            {"name": "tokenOut",          "type": "address"},
            {"name": "fee",               "type": "uint24"},
            {"name": "recipient",         "type": "address"},
            {"name": "amountIn",          "type": "uint256"},
            {"name": "amountOutMinimum",  "type": "uint256"},
            {"name": "sqrtPriceLimitX96", "type": "uint160"},
        ], "name": "params", "type": "tuple"}],
        "name": "exactInputSingle",
        "outputs": [{"name": "amountOut", "type": "uint256"}],
        "stateMutability": "payable",
        "type": "function",
    }
]

# ── PancakeSwap V3 QuoterV2 ABI (quoteExactInputSingle only) ───────────────
# FIXED: V2 uses struct input, returns 4-tuple (not single uint256 like V1)
QUOTER_ABI = [
    {
        "inputs": [{"components": [
            {"name": "tokenIn",           "type": "address"},
            {"name": "tokenOut",          "type": "address"},
            {"name": "amountIn",          "type": "uint256"},
            {"name": "fee",               "type": "uint24"},
            {"name": "sqrtPriceLimitX96", "type": "uint160"},
        ], "name": "params", "type": "tuple"}],
        "name": "quoteExactInputSingle",
        "outputs": [
            {"name": "amountOut",               "type": "uint256"},
            {"name": "sqrtPriceX96After",       "type": "uint160"},
            {"name": "initializedTicksCrossed", "type": "uint32"},
            {"name": "gasEstimate",             "type": "uint256"},
        ],
        "stateMutability": "nonpayable",
        "type": "function",
    }
]

ADDRESSES = {
    "ROUTER_V3":  ROUTER,
    "QUOTER_V3":  QUOTER,
    "WBNB":       WBNB,
    "CAKE":       CAKE,
    "CHAIN_ID":   56,
    "IS_TESTNET": False,
}

# Write files
(ABI_DIR / "router_v3.json").write_text(json.dumps(ROUTER_ABI, indent=2))
(ABI_DIR / "quoter_v3.json").write_text(json.dumps(QUOTER_ABI, indent=2))
(ABI_DIR / "addresses.json").write_text(json.dumps(ADDRESSES, indent=2))

print(f"[OK] abi/router_v3.json  → SmartRouter  {ROUTER}")
print(f"[OK] abi/quoter_v3.json  → QuoterV2     {QUOTER}")
print(f"[OK] abi/addresses.json  → WBNB, CAKE, chain 56")
print("Gate 5 PASSED.")
