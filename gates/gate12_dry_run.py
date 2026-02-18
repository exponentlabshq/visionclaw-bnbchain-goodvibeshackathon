"""
Gate 12: End-to-end dry run — screenshot + voice + OpenAI Realtime.
No BSC transaction is broadcast. Confirms the full non-financial pipeline.
Runs for 30 seconds then self-terminates.
"""
import asyncio, base64, json, os, sys, subprocess, time
from pathlib import Path
import sounddevice as sd
import websockets

BASE    = Path(__file__).parent.parent
WS_URL  = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview"
RATE    = 24000
CHUNK   = int(RATE * 0.06)
RUNTIME = 30  # seconds

def load_env():
    p = BASE / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()

def screenshot_b64():
    path = "/tmp/gate12_ss.jpg"
    subprocess.run(["screencapture", "-x", "-t", "jpg", path], check=True)
    return base64.b64encode(Path(path).read_bytes()).decode()

metrics = {"screenshots": 0, "created": False, "audio_chunks": 0,
           "transcript": "", "errors": [], "tx_broadcast": False}

async def run():
    load_env()
    api_key = os.environ.get("OPENAI_API_KEY", "")
    headers = {"Authorization": f"Bearer {api_key}", "OpenAI-Beta": "realtime=v1"}
    stop    = asyncio.Event()
    muted   = asyncio.Event()
    asyncio.get_event_loop().call_later(RUNTIME, stop.set)

    async with websockets.connect(WS_URL, additional_headers=headers) as ws:

        async def send(obj):
            await ws.send(json.dumps(obj))

        # Configure session
        await send({"type": "session.update", "session": {
            "modalities": ["audio", "text"],
            "instructions": (
                "You are a DeFi assistant (dry-run mode). "
                "Describe what you see on screen in one sentence."
            ),
            "voice": "alloy",
            "input_audio_format": "pcm16",
            "output_audio_format": "pcm16",
            "input_audio_transcription": {"model": "whisper-1"},
            "turn_detection": {"type": "server_vad", "threshold": 0.7,
                               "silence_duration_ms": 800, "create_response": True},
        }})

        # Send initial screenshot + prompt
        try:
            img = screenshot_b64()
            await send({"type": "conversation.item.create", "item": {
                "type": "message", "role": "user",
                "content": [
                    {"type": "input_text",  "text": "What do you see on my screen?"},
                    {"type": "input_image", "image_url": f"data:image/jpeg;base64,{img}"},
                ],
            }})
            await send({"type": "response.create"})
            metrics["screenshots"] += 1
            print(f"[OK] Screenshot sent to OpenAI")
        except Exception as e:
            metrics["errors"].append(f"Screenshot: {e}")
            print(f"[WARN] Screenshot failed: {e}")

        # Mic stream
        audio_buf  = bytearray()
        buf_lock   = __import__("threading").Lock()
        loop       = asyncio.get_event_loop()

        def mic_cb(indata, frames, tinfo, status):
            if muted.is_set():
                data = bytes(CHUNK * 2)
            else:
                data = bytes(indata)
            asyncio.run_coroutine_threadsafe(
                send({"type": "input_audio_buffer.append",
                      "audio": base64.b64encode(data).decode()}), loop)

        with sd.RawInputStream(samplerate=RATE, blocksize=CHUNK,
                               dtype="int16", channels=1, callback=mic_cb):
            with sd.RawOutputStream(samplerate=RATE, blocksize=CHUNK,
                                    dtype="int16", channels=1,
                                    callback=lambda o, f, ti, st: (
                                        o.__setitem__(slice(None),
                                            bytes(min(len(audio_buf), f*2)) +
                                            bytes(max(0, f*2 - len(audio_buf)))
                                        ) or (audio_buf.__delitem__(
                                            slice(None, min(len(audio_buf), f*2))
                                        ) if audio_buf else None)
                                    )):
                try:
                    while not stop.is_set():
                        try:
                            raw = await asyncio.wait_for(ws.recv(), timeout=1.0)
                        except asyncio.TimeoutError:
                            continue
                        msg = json.loads(raw)
                        t   = msg.get("type", "")

                        if t == "session.created":
                            metrics["created"] = True
                            print(f"[OK] session.created")
                        elif t == "response.audio.delta":
                            muted.set()
                            metrics["audio_chunks"] += 1
                            if metrics["audio_chunks"] == 1:
                                print(f"[OK] First audio chunk received")
                            with buf_lock:
                                audio_buf.extend(
                                    base64.b64decode(msg["delta"]))
                        elif t == "response.audio_transcript.delta":
                            d = msg.get("delta", "")
                            metrics["transcript"] += d
                            print(d, end="", flush=True)
                        elif t == "response.audio_transcript.done":
                            print()
                        elif t == "response.done":
                            muted.clear()
                        elif t == "error":
                            metrics["errors"].append(str(msg.get("error","")))
                except websockets.exceptions.ConnectionClosed:
                    pass

asyncio.run(run())

print("\n--- Gate 12 Summary ---")
print(f"  Screenshots sent:  {metrics['screenshots']}")
print(f"  Session created:   {metrics['created']}")
print(f"  Audio chunks:      {metrics['audio_chunks']}")
print(f"  TX broadcast:      {metrics['tx_broadcast']} (must be False)")
print(f"  Errors:            {metrics['errors'] or 'None'}")

failed = []
if not metrics["screenshots"]:  failed.append("No screenshot sent")
if not metrics["created"]:      failed.append("session.created not received")
if not metrics["audio_chunks"]: failed.append("No audio response")
if metrics["tx_broadcast"]:     failed.append("CRITICAL: TX was broadcast in dry run")

if failed:
    print("\nGate 12 FAILED:")
    for f in failed:
        print(f"  - {f}")
    sys.exit(1)

print("\nGate 12 PASSED. Full pipeline confirmed. No TX broadcast.")
print(">>> PRD PHASE 1 IS UNLOCKED <<<")
