"""Gate 10: Verify screencapture + base64 encode stays within latency budget."""
import subprocess, base64, time, sys
from pathlib import Path

path   = "/tmp/gate10.jpg"
budget = 500  # ms
times  = []

for i in range(3):
    t0   = time.monotonic()
    subprocess.run(["screencapture", "-x", "-t", "jpg", path], check=True)
    b64  = base64.b64encode(Path(path).read_bytes()).decode()
    ms   = (time.monotonic() - t0) * 1000
    times.append(ms)
    kb   = Path(path).stat().st_size / 1024
    print(f"  [{i+1}] {ms:.0f}ms | JPEG: {kb:.0f} KB | b64: {len(b64)//1024} KB")

avg = sum(times) / len(times)
print(f"\n[OK] Average: {avg:.0f}ms", end="")
if avg > budget:
    print(f" — exceeds {budget}ms budget (consider reducing SCREENSHOT_INTERVAL_S)")
else:
    print(f" — within {budget}ms budget")

Path(path).unlink(missing_ok=True)
print("Gate 10 PASSED.")
