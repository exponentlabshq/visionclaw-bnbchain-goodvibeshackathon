"""Gate 1 (verify): Confirm wallet round-trips correctly from .env."""
import os, sys
from pathlib import Path
from eth_account import Account


def load_env():
    p = Path(__file__).parent.parent / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()


load_env()
key = os.environ.get("BSC_PRIVATE_KEY", "")

if not key.startswith("0x") or len(key) != 66:
    print(f"Gate 1 verify FAILED: BSC_PRIVATE_KEY malformed (got {len(key)} chars, need 66 with 0x prefix)")
    print("Run: python3 gates/gate1_generate_wallet.py")
    sys.exit(1)

try:
    account = Account.from_key(key)
    print(f"[OK] Key loads cleanly.")
    print(f"[OK] BSC address: {account.address}")
    print(f"Gate 1 verify PASSED.")
except Exception as e:
    print(f"Gate 1 verify FAILED: {e}")
    sys.exit(1)
