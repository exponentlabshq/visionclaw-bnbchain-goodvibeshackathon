"""Gate 11: Verify OpenAI Realtime WebSocket connects and session.created fires."""
import asyncio, json, os, sys
from pathlib import Path
import websockets

WS_URL = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview"

def load_env():
    p = Path(__file__).parent.parent / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

load_env()
api_key = os.environ.get("OPENAI_API_KEY", "")
if not api_key:
    print("Gate 11 FAILED: OPENAI_API_KEY not in .env")
    sys.exit(1)

async def verify():
    headers = {
        "Authorization": f"Bearer {api_key}",
        "OpenAI-Beta":   "realtime=v1",
    }
    print(f"[INFO] Connecting to OpenAI Realtime API...")
    try:
        async with websockets.connect(WS_URL, additional_headers=headers,
                                      open_timeout=15) as ws:
            await ws.send(json.dumps({
                "type": "session.update",
                "session": {"modalities": ["text"],
                            "instructions": "Say: Ready",
                            "temperature": 0.8},
            }))
            created = False
            deadline = asyncio.get_event_loop().time() + 12
            async for raw in ws:
                msg = json.loads(raw)
                t   = msg.get("type", "")
                print(f"  [event] {t}")
                if t == "session.created":
                    print(f"  [OK]   Session ID: {msg.get('session',{}).get('id','?')}")
                    created = True
                elif t == "session.updated":
                    print(f"  [OK]   Session configured.")
                    if created:
                        return True
                elif t == "error":
                    print(f"  [ERR]  {msg.get('error', msg)}")
                    return False
                if asyncio.get_event_loop().time() > deadline:
                    print("  [TIMEOUT]")
                    return created
    except websockets.exceptions.InvalidStatus as e:
        print(f"Gate 11 FAILED: {e}")
        if "401" in str(e):
            print("Bad API key. Re-run gate2_verify_openai.py")
        return False
    except Exception as e:
        print(f"Gate 11 FAILED: {e}")
        return False

ok = asyncio.run(verify())
if ok:
    print("\nGate 11 PASSED. OpenAI Realtime WebSocket operational.")
    sys.exit(0)
else:
    print("\nGate 11 FAILED.")
    sys.exit(1)
