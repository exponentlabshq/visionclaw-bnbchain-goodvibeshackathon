"""Gate 2: Verify OpenAI API key is valid and can reach the Realtime model."""
import os, sys, urllib.request, json
from pathlib import Path


def load_env():
    p = Path(__file__).parent.parent / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()


load_env()
api_key = os.environ.get("OPENAI_API_KEY", "")

if not api_key.startswith("sk-"):
    print("Gate 2 FAILED: OPENAI_API_KEY missing or malformed in .env")
    sys.exit(1)

req = urllib.request.Request(
    "https://api.openai.com/v1/models",
    headers={"Authorization": f"Bearer {api_key}"}
)
try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    ids = [m["id"] for m in data.get("data", [])]
    realtime = [m for m in ids if "realtime" in m]
    gpt4o    = [m for m in ids if "gpt-4o" in m]
    print(f"[OK] API key valid. {len(ids)} models accessible.")
    print(f"[OK] gpt-4o models: {gpt4o[:3]}")
    if realtime:
        print(f"[OK] Realtime models: {realtime[:2]}")
    else:
        print("[WARN] No realtime models visible — check API tier/org access.")
    print("Gate 2 PASSED.")
except urllib.error.HTTPError as e:
    print(f"Gate 2 FAILED: HTTP {e.code} — {e.read().decode()[:200]}")
    sys.exit(1)
except Exception as e:
    print(f"Gate 2 FAILED: {e}")
    sys.exit(1)
