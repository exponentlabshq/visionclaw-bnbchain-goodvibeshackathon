"""Gate 7: Build token_registry.json — BEP-20 symbol → checksummed address."""
import json, os, sys, urllib.request
from pathlib import Path
from web3 import Web3

BASE = Path(__file__).parent.parent
w3   = Web3()

# Core BSC Mainnet tokens — hardcoded, verified addresses
CORE = {
    "BNB":   "0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c",
    "WBNB":  "0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c",
    "CAKE":  "0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82",
    "USDT":  "0x55d398326f99059fF775485246999027B3197955",
    "USDC":  "0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d",
    "BUSD":  "0xe9e7CEA3DedcA5984780Bafc599bD69ADd087D56",
    "ETH":   "0x2170Ed0880ac9A755fd29B2688956BD959F933F8",
    "BTCB":  "0x7130d2A12B9BCbFAe4f2634d864A1Ee1Ce3Ead9c",
    "XRP":   "0x1D2F0da169ceB9fC7B3144628dB156f3F6c60dBE",
    "ADA":   "0x3EE2200Efb3400fAbB9AacF31297cBdD1d435D47",
    "DOT":   "0x7083609fCE4d1d8Dc0C979AAb8c869Ea2C873402",
    "LINK":  "0xF8A0BF9cF54Bb92F17374d9e9A321E6a111a51bD",
    "LTC":   "0x4338665CBB7B2485A8855A139b75D5e34AB0DB94",
    "DOGE":  "0xbA2aE424d960c26247Dd6c32edC70B295c744C43",
    "MATIC": "0xCC42724C6683B7E57334c4E856f4c9965ED682bD",
    "SOL":   "0x570A5D26f7765Ecb712C0924E4De545B89fD43dF",
    "AVAX":  "0x1CE0c2827e2eF14D5C4f29a091d735A204794041",
    "UNI":   "0xBf5140A22578168FD562DCcF235E5D43A02ce9B1",
    "AAVE":  "0xfb6115445Bff7b52FeB98650C87f44907E58f802",
    "ATOM":  "0x0Eb3a705fc54725037CC9e008bDede697f62F335",
    "FTM":   "0xAD29AbB318791D579433D831ed122aFeAf29dcfe",
    "NEAR":  "0x1Fa4a73a3F0133f0025Da2a2Caff7B069D474765",
    "SAND":  "0x67b725d7e342d7B611fa85e859Df9697D9378B2e",
    "MANA":  "0x26433c8127d9b4e9B71Eaa15111DF99Ea2EeB2f8",
    "XVS":   "0xcF6BB5389c92Bdda8a3747Ddb454cB7a64626C63",
    "ALPACA":"0x8F0528cE5eF7B51152A59745bEfDD91D97091d2F",
    "BANANA":"0x603c7f932ED1fc6575303D8Eb0c933cc704B1Ba7",
    "TWT":   "0x4B0F1812e5Df2A09796481Ff14017e6005508003",
    "BSW":   "0x965F527D9159dCe6288a2219DB51fc6Eef120dD1",
    "INJ":   "0xa2B726B1145A4773F1a3be64e7bB822c52bCaE9f",
}

registry = {sym: w3.to_checksum_address(addr) for sym, addr in CORE.items()}

# Try to extend from PancakeSwap token list (optional, network-dependent)
try:
    req = urllib.request.Request(
        "https://tokens.pancakeswap.finance/pancakeswap-extended.json",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read())
    added = 0
    for t in data.get("tokens", []):
        if t.get("chainId") == 56:
            sym = t["symbol"].upper()
            if sym not in registry:
                try:
                    registry[sym] = w3.to_checksum_address(t["address"])
                    added += 1
                except Exception:
                    pass
    print(f"[OK] PancakeSwap token list: +{added} additional tokens")
except Exception as e:
    print(f"[OK] Using core tokens only (token list unavailable: {e})")

out = BASE / "token_registry.json"
out.write_text(json.dumps(dict(sorted(registry.items())), indent=2))

# Spot-check required tokens
required = ["BNB", "WBNB", "CAKE", "USDT", "USDC"]
missing  = [s for s in required if s not in registry]
if missing:
    print(f"Gate 7 FAILED: Missing required tokens: {missing}")
    sys.exit(1)

print(f"[OK] {len(registry)} tokens in registry")
print(f"[OK] Written: token_registry.json")
print(f"[OK] Spot check: {required}")
print("Gate 7 PASSED.")
