"""
Gate 1: Generate BIP-39 mnemonic + BIP-44 BSC wallet. Zero clicks.

FIXES vs pre-prd.md spec:
  - keyword arg is `account_path`, not `path` (eth-account 0.13.7)
  - private key stored with 0x prefix (66 chars) for Account.from_key compatibility
"""
import os, sys
from pathlib import Path
from eth_account import Account

Account.enable_unaudited_hdwallet_features()

ENV_PATH = Path(__file__).parent.parent / ".env"


def load_env():
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def check_existing():
    load_env()
    key = os.environ.get("BSC_PRIVATE_KEY", "")
    if key.startswith("0x") and len(key) == 66:
        from eth_account import Account as A
        addr = A.from_key(key).address
        print(f"[SKIP] BSC_PRIVATE_KEY already in .env → {addr}")
        print("       Delete it manually to regenerate.")
        sys.exit(0)


def write_key_to_env(private_key_hex: str):
    """Write/replace BSC_PRIVATE_KEY in .env without touching other keys."""
    content = ENV_PATH.read_text() if ENV_PATH.exists() else ""
    lines = content.splitlines()
    new_lines, written = [], False
    for line in lines:
        if line.startswith("BSC_PRIVATE_KEY="):
            new_lines.append(f"BSC_PRIVATE_KEY={private_key_hex}")
            written = True
        else:
            new_lines.append(line)
    if not written:
        new_lines.append(f"BSC_PRIVATE_KEY={private_key_hex}")
    ENV_PATH.write_text("\n".join(new_lines) + "\n")


def main():
    check_existing()

    # BUG FIX: correct kwarg is `account_path`, not `path`
    # Default is already m/44'/60'/0'/0/0 so we don't need to pass it,
    # but we pass explicitly for clarity.
    account, mnemonic = Account.create_with_mnemonic(
        account_path="m/44'/60'/0'/0/0"
    )

    # BUG FIX: store with 0x prefix (66 chars) so Account.from_key() works directly
    private_key = "0x" + account.key.hex()

    print("\n" + "=" * 68)
    print("  WALLET GENERATED")
    print("=" * 68)
    print()
    print("  BSC ADDRESS (safe to share — this is where you send BNB):")
    print(f"  {account.address}")
    print()
    print("  SEED PHRASE — WRITE ON PAPER NOW, NEVER SHARE, NEVER SAVED TO DISK:")
    words = mnemonic.split()
    for i in range(0, 12, 4):
        print(f"  {i+1:2}. {words[i]:<12}  {i+2:2}. {words[i+1]:<12}  "
              f"{i+3:2}. {words[i+2]:<12}  {i+4:2}. {words[i+3]:<12}")
    print()
    print("=" * 68)

    write_key_to_env(private_key)
    print(f"\n[OK] Private key (0x-prefixed) written to .env")
    print(f"[OK] Address: {account.address}")
    print(f"\nGate 1 PASSED.")
    print(f"\n>>> ACTION REQUIRED: Send BNB to {account.address} <<<")
    print(f"    Minimum: 0.02 BNB | Network: BNB Smart Chain (BSC) BEP-20")
    print(f"    Track: https://bscscan.com/address/{account.address}")


if __name__ == "__main__":
    main()
