"""Gate 8: Verify macOS screencapture works (Screen Recording permission granted)."""
import subprocess, sys
from pathlib import Path

out = "/tmp/gate8_test.jpg"
result = subprocess.run(["screencapture", "-x", "-t", "jpg", out], capture_output=True)

p = Path(out)
if result.returncode != 0 or not p.exists() or p.stat().st_size < 1000:
    print("Gate 8 FAILED: screencapture did not produce a valid JPEG.")
    print()
    print("Fix: Grant Screen Recording permission to Terminal.")
    print("Run this command and check the box next to Terminal:")
    print('  open "x-apple.systempreferences:com.apple.preference.security?Privacy_ScreenCapture"')
    print("Then restart Terminal and re-run this gate.")
    sys.exit(1)

kb = p.stat().st_size / 1024
print(f"[OK] Screenshot: {out} ({kb:.0f} KB)")
print("Gate 8 PASSED. Screen Recording permission confirmed.")
p.unlink(missing_ok=True)
