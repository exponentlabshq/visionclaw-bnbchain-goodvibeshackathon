"""Gate 0: Verify Python environment and all dependencies."""
import sys

required = [
    ("web3",       "Web3"),
    ("eth_account","Account"),
    ("sounddevice", None),
    ("websockets",  None),
    ("requests",    None),
    ("numpy",       None),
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

ver = sys.version_info
if ver < (3, 11):
    print(f"  [FAIL] Python {ver.major}.{ver.minor} < 3.11 required")
    failures.append("python_version")
else:
    print(f"  [OK]  Python {ver.major}.{ver.minor}.{ver.micro}")

if failures:
    print(f"\nGate 0 FAILED: {failures}")
    sys.exit(1)
print("\nGate 0 PASSED.")
