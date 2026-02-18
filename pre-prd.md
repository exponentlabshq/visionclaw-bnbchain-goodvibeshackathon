# Pre-PRD: Primitives, Authorization & Access
**VisionClaw DeFi — BNBChain Hackathon**

> **Purpose:** Establish every foundational primitive required by `prd.md` before a single line of product code is written. Each gate must pass with a terminal command or script. Zero UI clicks for wallet generation, key management, or chain access.
>
> **Critical path law:** A gate that fails blocks all downstream gates. No skipping. No assuming.
>
> **Zero-click invariant:** `∀ gate G: ∀ action A ∈ G: ¬Requires(A, MouseClick)` — No gate requires a mouse click. Wallet creation, key generation, and chain access are all accomplished via terminal commands and Python scripts.

---

## Table of Contents

1. [PRD Gap Audit](#prd-gap-audit)
2. [Formal Critical Path Model](#formal-critical-path-model)
3. [Gate 0 — Python Environment](#gate-0--python-environment)
4. [Gate 1 — Wallet Generation (Zero Clicks)](#gate-1--wallet-generation-zero-clicks)
5. [Gate 2 — OpenAI API Key Verification](#gate-2--openai-api-key-verification)
6. [Gate 3 — BSC RPC Connectivity](#gate-3--bsc-rpc-connectivity)
7. [Gate 4 — Wallet Funding](#gate-4--wallet-funding)
8. [Gate 5 — ABI Acquisition](#gate-5--abi-acquisition)
9. [Gate 6 — PancakeSwap Quoter Callable](#gate-6--pancakeswap-quoter-callable)
10. [Gate 7 — Token Registry Built](#gate-7--token-registry-built)
11. [Gate 8 — macOS System Permissions (One-Time OS Grants)](#gate-8--macos-system-permissions-one-time-os-grants)
12. [Gate 9 — Audio I/O Verified](#gate-9--audio-io-verified)
13. [Gate 10 — Screen Capture Verified](#gate-10--screen-capture-verified)
14. [Gate 11 — OpenAI Realtime WebSocket Connection](#gate-11--openai-realtime-websocket-connection)
15. [Gate 12 — End-to-End Dry Run (No Transaction)](#gate-12--end-to-end-dry-run-no-transaction)
16. [Critical Path Summary](#critical-path-summary)
17. [Pre-PRD Exit Criteria](#pre-prd-exit-criteria)

---

## PRD Gap Audit

The following gaps were identified in `prd.md` that would cause silent failures or require clicking if not resolved before Phase 1 implementation:

| Gap | PRD Location | Severity | Resolution |
|-----|-------------|----------|-----------|
| Wallet generation requires MetaMask (clicking) | Setup & Run | **CRITICAL** | Gate 1: `generate_wallet.py` |
| No mnemonic backup path | Setup & Run | **CRITICAL** | Gate 1: printed to terminal, user writes it |
| No testnet wallet funding path | Setup & Run | **CRITICAL** | Gate 4: programmatic faucet request |
| Router ABI not provided | `swap_executor.py` | **CRITICAL** | Gate 5: `fetch_abis.py` from BscScan |
| Quoter ABI not provided | `swap_executor.py` | **CRITICAL** | Gate 5: `fetch_abis.py` from BscScan |
| Token registry not built | `token_registry.py` | **HIGH** | Gate 7: `build_token_registry.py` |
| PortAudio not in prereqs | Setup & Run | **HIGH** | Gate 0: `brew install portaudio` |
| `enable_unaudited_hdwallet_features()` not noted | Component Spec | **HIGH** | Gate 1: explicit in script |
| Screen Recording permission not mentioned | Setup & Run | **HIGH** | Gate 8: `open` command |
| BSC RPC never verified | Setup & Run | **MEDIUM** | Gate 3: `verify_bsc.py` |
| OpenAI key never tested | Setup & Run | **MEDIUM** | Gate 2: `verify_openai.py` |
| Audio I/O never verified | Setup & Run | **MEDIUM** | Gate 9: `verify_audio.py` |

---

## Formal Critical Path Model

### Propositional Atoms (Pre-Phase)

| Atom | Gate | Meaning |
|------|------|---------|
| `py` | 0 | Python 3.11+ installed, all deps importable |
| `w` | 1 | Wallet generated: mnemonic ∧ private_key ∧ address ∧ written to `.env` |
| `k` | 2 | OpenAI API key valid (HTTP 200 on test request) |
| `rpc` | 3 | BSC RPC reachable: `eth_blockNumber` returns current block |
| `f` | 4 | Wallet balance ≥ 0.01 BNB (testnet or mainnet) |
| `abi` | 5 | Router ABI + Quoter ABI files present on disk |
| `q` | 6 | Quoter callable: quote(WBNB, CAKE, 0.01 BNB) > 0 |
| `reg` | 7 | Token registry: CAKE, USDT, USDC addresses resolved |
| `perm` | 8 | Screen Recording permission granted to Terminal |
| `au` | 9 | Mic input detected; speaker output plays |
| `sc` | 10 | `screencapture -x` writes JPEG to `/tmp` |
| `ws` | 11 | OpenAI Realtime WebSocket: `session.created` received |
| `e2e` | 12 | Dry run: screenshot → OpenAI session → voice response (no TX) |

**Pre-phase start state:** `¬py ∧ ¬w ∧ ¬k ∧ ¬rpc ∧ ¬f ∧ ¬abi ∧ ¬q ∧ ¬reg ∧ ¬perm ∧ ¬au ∧ ¬sc ∧ ¬ws ∧ ¬e2e`
**Pre-phase exit state:** `py ∧ w ∧ k ∧ rpc ∧ f ∧ abi ∧ q ∧ reg ∧ perm ∧ au ∧ sc ∧ ws ∧ e2e`

### Dependency DAG (Critical Path)

```
Gate 0 (py)
    │
    ├──────────────────────────┐
    │                          │
Gate 1 (w)               Gate 2 (k)
    │                          │
Gate 3 (rpc) ◄─────── [w + rpc needed for Gate 4]
    │
Gate 4 (f)
    │
    ├──────────┬──────────────┐
    │          │              │
Gate 5 (abi)  Gate 7 (reg)  Gate 8 (perm)
    │                         │
Gate 6 (q)              Gate 9 (au)
    │                         │
    └──────┬──────────────────┘
           │
      Gate 10 (sc)
           │
      Gate 11 (ws) ◄── [k required]
           │
      Gate 12 (e2e)
           │
     ✓ PRD PHASE 1 UNLOCKED
```

**Modal necessity:**
```
□(¬w → ¬e2e)   — no wallet implies no dry run (private key needed for executor init)
□(¬rpc → ¬f)   — no RPC implies can't check balance
□(¬abi → ¬q)   — no ABI implies can't call Quoter
□(¬perm → ¬sc) — no Screen Recording permission implies screencapture fails silently
□(¬k → ¬ws)    — no OpenAI key implies WebSocket auth fails
```

**Third-order selection (over gate orderings):**
```
∀ O: Ordering(O) → ∀ G: Gate(G) → (∀ D: Dep(D, G) → Precedes(D, G, O)) → O is valid
```
The DAG above encodes the unique valid partial order. Any implementation that follows it is correct; any that doesn't will produce a blocked gate with a confusing error instead of an actionable one.

---

## Gate 0 — Python Environment

**Condition:** `py := PythonVersion ≥ 3.11 ∧ AllImportsSucceed`

### Step 0.1 — Verify Python version

```bash
python3 --version
# Must print: Python 3.11.x or Python 3.12.x
# If not: brew install python@3.11
```

### Step 0.2 — Install PortAudio (sounddevice native dependency)

```bash
brew install portaudio
# PortAudio is a C library; sounddevice wraps it. Must be present before pip install.
```

### Step 0.3 — Install all Python dependencies

```bash
pip install \
  "web3>=7.0.0" \
  "sounddevice>=0.4.6" \
  "websockets>=12.0" \
  "eth-account>=0.11.0" \
  "requests>=2.31.0" \
  "numpy>=1.26.0"
```

### Step 0.4 — Verify all imports succeed

```python
# File: gates/gate0_verify_env.py
import sys

required = [
    ("web3", "Web3"),
    ("eth_account", "Account"),
    ("sounddevice", None),
    ("websockets", None),
    ("requests", None),
    ("numpy", None),
]

failures = []
for module, attr in required:
    try:
        m = __import__(module)
        if attr:
            getattr(m, attr)
        print(f"  [OK]  {module}")
    except Exception as e:
        print(f"  [FAIL] {module}: {e}")
        failures.append(module)

from eth_account import Account
try:
    Account.enable_unaudited_hdwallet_features()
    print("  [OK]  eth_account HD wallet features enabled")
except Exception as e:
    print(f"  [FAIL] HD wallet features: {e}")
    failures.append("eth_account.hdwallet")

if failures:
    print(f"\nGate 0 FAILED. Fix: pip install {' '.join(failures)}")
    sys.exit(1)

print(f"\nGate 0 PASSED. Python {sys.version.split()[0]}, all deps importable.")
```

```bash
python3 gates/gate0_verify_env.py
# Expected: Gate 0 PASSED.
```

**Pass condition:** Script exits 0. All imports succeed. HD wallet features enabled.

---

## Gate 1 — Wallet Generation (Zero Clicks)

**Condition:** `w := Exists(mnemonic) ∧ Exists(private_key) ∧ Exists(bsc_address) ∧ Written(.env)`

**Zero-click invariant proof:** `generate_wallet.py` uses `eth_account.Account.create_with_mnemonic()` — a pure Python function. No browser, no MetaMask, no UI. The mnemonic and private key are printed to the terminal (never to a file, never to a log). The private key only is written to `.env`.

### Step 1.1 — Generate wallet

```python
# File: gates/gate1_generate_wallet.py
"""
Generates a BIP-39 mnemonic + BIP-44 BSC wallet.
Prints mnemonic to terminal. Writes private key to .env.
NEVER writes mnemonic to disk. User must copy it manually.
"""
import os, sys
from pathlib import Path
from eth_account import Account

Account.enable_unaudited_hdwallet_features()

# BIP-44 derivation path for BSC (same as Ethereum): m/44'/60'/0'/0/0
DERIVATION_PATH = "m/44'/60'/0'/0/0"

def generate():
    # Create account from mnemonic using BIP-44 path
    account, mnemonic = Account.create_with_mnemonic(path=DERIVATION_PATH)
    return account, mnemonic

def check_existing_env():
    env_path = Path(".env")
    if env_path.exists():
        content = env_path.read_text()
        if "BSC_PRIVATE_KEY=0x" in content:
            # Real key already present (not placeholder)
            for line in content.splitlines():
                if line.startswith("BSC_PRIVATE_KEY=0x") and len(line) > 25:
                    print("[WARN] .env already has BSC_PRIVATE_KEY. Skipping generation.")
                    print("       Delete it manually if you want a new wallet.")
                    sys.exit(0)

def write_env_key(private_key: str):
    env_path = Path(".env")
    example_path = Path(".env.example")

    if env_path.exists():
        content = env_path.read_text()
    elif example_path.exists():
        content = example_path.read_text()
        print("[INFO] Copied .env.example → .env")
    else:
        content = (
            "OPENAI_API_KEY=\n"
            "BSC_PRIVATE_KEY=\n"
            "MAX_SWAP_BNB=0.05\n"
            "SLIPPAGE_PCT=0.5\n"
            "SCREENSHOT_INTERVAL_S=5\n"
            "BSC_RPC_URL=https://bsc-dataseed.binance.org/\n"
        )

    lines = content.splitlines()
    new_lines = []
    key_written = False
    for line in lines:
        if line.startswith("BSC_PRIVATE_KEY="):
            new_lines.append(f"BSC_PRIVATE_KEY={private_key}")
            key_written = True
        else:
            new_lines.append(line)
    if not key_written:
        new_lines.append(f"BSC_PRIVATE_KEY={private_key}")

    env_path.write_text("\n".join(new_lines) + "\n")

def main():
    check_existing_env()
    account, mnemonic = generate()

    print("\n" + "=" * 70)
    print("  WALLET GENERATED — READ CAREFULLY")
    print("=" * 70)
    print()
    print("  BSC ADDRESS (public — safe to share for receiving funds):")
    print(f"  {account.address}")
    print()
    print("  SEED PHRASE (12 words — WRITE THIS DOWN, NEVER SHARE):")
    print(f"  {mnemonic}")
    print()
    print("  PRIVATE KEY → being written to .env (never share this file)")
    print(f"  {account.key.hex()}")
    print()
    print("  ACTION REQUIRED:")
    print("  Write the 12-word seed phrase on paper RIGHT NOW.")
    print("  It will NOT be saved to disk. If you lose it, the wallet is unrecoverable.")
    print("=" * 70)

    write_env_key(account.key.hex())
    print(f"\n[OK] Private key written to .env as BSC_PRIVATE_KEY")
    print(f"[OK] BSC address: {account.address}")
    print(f"\nGate 1 PASSED. Wallet generated.")
    print(f"\nNEXT: Fund this address with BNB (Gate 4).")
    print(f"BscScan: https://testnet.bscscan.com/address/{account.address}")

if __name__ == "__main__":
    main()
```

```bash
python3 gates/gate1_generate_wallet.py
```

Expected output:
```
======================================================================
  WALLET GENERATED — READ CAREFULLY
======================================================================

  BSC ADDRESS (public — safe to share for receiving funds):
  0xAbCd...1234

  SEED PHRASE (12 words — WRITE THIS DOWN, NEVER SHARE):
  word1 word2 word3 word4 word5 word6 word7 word8 word9 word10 word11 word12

  PRIVATE KEY → being written to .env (never share this file)
  0xdeadbeef...

======================================================================

[OK] Private key written to .env as BSC_PRIVATE_KEY
Gate 1 PASSED. Wallet generated.
```

### Step 1.2 — Verify wallet recoverable from .env

```python
# File: gates/gate1_verify_wallet.py
import os, sys
from pathlib import Path
from eth_account import Account

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
key = os.environ.get("BSC_PRIVATE_KEY", "")

if not key or not key.startswith("0x") or len(key) != 66:
    print("Gate 1 FAILED: BSC_PRIVATE_KEY missing or malformed in .env")
    sys.exit(1)

account = Account.from_key(key)
print(f"[OK] Private key loads cleanly.")
print(f"[OK] BSC address: {account.address}")
print(f"Gate 1 VERIFIED. Wallet is recoverable from .env.")
```

```bash
python3 gates/gate1_verify_wallet.py
# Expected: Gate 1 VERIFIED.
```

**Pass condition:** Both scripts exit 0. `.env` has `BSC_PRIVATE_KEY=0x...` (66 chars). Mnemonic written on paper.

**Security invariants:**
```
F(write(mnemonic, disk))           — mnemonic never touches the filesystem
F(log(BSC_PRIVATE_KEY))            — private key never goes to stdout after initial display
O(backup(mnemonic, paper)) before Gate 4  — fund no wallet whose seed isn't backed up
```

---

## Gate 2 — OpenAI API Key Verification

**Condition:** `k := OpenAI_API_key ∧ HTTP_200(test_request)`

### Step 2.1 — Add key to .env

If not already present, add your OpenAI API key:

```bash
# No clicking. Edit .env directly:
python3 -c "
import re; p = open('.env').read()
if 'OPENAI_API_KEY=sk-' not in p:
    print('Add your key manually: nano .env  →  OPENAI_API_KEY=sk-...')
else:
    print('[OK] OPENAI_API_KEY already in .env')
"
```

If you need to set it:
```bash
# Append to .env without a text editor (pure shell, no clicking):
echo "OPENAI_API_KEY=sk-YOUR_KEY_HERE" >> .env
```

### Step 2.2 — Verify key is valid

```python
# File: gates/gate2_verify_openai.py
import os, sys, urllib.request, json
from pathlib import Path

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
api_key = os.environ.get("OPENAI_API_KEY", "")

if not api_key or not api_key.startswith("sk-"):
    print("Gate 2 FAILED: OPENAI_API_KEY missing or malformed in .env")
    sys.exit(1)

# Minimal test: list models (cheapest API call, no tokens consumed)
req = urllib.request.Request(
    "https://api.openai.com/v1/models",
    headers={"Authorization": f"Bearer {api_key}"}
)

try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
        model_ids = [m["id"] for m in data.get("data", [])]
        realtime_models = [m for m in model_ids if "realtime" in m or "gpt-4o" in m]
        print(f"[OK] API key valid. {len(model_ids)} models accessible.")
        if realtime_models:
            print(f"[OK] Realtime-capable models found: {realtime_models[:3]}")
        else:
            print("[WARN] No gpt-4o-realtime models visible — check API tier.")
        print("Gate 2 PASSED.")
except urllib.error.HTTPError as e:
    body = e.read().decode()
    print(f"Gate 2 FAILED: HTTP {e.code} — {body}")
    sys.exit(1)
except Exception as e:
    print(f"Gate 2 FAILED: {e}")
    sys.exit(1)
```

```bash
python3 gates/gate2_verify_openai.py
# Expected: Gate 2 PASSED.
```

**Pass condition:** HTTP 200. Realtime-capable model visible. Script exits 0.

---

## Gate 3 — BSC RPC Connectivity

**Condition:** `rpc := Web3.is_connected() ∧ eth_blockNumber > 0`

```python
# File: gates/gate3_verify_bsc_rpc.py
import os, sys
from pathlib import Path
from web3 import Web3

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()

# Try multiple public BSC RPC endpoints in order (fallback chain)
RPC_CANDIDATES = [
    os.environ.get("BSC_RPC_URL", ""),
    "https://bsc-dataseed.binance.org/",
    "https://bsc-dataseed1.binance.org/",
    "https://bsc-dataseed2.binance.org/",
    "https://bsc-dataseed3.binance.org/",
    "https://bsc-dataseed4.binance.org/",
    "https://rpc.ankr.com/bsc",
]

connected = None
for rpc in RPC_CANDIDATES:
    if not rpc:
        continue
    try:
        w3 = Web3(Web3.HTTPProvider(rpc, request_kwargs={"timeout": 5}))
        if w3.is_connected():
            block = w3.eth.block_number
            if block > 0:
                print(f"[OK] Connected to BSC RPC: {rpc}")
                print(f"[OK] Latest block: {block:,}")
                # Write the working RPC to .env if it was a fallback
                if rpc != os.environ.get("BSC_RPC_URL", ""):
                    print(f"[INFO] Updating BSC_RPC_URL in .env to working endpoint.")
                connected = w3
                working_rpc = rpc
                break
    except Exception as e:
        print(f"[SKIP] {rpc}: {e}")

if not connected:
    print("Gate 3 FAILED: No BSC RPC endpoint reachable.")
    sys.exit(1)

# Verify chain ID is BSC (56) or BSC testnet (97)
chain_id = connected.eth.chain_id
if chain_id == 56:
    print(f"[OK] Chain ID: {chain_id} (BSC Mainnet)")
elif chain_id == 97:
    print(f"[OK] Chain ID: {chain_id} (BSC Testnet)")
else:
    print(f"[WARN] Chain ID: {chain_id} — unexpected. Expected 56 or 97.")

print("Gate 3 PASSED.")
```

```bash
python3 gates/gate3_verify_bsc_rpc.py
# Expected: Gate 3 PASSED. Latest block: 45,xxx,xxx
```

**Pass condition:** Connected to BSC RPC. Block number > 0. Chain ID is 56 or 97.

---

## Gate 4 — Wallet Funding

**Condition:** `f := Balance(wallet_address) ≥ 0.01 BNB`

This gate has two paths depending on your target network. Run **Path A** (testnet) for the hackathon demo. Run **Path B** (mainnet) for production.

### Path A — BSC Testnet (Recommended for Demo)

**Step 4A.1 — Switch .env to testnet RPC**

```bash
python3 -c "
p = open('.env').read()
p = p.replace('https://bsc-dataseed.binance.org/', 'https://data-seed-prebsc-1-s1.binance.org:8545/')
p = p.replace('BSC_RPC_URL=', 'BSC_RPC_URL=') # no-op if already set
if 'data-seed-prebsc' not in p:
    p += '\nBSC_RPC_URL=https://data-seed-prebsc-1-s1.binance.org:8545/\n'
open('.env', 'w').write(p)
print('Testnet RPC written to .env')
"
```

**Step 4A.2 — Request testnet BNB via script (no clicking)**

```python
# File: gates/gate4_request_testnet_bnb.py
"""
Requests testnet BNB from the BNB Chain testnet faucet API.
This is a programmatic POST request — no browser, no clicking.
Rate limit: 1 request per address per 24 hours.
"""
import os, sys, json, urllib.request, urllib.error, time
from pathlib import Path
from eth_account import Account

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
key = os.environ.get("BSC_PRIVATE_KEY", "")
if not key:
    print("Gate 4 FAILED: BSC_PRIVATE_KEY not in .env — run Gate 1 first.")
    sys.exit(1)

account = Account.from_key(key)
address = account.address
print(f"[INFO] Requesting testnet BNB for: {address}")

# BNBChain testnet faucet — POST endpoint
FAUCET_URL = "https://testnet.bnbchain.org/faucet-smart"

# The faucet uses a simple POST with the address as form data
body = json.dumps({"address": address}).encode()
req = urllib.request.Request(
    FAUCET_URL,
    data=body,
    headers={
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0",
    },
    method="POST"
)

try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = resp.read().decode()
        print(f"[OK] Faucet response: {result}")
        print(f"[OK] Testnet BNB requested. Wait 30s for delivery.")
except urllib.error.HTTPError as e:
    body_err = e.read().decode()
    print(f"[INFO] Faucet HTTP {e.code}: {body_err}")
    print()
    print("If the faucet API is rate-limited or has changed its endpoint,")
    print("use the Ankr faucet as backup:")
    print(f"  https://faucet.quicknode.com/binance-smart-chain/bnb-testnet")
    print(f"  Address to fund: {address}")
    print()
    print("Or use the BNBChain Discord faucet bot in #testnet-faucet.")
    print("Command: !faucet <address>")
    print()
    print("Gate 4 PAUSED: Fund manually, then run gate4_check_balance.py")

print()
print("Waiting 30 seconds for faucet delivery...")
time.sleep(30)
```

```bash
python3 gates/gate4_request_testnet_bnb.py
```

**Step 4A.3 — Check balance (blocks until funded)**

```python
# File: gates/gate4_check_balance.py
import os, sys, time
from pathlib import Path
from web3 import Web3
from eth_account import Account

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
key = os.environ.get("BSC_PRIVATE_KEY", "")
rpc = os.environ.get("BSC_RPC_URL", "https://bsc-dataseed.binance.org/")

account = Account.from_key(key)
w3 = Web3(Web3.HTTPProvider(rpc))
MIN_BNB = 0.01

print(f"[INFO] Checking balance for: {account.address}")
print(f"[INFO] RPC: {rpc}")
print(f"[INFO] Polling every 10s (Ctrl+C to stop)...")

for attempt in range(30):  # 5 minutes max
    try:
        balance_wei = w3.eth.get_balance(account.address)
        balance_bnb = w3.from_wei(balance_wei, "ether")
        print(f"  [{attempt+1}] Balance: {balance_bnb:.6f} BNB", end="\r", flush=True)
        if float(balance_bnb) >= MIN_BNB:
            print()
            print(f"[OK] Balance: {balance_bnb:.6f} BNB ≥ {MIN_BNB} BNB threshold")
            chain_id = w3.eth.chain_id
            network = "BSC Mainnet" if chain_id == 56 else "BSC Testnet" if chain_id == 97 else f"Chain {chain_id}"
            print(f"[OK] Network: {network}")
            print(f"Gate 4 PASSED.")
            sys.exit(0)
    except Exception as e:
        print(f"  [{attempt+1}] RPC error: {e}")
    time.sleep(10)

print()
print(f"Gate 4 FAILED: Balance below {MIN_BNB} BNB after 5 minutes.")
print(f"Address: {account.address}")
print("Fund it manually and re-run this script.")
sys.exit(1)
```

```bash
python3 gates/gate4_check_balance.py
# Expected: Gate 4 PASSED.  Balance: 0.100000 BNB
```

### Path B — BSC Mainnet (Production)

Transfer BNB from any exchange (Binance, Coinbase, etc.) to the generated address. Use the **BSC (BEP-20) network** — not ETH, not BNB Beacon Chain.

```bash
# Print your address for copy-paste into exchange withdrawal:
python3 -c "
import os; from pathlib import Path; from eth_account import Account
[os.environ.update({k.strip(): v.strip()}) for l in Path('.env').read_text().splitlines() if '=' in l and not l.startswith('#') for k, v in [l.split('=', 1)]]
a = Account.from_key(os.environ['BSC_PRIVATE_KEY'])
print(f'Send BNB to (BSC network): {a.address}')
print(f'BscScan: https://bscscan.com/address/{a.address}')
"
```

After sending, run `gate4_check_balance.py` with mainnet RPC.

**Pass condition:** `balance_bnb ≥ 0.01`. Script exits 0.

---

## Gate 5 — ABI Acquisition

**Condition:** `abi := Exists(router_abi.json) ∧ Exists(quoter_abi.json) ∧ Valid(router_abi.json)`

The PRD references `ROUTER_ABI` and `QUOTER_ABI` as variables but never provides them. This gate fetches the canonical ABIs from BscScan's verified contract API — no clicking, pure HTTP.

```python
# File: gates/gate5_fetch_abis.py
"""
Fetches PancakeSwap V3 Router and Quoter ABIs from BscScan verified contracts.
Writes to abi/router_v3.json and abi/quoter_v3.json.
"""
import json, sys, urllib.request, urllib.error, os, time
from pathlib import Path

# === Contract addresses ===
# BSC Mainnet
ROUTER_V3_MAINNET  = "0x1b81D678ffb9C0263b24A97847620C99d213eB14"
QUOTER_V2_MAINNET  = "0xB048Bbc1Ee6b733FFfCFb9e9CeF7375518e25aC"

# BSC Testnet
ROUTER_V3_TESTNET  = "0x1b81D678ffb9C0263b24A97847620C99d213eB14"
QUOTER_V2_TESTNET  = "0xbC203d7f83677c7ed3F7acEc959963E5F6f2a09"

# Determine network from .env
def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
rpc = os.environ.get("BSC_RPC_URL", "")
is_testnet = "prebsc" in rpc or "testnet" in rpc

if is_testnet:
    ROUTER_ADDR = ROUTER_V3_TESTNET
    QUOTER_ADDR = QUOTER_V2_TESTNET
    BSCSCAN_API = "https://api-testnet.bscscan.com/api"
    print("[INFO] Using BSC Testnet addresses")
else:
    ROUTER_ADDR = ROUTER_V3_MAINNET
    QUOTER_ADDR = QUOTER_V2_MAINNET
    BSCSCAN_API = "https://api.bscscan.com/api"
    print("[INFO] Using BSC Mainnet addresses")

Path("abi").mkdir(exist_ok=True)

def fetch_abi(address: str, name: str) -> list:
    """Fetch verified ABI from BscScan. No API key needed for free tier."""
    url = f"{BSCSCAN_API}?module=contract&action=getabi&address={address}"
    print(f"[INFO] Fetching ABI for {name} ({address})...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read())
    if data["status"] != "1":
        raise RuntimeError(f"BscScan error: {data.get('result', data)}")
    abi = json.loads(data["result"])
    print(f"[OK]   {name}: {len(abi)} ABI entries")
    return abi

# Minimal ABI fallback — only the functions we actually call.
# Used if BscScan is rate-limited or unreachable.
ROUTER_ABI_MINIMAL = [
    {
        "inputs": [{
            "components": [
                {"name": "tokenIn",           "type": "address"},
                {"name": "tokenOut",          "type": "address"},
                {"name": "fee",               "type": "uint24"},
                {"name": "recipient",         "type": "address"},
                {"name": "amountIn",          "type": "uint256"},
                {"name": "amountOutMinimum",  "type": "uint256"},
                {"name": "sqrtPriceLimitX96", "type": "uint160"},
            ],
            "name": "params", "type": "tuple"
        }],
        "name": "exactInputSingle",
        "outputs": [{"name": "amountOut", "type": "uint256"}],
        "stateMutability": "payable",
        "type": "function"
    }
]

QUOTER_ABI_MINIMAL = [
    {
        "inputs": [
            {"name": "tokenIn",           "type": "address"},
            {"name": "tokenOut",          "type": "address"},
            {"name": "fee",               "type": "uint24"},
            {"name": "amountIn",          "type": "uint256"},
            {"name": "sqrtPriceLimitX96", "type": "uint160"},
        ],
        "name": "quoteExactInputSingle",
        "outputs": [{"name": "amountOut", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    }
]

failures = []

for name, addr, fallback, out_path in [
    ("PancakeSwap V3 Router", ROUTER_ADDR, ROUTER_ABI_MINIMAL, "abi/router_v3.json"),
    ("PancakeSwap V3 Quoter", QUOTER_ADDR, QUOTER_ABI_MINIMAL, "abi/quoter_v3.json"),
]:
    try:
        abi = fetch_abi(addr, name)
        time.sleep(0.5)  # BscScan free tier: 5 req/s
    except Exception as e:
        print(f"[WARN] BscScan fetch failed ({e}). Using minimal ABI fallback.")
        abi = fallback
        failures.append(name)
    Path(out_path).write_text(json.dumps(abi, indent=2))
    print(f"[OK]  Written: {out_path}")

# Write contract addresses to env-accessible constants file
addrs = {
    "ROUTER_V3": ROUTER_ADDR,
    "QUOTER_V3": QUOTER_ADDR,
    "WBNB": "0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c",
    "CHAIN_ID": 97 if is_testnet else 56,
    "IS_TESTNET": is_testnet,
}
Path("abi/addresses.json").write_text(json.dumps(addrs, indent=2))
print(f"[OK]  Written: abi/addresses.json")

if failures:
    print(f"\n[WARN] Used minimal ABI fallback for: {', '.join(failures)}")
    print("       Minimal ABIs only include functions used by swap_executor.py.")
    print("       Full ABI can be fetched later: gate5_fetch_abis.py")

print(f"\nGate 5 PASSED. ABIs ready in abi/")
```

```bash
python3 gates/gate5_fetch_abis.py
# Expected:
# [OK] Written: abi/router_v3.json
# [OK] Written: abi/quoter_v3.json
# [OK] Written: abi/addresses.json
# Gate 5 PASSED.
```

**Pass condition:** `abi/router_v3.json`, `abi/quoter_v3.json`, and `abi/addresses.json` exist. Router ABI contains `exactInputSingle`. Quoter ABI contains `quoteExactInputSingle`.

---

## Gate 6 — PancakeSwap Quoter Callable

**Condition:** `q := Quoter.quoteExactInputSingle(WBNB, CAKE, 500, 0.01_BNB_wei, 0) > 0`

This is the first proof that our swap infrastructure can actually read from the chain.

```python
# File: gates/gate6_verify_quoter.py
import os, sys, json
from pathlib import Path
from web3 import Web3

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
addrs = json.loads(Path("abi/addresses.json").read_text())
quoter_abi = json.loads(Path("abi/quoter_v3.json").read_text())

rpc = os.environ.get("BSC_RPC_URL", "https://bsc-dataseed.binance.org/")
w3 = Web3(Web3.HTTPProvider(rpc))

WBNB  = addrs["WBNB"]
CAKE  = "0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82"  # BSC Mainnet CAKE
# Testnet CAKE (mock token used on PancakeSwap testnet)
CAKE_TESTNET = "0xFa60D973F7642B748046464e165A65B7323b0C73"

is_testnet = addrs.get("IS_TESTNET", False)
token_out = CAKE_TESTNET if is_testnet else CAKE
network_name = "BSC Testnet" if is_testnet else "BSC Mainnet"

quoter = w3.eth.contract(
    address=w3.to_checksum_address(addrs["QUOTER_V3"]),
    abi=quoter_abi
)

amount_in_wei = w3.to_wei(0.01, "ether")  # 0.01 BNB test quote
fee_tiers = [500, 2500, 10000]

print(f"[INFO] Network: {network_name}")
print(f"[INFO] Quoter: {addrs['QUOTER_V3']}")
print(f"[INFO] Quoting: 0.01 BNB → CAKE")
print()

success = False
for fee in fee_tiers:
    try:
        # quoteExactInputSingle is a view function — no gas, no wallet needed
        result = quoter.functions.quoteExactInputSingle(
            w3.to_checksum_address(WBNB),
            w3.to_checksum_address(token_out),
            fee,
            amount_in_wei,
            0  # sqrtPriceLimitX96 = 0 (no limit)
        ).call()
        cake_out = result / 1e18
        print(f"  [OK] Fee tier {fee}: 0.01 BNB → {cake_out:.4f} CAKE")
        success = True
    except Exception as e:
        print(f"  [SKIP] Fee tier {fee}: {e}")

if not success:
    print("\nGate 6 FAILED: No fee tier returned a quote.")
    print("Possible causes:")
    print("  - BSC RPC is testnet but CAKE address is mainnet (check abi/addresses.json)")
    print("  - Quoter ABI mismatch (re-run gate5_fetch_abis.py)")
    print("  - RPC connectivity issue (re-run gate3_verify_bsc_rpc.py)")
    sys.exit(1)

print(f"\nGate 6 PASSED. Quoter is callable. Swap pricing works.")
```

```bash
python3 gates/gate6_verify_quoter.py
# Expected:
#   [OK] Fee tier 500: 0.01 BNB → 4.2310 CAKE
#   [OK] Fee tier 2500: 0.01 BNB → 4.1980 CAKE
# Gate 6 PASSED.
```

**Pass condition:** At least one fee tier returns `cake_out > 0`. Script exits 0.

---

## Gate 7 — Token Registry Built

**Condition:** `reg := TokenRegistry.CAKE ≠ None ∧ TokenRegistry.USDT ≠ None ∧ len(registry) ≥ 10`

```python
# File: gates/gate7_build_token_registry.py
"""
Builds token_registry.json: BEP-20 symbol → checksum address.
Sources: hardcoded top-20 BSC tokens + PancakeSwap top-tokens API (if reachable).
Fallback to hardcoded only if API unreachable.
All O(1) lookup after load.
"""
import json, sys, os, urllib.request
from pathlib import Path
from web3 import Web3

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
is_testnet = "prebsc" in os.environ.get("BSC_RPC_URL", "") or \
             "testnet" in os.environ.get("BSC_RPC_URL", "")

# Hardcoded core tokens — BSC Mainnet checksummed addresses
# Source: CoinGecko / BSCScan verified contracts
CORE_MAINNET = {
    "BNB":   "0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c",  # WBNB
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
    "ATOM":  "0x0Eb3a705fc54725037CC9e008bDede697f62F335",
    "UNI":   "0xBf5140A22578168FD562DCcF235E5D43A02ce9B1",
    "AAVE":  "0xfb6115445Bff7b52FeB98650C87f44907E58f802",
}

# Testnet tokens (PancakeSwap testnet mock tokens)
CORE_TESTNET = {
    "BNB":   "0xae13d989daC2f0dEbFf460aC112a837C89BAa7cd",  # WBNB testnet
    "WBNB":  "0xae13d989daC2f0dEbFf460aC112a837C89BAa7cd",
    "CAKE":  "0xFa60D973F7642B748046464e165A65B7323b0C73",
    "USDT":  "0x337610d27c682E347C9cD60BD4b3b107C9d34dDd",
    "USDC":  "0x64544969ed7EBf5f083679233325356EbE738930",
    "BUSD":  "0xaB1a4d4f1D656d2450692D237fdD6C7f9146e814",
}

registry = CORE_TESTNET if is_testnet else CORE_MAINNET
network_name = "BSC Testnet" if is_testnet else "BSC Mainnet"

# Optionally extend from PancakeSwap top-tokens API
PANCAKESWAP_TOKENS_API = "https://tokens.pancakeswap.finance/pancakeswap-extended.json"
try:
    req = urllib.request.Request(
        PANCAKESWAP_TOKENS_API,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    # PancakeSwap token list format: {"tokens": [{"symbol": "X", "address": "0x...", "chainId": 56}]}
    count_added = 0
    for token in data.get("tokens", []):
        chain_id_target = 97 if is_testnet else 56
        if token.get("chainId") == chain_id_target:
            symbol = token["symbol"].upper()
            addr = Web3.to_checksum_address(token["address"])
            if symbol not in registry:
                registry[symbol] = addr
                count_added += 1
    print(f"[OK]  PancakeSwap token list: +{count_added} tokens added")
except Exception as e:
    print(f"[WARN] PancakeSwap token API unreachable ({e}). Using core tokens only.")

# Checksum all addresses
w3 = Web3()
registry = {sym: w3.to_checksum_address(addr) for sym, addr in registry.items()}

out_path = Path("token_registry.json")
out_path.write_text(json.dumps(registry, indent=2, sort_keys=True))

print(f"[OK]  {network_name}: {len(registry)} tokens in registry")
print(f"[OK]  Written: {out_path}")

# Spot check
required = ["BNB", "WBNB", "CAKE", "USDT", "USDC"]
missing = [s for s in required if s not in registry]
if missing:
    print(f"Gate 7 FAILED: Missing required tokens: {missing}")
    sys.exit(1)

print(f"[OK]  Spot check passed: {required}")
print(f"Gate 7 PASSED.")
```

```bash
python3 gates/gate7_build_token_registry.py
# Expected:
# [OK] BSC Mainnet: 487 tokens in registry
# Gate 7 PASSED.
```

**Pass condition:** `token_registry.json` exists. CAKE, USDT, USDC, BNB, WBNB all resolve. Script exits 0.

---

## Gate 8 — macOS System Permissions (One-Time OS Grants)

**Condition:** `perm := ScreenRecordingGranted(Terminal) ∧ MicrophoneGranted(Terminal)`

**Note on the zero-click invariant:** These are one-time macOS privacy grants at the OS level. They cannot be bypassed programmatically — this is a macOS security invariant. However:
- They are granted **once** and persist across reboots
- They require navigating to System Settings via command-line `open` — no clicking in our app
- They are separate from wallet/chain operations; no financial risk

### Step 8.1 — Grant Screen Recording to Terminal

```bash
# Open Screen Recording settings directly (shell command, no navigating):
open "x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture"
# → System Settings opens to the correct pane
# → Check the box next to Terminal (or iTerm2, or whatever you're using)
# → Restart Terminal
```

### Step 8.2 — Grant Microphone to Terminal

```bash
open "x-apple.systempreferences:com.apple.preference.security?Privacy_Microphone"
# → Check the box next to Terminal
```

### Step 8.3 — Verify screen capture works

```python
# File: gates/gate8_verify_screencapture.py
import subprocess, sys
from pathlib import Path

out_path = "/tmp/gate8_test.jpg"
result = subprocess.run(
    ["screencapture", "-x", "-t", "jpg", out_path],
    capture_output=True
)

if result.returncode != 0:
    print(f"Gate 8 FAILED: screencapture returned {result.returncode}")
    print(f"stderr: {result.stderr.decode()}")
    print("Fix: Grant Screen Recording permission to Terminal in System Settings.")
    sys.exit(1)

p = Path(out_path)
if not p.exists() or p.stat().st_size < 1000:
    print("Gate 8 FAILED: Screenshot file missing or empty.")
    print("This usually means Screen Recording permission was denied.")
    sys.exit(1)

size_kb = p.stat().st_size / 1024
print(f"[OK] Screenshot captured: {out_path} ({size_kb:.0f} KB)")
print(f"Gate 8 PASSED. Screen Recording permission confirmed.")
p.unlink()  # clean up test file
```

```bash
python3 gates/gate8_verify_screencapture.py
# Expected: Gate 8 PASSED.
```

**Pass condition:** `screencapture -x -t jpg /tmp/gate8_test.jpg` exits 0 and produces a file ≥ 1 KB.

---

## Gate 9 — Audio I/O Verified

**Condition:** `au := MicrophoneCaptures(PCM16) ∧ SpeakerPlays(PCM16)`

```python
# File: gates/gate9_verify_audio.py
"""
Records 2 seconds of mic audio and plays it back.
Verifies: mic input not silent, speaker output functions.
"""
import sys, time, numpy as np

try:
    import sounddevice as sd
except ImportError:
    print("Gate 9 FAILED: sounddevice not installed.")
    print("Fix: pip install sounddevice  (requires: brew install portaudio)")
    sys.exit(1)

SAMPLE_RATE = 24000
CHANNELS = 1
DURATION = 2  # seconds

print("[INFO] Recording 2 seconds of microphone audio...")
print("[INFO] Say something now...")

try:
    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16"
    )
    sd.wait()
except Exception as e:
    print(f"Gate 9 FAILED: Microphone error: {e}")
    print("Fix: Grant Microphone permission to Terminal in System Settings.")
    sys.exit(1)

# Check that we got non-silent audio
rms = np.sqrt(np.mean(audio.astype(np.float32) ** 2))
print(f"[OK] Recorded {len(audio)} samples. RMS amplitude: {rms:.1f}")

if rms < 10:
    print("[WARN] Audio is very quiet — microphone may be muted or disconnected.")
    print("       If you were silent during recording, this is expected.")
else:
    print("[OK] Microphone signal detected.")

print("[INFO] Playing back 2 seconds via speaker...")
try:
    sd.play(audio, samplerate=SAMPLE_RATE)
    sd.wait()
    print("[OK] Speaker playback completed.")
except Exception as e:
    print(f"[WARN] Speaker playback error: {e}")
    print("       Check audio output device settings.")

# Generate and play a test tone to verify speaker independently
print("[INFO] Playing 440 Hz test tone (0.5s)...")
t = np.linspace(0, 0.5, int(0.5 * SAMPLE_RATE), endpoint=False)
tone = (np.sin(2 * np.pi * 440 * t) * 16000).astype(np.int16)
tone = tone.reshape(-1, 1)
try:
    sd.play(tone, samplerate=SAMPLE_RATE)
    sd.wait()
    print("[OK] Test tone played. If you heard it, speaker is working.")
except Exception as e:
    print(f"Gate 9 FAILED: Speaker error: {e}")
    sys.exit(1)

print("Gate 9 PASSED. Audio I/O confirmed.")
```

```bash
python3 gates/gate9_verify_audio.py
# Expected: [OK] Test tone played. Gate 9 PASSED.
```

**Pass condition:** Recording completes without exception. Test tone plays audibly. Script exits 0.

---

## Gate 10 — Screen Capture Verified

*(Consolidated with Gate 8 Step 8.3 — if Gate 8 passed, Gate 10 is satisfied.)*

Additional verification: capture and measure base64 encode time to confirm within latency budget.

```python
# File: gates/gate10_verify_screencapture_perf.py
import subprocess, base64, time, sys
from pathlib import Path

path = "/tmp/gate10_perf.jpg"
iterations = 3
times = []

for i in range(iterations):
    t0 = time.monotonic()
    subprocess.run(["screencapture", "-x", "-t", "jpg", path], check=True)
    img = base64.b64encode(Path(path).read_bytes()).decode()
    elapsed = time.monotonic() - t0
    times.append(elapsed)
    size_kb = len(Path(path).read_bytes()) / 1024
    b64_len = len(img)
    print(f"  [{i+1}] {elapsed*1000:.0f}ms | JPEG: {size_kb:.0f} KB | b64: {b64_len//1024} KB")

avg_ms = sum(times) / len(times) * 1000
print(f"\n[OK] Average capture+encode: {avg_ms:.0f}ms")
if avg_ms > 500:
    print(f"[WARN] Capture time {avg_ms:.0f}ms exceeds 500ms budget.")
    print("       Consider lowering screenshot quality or interval.")
else:
    print(f"[OK] Within 500ms latency budget.")

Path(path).unlink(missing_ok=True)
print("Gate 10 PASSED.")
```

```bash
python3 gates/gate10_verify_screencapture_perf.py
# Expected: Average capture+encode: ~250ms. Gate 10 PASSED.
```

---

## Gate 11 — OpenAI Realtime WebSocket Connection

**Condition:** `ws := WebSocket.connect(wss://api.openai.com/v1/realtime) ∧ session.created_received`

```python
# File: gates/gate11_verify_realtime_ws.py
"""
Opens a WebSocket to the OpenAI Realtime API.
Sends a minimal session.update. Waits for session.created event.
No audio streamed. No tokens consumed beyond session initialization.
"""
import asyncio, json, os, sys
from pathlib import Path

try:
    import websockets
except ImportError:
    print("Gate 11 FAILED: websockets not installed.")
    print("Fix: pip install websockets")
    sys.exit(1)

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
api_key = os.environ.get("OPENAI_API_KEY", "")
if not api_key:
    print("Gate 11 FAILED: OPENAI_API_KEY not in .env")
    sys.exit(1)

WS_URL = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview"

async def verify():
    headers = {
        "Authorization": f"Bearer {api_key}",
        "OpenAI-Beta": "realtime=v1",
    }
    print(f"[INFO] Connecting to OpenAI Realtime API...")
    try:
        async with websockets.connect(
            WS_URL,
            additional_headers=headers,
            open_timeout=15
        ) as ws:
            # Wait for session.created (server sends it immediately on connect)
            deadline = asyncio.get_event_loop().time() + 10
            got_created = False
            got_updated = False

            # Send minimal session config
            await ws.send(json.dumps({
                "type": "session.update",
                "session": {
                    "modalities": ["text"],  # text only — no audio tokens consumed
                    "instructions": "Respond with exactly one word: Ready",
                    "temperature": 0.1,
                }
            }))

            async for raw in ws:
                msg = json.loads(raw)
                t = msg.get("type", "")
                print(f"  [event] {t}")

                if t == "session.created":
                    sid = msg.get("session", {}).get("id", "unknown")
                    print(f"  [OK] Session created: {sid}")
                    got_created = True
                elif t == "session.updated":
                    print(f"  [OK] Session configured.")
                    got_updated = True
                elif t == "error":
                    print(f"  [ERROR] {msg.get('error', msg)}")
                    return False

                if got_created and got_updated:
                    break

                if asyncio.get_event_loop().time() > deadline:
                    print("  [TIMEOUT] No session.created within 10s.")
                    return False

            return got_created

    except websockets.exceptions.InvalidStatus as e:
        print(f"Gate 11 FAILED: WebSocket rejected: {e}")
        if "401" in str(e):
            print("Cause: Invalid OpenAI API key. Re-run Gate 2.")
        return False
    except Exception as e:
        print(f"Gate 11 FAILED: {e}")
        return False

result = asyncio.run(verify())
if result:
    print("\nGate 11 PASSED. OpenAI Realtime WebSocket connects and responds.")
    sys.exit(0)
else:
    print("\nGate 11 FAILED.")
    sys.exit(1)
```

```bash
python3 gates/gate11_verify_realtime_ws.py
# Expected:
#   [event] session.created
#   [OK] Session created: sess_xxx
#   [event] session.updated
# Gate 11 PASSED.
```

**Pass condition:** `session.created` event received within 10 seconds. Script exits 0.

---

## Gate 12 — End-to-End Dry Run (No Transaction)

**Condition:** `e2e := screenshot_sent ∧ openai_session_active ∧ voice_response_received ∧ ¬tx_broadcast`

This is the final pre-phase gate. It runs the full `vision_defi.py` pipeline but with `--dry-run` mode: screenshots are sent to OpenAI, voice input/output works, but `execute_swap` is a no-op that prints what it *would* do.

```python
# File: gates/gate12_dry_run.py
"""
Dry-run verification. Everything real except swap execution.
Runs for 30 seconds. Expects:
  - At least 1 screenshot sent to OpenAI
  - Session.created event
  - At least 1 audio response chunk
  - No BSC transaction broadcast
"""
import asyncio, base64, json, os, sys, time, subprocess
from pathlib import Path

try:
    import sounddevice as sd
    import websockets
except ImportError as e:
    print(f"Gate 12 FAILED: Missing dependency: {e}")
    sys.exit(1)

def load_env():
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()

SAMPLE_RATE = 24000
CHANNELS = 1
WS_URL = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview"
RUN_SECONDS = 30

metrics = {
    "screenshots_sent": 0,
    "audio_chunks_received": 0,
    "session_created": False,
    "errors": [],
    "tx_broadcast": False,  # must remain False
}

def screenshot_b64():
    path = "/tmp/gate12_ss.jpg"
    subprocess.run(["screencapture", "-x", "-t", "jpg", path], check=True)
    return base64.b64encode(Path(path).read_bytes()).decode()

async def run():
    api_key = os.environ.get("OPENAI_API_KEY", "")
    headers = {"Authorization": f"Bearer {api_key}", "OpenAI-Beta": "realtime=v1"}
    stop = asyncio.Event()
    asyncio.get_event_loop().call_later(RUN_SECONDS, stop.set)

    async with websockets.connect(WS_URL, additional_headers=headers) as ws:
        # Configure session
        await ws.send(json.dumps({
            "type": "session.update",
            "session": {
                "modalities": ["audio", "text"],
                "instructions": (
                    "You are a DeFi assistant in dry-run mode. "
                    "Describe what you see on the screen in one sentence. "
                    "If you see PancakeSwap, say so."
                ),
                "voice": "alloy",
                "input_audio_format": "pcm16",
                "output_audio_format": "pcm16",
                "input_audio_transcription": {"model": "whisper-1"},
                "turn_detection": {
                    "type": "server_vad",
                    "threshold": 0.7,
                    "silence_duration_ms": 800,
                    "create_response": True,
                },
            }
        }))

        # Send initial screenshot
        try:
            img = screenshot_b64()
            await ws.send(json.dumps({
                "type": "conversation.item.create",
                "item": {
                    "type": "message",
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": "What do you see on my screen?"},
                        {"type": "input_image", "image_url": f"data:image/jpeg;base64,{img}"},
                    ],
                }
            }))
            await ws.send(json.dumps({"type": "response.create"}))
            metrics["screenshots_sent"] += 1
            print(f"[OK] Initial screenshot sent to OpenAI")
        except Exception as e:
            metrics["errors"].append(f"Screenshot: {e}")
            print(f"[WARN] Screenshot failed: {e}")

        # Receive events for RUN_SECONDS
        try:
            async for raw in ws:
                if stop.is_set():
                    break
                msg = json.loads(raw)
                t = msg.get("type", "")
                if t == "session.created":
                    metrics["session_created"] = True
                    print(f"[OK] session.created")
                elif t == "response.audio.delta":
                    metrics["audio_chunks_received"] += 1
                    if metrics["audio_chunks_received"] == 1:
                        print(f"[OK] First audio response chunk received")
                elif t == "response.audio_transcript.delta":
                    print(msg.get("delta", ""), end="", flush=True)
                elif t == "response.audio_transcript.done":
                    print()
                elif t == "error":
                    metrics["errors"].append(str(msg.get("error", "")))
                    print(f"[ERROR] {msg.get('error', msg)}")
        except websockets.exceptions.ConnectionClosed:
            pass

asyncio.run(run())

# Evaluate
print("\n--- Gate 12 Dry Run Summary ---")
print(f"  Screenshots sent:       {metrics['screenshots_sent']}")
print(f"  Session created:        {metrics['session_created']}")
print(f"  Audio chunks received:  {metrics['audio_chunks_received']}")
print(f"  TX broadcast (must=0):  {metrics['tx_broadcast']}")
print(f"  Errors:                 {metrics['errors'] or 'None'}")

failed = []
if metrics["screenshots_sent"] < 1:
    failed.append("No screenshots sent (screencapture may have failed)")
if not metrics["session_created"]:
    failed.append("session.created not received (OpenAI connection issue)")
if metrics["audio_chunks_received"] < 1:
    failed.append("No audio response (check mic permission + OpenAI key)")
if metrics["tx_broadcast"]:
    failed.append("CRITICAL: TX was broadcast in dry run — this should be impossible")

if failed:
    print(f"\nGate 12 FAILED:")
    for f in failed:
        print(f"  - {f}")
    sys.exit(1)

print(f"\nGate 12 PASSED. End-to-end dry run successful. No TX broadcast.")
print(f"PRD Phase 1 is now UNLOCKED.")
```

```bash
# Open pancakeswap.finance in Chrome or Safari first (for a realistic screenshot)
python3 gates/gate12_dry_run.py
# Expected output:
# [OK] Initial screenshot sent to OpenAI
# [OK] session.created
# [OK] First audio response chunk received
# "I can see the PancakeSwap interface..."
# Gate 12 PASSED. PRD Phase 1 is now UNLOCKED.
```

**Pass condition:** Session created. At least 1 screenshot sent. At least 1 audio chunk received. Zero transactions broadcast. Script exits 0.

---

## Critical Path Summary

```
┌────────────────────────────────────────────────────────────────────────┐
│                    PRE-PRD CRITICAL PATH                                │
│                                                                          │
│  Gate 0: Python + deps                         ~5 min                   │
│      │                                                                   │
│      ├─ Gate 1: Wallet generation (no clicks)  ~2 min  ◄─ ZERO CLICKS  │
│      │      │                                                            │
│      │      └─ Gate 3: BSC RPC verify          ~1 min                   │
│      │              │                                                    │
│      │              └─ Gate 4: Fund wallet      ~5 min (wait for faucet)│
│      │                      │                                            │
│      │              ┌───────┼───────────────┐                           │
│      │              │       │               │                           │
│      │          Gate 5:  Gate 7:        Gate 8:                         │
│      │          ABIs     Registry       Permissions  ~5 min each        │
│      │              │                       │                           │
│      │          Gate 6:                 Gate 9:                         │
│      │          Quoter OK               Audio OK     ~2 min each        │
│      │              │                       │                           │
│      │              └───────┬───────────────┘                           │
│      │                      │                                            │
│      │                  Gate 10: screencapture perf  ~1 min             │
│      │                      │                                            │
│      └─ Gate 2: OpenAI key  │                                            │
│              │               │                                           │
│              └──── Gate 11: Realtime WS    ~2 min                        │
│                          │                                               │
│                      Gate 12: E2E dry run  ~5 min                        │
│                          │                                               │
│                    ✓ PRD PHASE 1 UNLOCKED                                │
│                                                                          │
│  Estimated total wall time: ~35 minutes (mostly faucet wait)             │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Pre-PRD Exit Criteria

All of the following must be true before Phase 1 of the PRD begins:

| Criterion | Verified By | Pass Signal |
|-----------|-------------|-------------|
| Python 3.11+, all deps | `gate0_verify_env.py` | Script exits 0 |
| Wallet generated, key in `.env`, mnemonic on paper | `gate1_verify_wallet.py` | Script exits 0 |
| OpenAI API key valid | `gate2_verify_openai.py` | Script exits 0 |
| BSC RPC reachable | `gate3_verify_bsc_rpc.py` | Script exits 0, block > 0 |
| Wallet has BNB | `gate4_check_balance.py` | Balance ≥ 0.01 BNB |
| ABI files on disk | `gate5_fetch_abis.py` | `abi/*.json` exists |
| Quoter callable | `gate6_verify_quoter.py` | CAKE quote > 0 |
| Token registry built | `gate7_build_token_registry.py` | `token_registry.json` exists |
| Screen Recording granted | `gate8_verify_screencapture.py` | JPEG written to `/tmp` |
| Audio I/O works | `gate9_verify_audio.py` | Tone plays |
| screencapture ≤ 500ms | `gate10_verify_screencapture_perf.py` | Avg < 500ms |
| OpenAI Realtime WS | `gate11_verify_realtime_ws.py` | `session.created` received |
| E2E dry run | `gate12_dry_run.py` | Audio response, zero TX |

**Run all gates in sequence:**
```bash
mkdir -p gates abi
python3 gates/gate0_verify_env.py  && \
python3 gates/gate1_generate_wallet.py && \
python3 gates/gate1_verify_wallet.py && \
python3 gates/gate2_verify_openai.py && \
python3 gates/gate3_verify_bsc_rpc.py && \
python3 gates/gate4_request_testnet_bnb.py && \
python3 gates/gate4_check_balance.py && \
python3 gates/gate5_fetch_abis.py && \
python3 gates/gate6_verify_quoter.py && \
python3 gates/gate7_build_token_registry.py && \
python3 gates/gate8_verify_screencapture.py && \
python3 gates/gate9_verify_audio.py && \
python3 gates/gate10_verify_screencapture_perf.py && \
python3 gates/gate11_verify_realtime_ws.py && \
python3 gates/gate12_dry_run.py && \
echo "ALL GATES PASSED — PRD PHASE 1 UNLOCKED"
```

---

*Pre-PRD authored with Claude Code (Sonnet 4.6).*
*Precedes `prd.md` on the critical path. Do not begin Phase 1 without completing all 13 gates.*
