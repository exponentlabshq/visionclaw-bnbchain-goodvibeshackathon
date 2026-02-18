#!/usr/bin/env python3
"""VisionClaw DeFi — Voice-first BNB swap agent for PancakeSwap V3.

Full pipeline:
  screencapture → GPT-4o Realtime (vision + voice) → tool calls → BSC swap

Zero OpenClaw dependency. All onchain actions gate on voice "confirm".
Run: python3 vision_defi.py
"""
import asyncio
import base64
import json
import os
import subprocess
import sys
import time
import threading
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import requests
import sounddevice as sd
import websockets

from swap_executor import SwapExecutor
from token_registry import load_registry, resolve_symbol

WS_URL         = "wss://api.openai.com/v1/realtime?model=gpt-4o-realtime-preview"
SAMPLE_RATE    = 24000
CHANNELS       = 1
CHUNK_MS       = 60
TX_LOG_PATH    = Path("tx_log.json")


# ── Confirmation state machine ────────────────────────────────────────────────
# O(Authorized(intent)) before execute_swap — normative obligation, enforced in code.

class ConfirmState(Enum):
    IDLE       = 0  # no pending intent
    PENDING    = 1  # extract_swap_intent called; awaiting user "confirm"
    AUTHORIZED = 2  # execute_swap in flight
    DONE       = 3  # receipt received; will reset to IDLE


@dataclass(slots=True)
class SwapIntent:
    token_out_address: str
    token_out_symbol:  str
    amount_in_bnb:     float
    slippage:          float   # decimal, e.g. 0.005 = 0.5%
    fee_tier:          int


class DeFiState:
    def __init__(self):
        self.confirm_state:  ConfirmState    = ConfirmState.IDLE
        self.pending_intent: SwapIntent|None = None


# ── Env + helpers ─────────────────────────────────────────────────────────────

def load_env():
    p = Path(__file__).parent / ".env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip()


def screenshot_b64() -> str:
    path = "/tmp/visionclaw_defi.jpg"
    subprocess.run(["screencapture", "-x", "-t", "jpg", path], check=True)
    return base64.b64encode(Path(path).read_bytes()).decode()


def describe_screenshot_sync(img_b64: str, api_key: str) -> str:
    """Call GPT-4o REST API (non-realtime) to get a text description of the screen.

    The Realtime API does not support input_image, so we route vision through
    the standard chat completions endpoint and inject the result as input_text.
    """
    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": "gpt-4o",
            "max_tokens": 250,
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": (
                        "Describe what you see on this screen in 2-3 sentences. "
                        "Focus on: which website/app is open, any token pair or asset visible, "
                        "current price or chart data if shown, and any other DeFi-relevant info. "
                        "Be concise and factual."
                    )},
                    {"type": "image_url",
                     "image_url": {"url": f"data:image/jpeg;base64,{img_b64}", "detail": "low"}},
                ],
            }],
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


async def send(ws, obj):
    await ws.send(json.dumps(obj))


def append_tx_log(entry: dict):
    log = json.loads(TX_LOG_PATH.read_text()) if TX_LOG_PATH.exists() else []
    log.append(entry)
    TX_LOG_PATH.write_text(json.dumps(log, indent=2))


# ── DeFi system prompt ────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a DeFi trading assistant watching a BNBChain investor's screen.
You see periodic screenshots of their browser (likely pancakeswap.finance).
You hear the user's voice through their microphone and respond with synthesized speech.

When you see a PancakeSwap page, silently track:
- Token symbols of the swap pair visible on screen
- Current price, fee tier, liquidity depth, and 24h volume if visible
- Any warnings or error messages in the UI

You have three tools:
1. query_token_price   — get a live on-chain price from PancakeSwap V3 Quoter
2. extract_swap_intent — parse user's swap request; then read back params + ask for confirm
3. execute_swap        — execute ONLY after user explicitly says "confirm" to your readback

SAFETY RULES (normative, non-negotiable):
- Always call query_token_price before extract_swap_intent so your quote is current
- After extract_swap_intent, read back: token, BNB amount, expected output, slippage, fee tier
- End the readback with exactly: "Say confirm to proceed, or say cancel to abort."
- Call execute_swap ONLY if the user's next utterance is clearly "confirm"
- If the user says anything other than confirm, call extract_swap_intent with the corrected values or do nothing
- Never mention private keys, seed phrases, or wallet addresses in voice output
- If a swap cap error is returned, tell the user the configured maximum
- Be concise. If no DeFi action is needed, answer directly without calling tools."""


# ── Tool definitions (OpenAI Realtime function calling schema) ────────────────

TOOLS = [
    {
        "type": "function",
        "name": "query_token_price",
        "description": (
            "Get the live BNB price of a token via the PancakeSwap V3 Quoter contract. "
            "Call this before quoting a swap so your price is fresh and accurate."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "token_symbol": {
                    "type": "string",
                    "description": "BEP-20 token symbol, e.g. CAKE, USDT, ETH"
                },
                "amount_in_bnb": {
                    "type": "number",
                    "description": "BNB amount to simulate swapping"
                },
            },
            "required": ["token_symbol", "amount_in_bnb"],
        },
    },
    {
        "type": "function",
        "name": "extract_swap_intent",
        "description": (
            "Parse the user's swap request into structured parameters and store the pending intent. "
            "After calling, read back all parameters and ask the user to say 'confirm'."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "token_out_symbol": {
                    "type": "string",
                    "description": "Symbol of the token to buy, e.g. CAKE"
                },
                "amount_in_bnb": {
                    "type": "number",
                    "description": "BNB amount to spend"
                },
                "slippage_pct": {
                    "type": "number",
                    "description": "Slippage tolerance in percent. Default: 0.5"
                },
            },
            "required": ["token_out_symbol", "amount_in_bnb"],
        },
    },
    {
        "type": "function",
        "name": "execute_swap",
        "description": (
            "Execute the pending BNB→token swap on PancakeSwap V3 BSC Mainnet. "
            "ONLY call this after the user has said 'confirm' in response to your parameter readback. "
            "Never call without a prior extract_swap_intent in the same session."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "confirmed": {
                    "type": "boolean",
                    "description": "Must be true — set only after user said confirm"
                },
            },
            "required": ["confirmed"],
        },
    },
]


# ── Tool call handler ─────────────────────────────────────────────────────────

async def handle_tool_call(
    name: str,
    args: dict,
    state: DeFiState,
    executor: SwapExecutor,
    registry: dict,
    max_bnb: float,
) -> str:
    """Execute a tool call. Returns JSON string result for the Realtime API."""

    if name == "query_token_price":
        symbol    = args.get("token_symbol", "").upper()
        amt_bnb   = float(args.get("amount_in_bnb", 0.01))
        address   = resolve_symbol(symbol, registry)
        if not address:
            return json.dumps({"error": f"Unknown token: {symbol}. Try CAKE, USDT, ETH, etc."})
        try:
            amt_wei = executor.w3.to_wei(amt_bnb, "ether")
            fee, out_wei = await asyncio.to_thread(executor.best_fee_tier, address, amt_wei)
            out_human    = float(executor.w3.from_wei(out_wei, "ether"))
            return json.dumps({
                "token_symbol":  symbol,
                "amount_in_bnb": amt_bnb,
                "amount_out":    round(out_human, 6),
                "best_fee_tier": fee,
                "rate":          round(out_human / amt_bnb, 4),
            })
        except Exception as e:
            return json.dumps({"error": str(e)})

    elif name == "extract_swap_intent":
        symbol   = args.get("token_out_symbol", "").upper()
        amt_bnb  = float(args.get("amount_in_bnb", 0))
        slip_pct = float(args.get("slippage_pct", 0.5))
        slippage = slip_pct / 100.0

        if amt_bnb <= 0:
            return json.dumps({"error": "amount_in_bnb must be greater than 0"})
        if amt_bnb > max_bnb:
            return json.dumps({
                "error": f"Amount {amt_bnb} BNB exceeds the configured maximum of {max_bnb} BNB.",
                "max_bnb": max_bnb,
            })
        address = resolve_symbol(symbol, registry)
        if not address:
            return json.dumps({"error": f"Unknown token symbol: {symbol}"})

        # Fresh quote before storing intent
        try:
            amt_wei = executor.w3.to_wei(amt_bnb, "ether")
            fee, out_wei = await asyncio.to_thread(executor.best_fee_tier, address, amt_wei)
            out_human    = float(executor.w3.from_wei(out_wei, "ether"))
        except Exception as e:
            return json.dumps({"error": f"Quote failed: {e}"})

        state.pending_intent = SwapIntent(
            token_out_address=address,
            token_out_symbol=symbol,
            amount_in_bnb=amt_bnb,
            slippage=slippage,
            fee_tier=fee,
        )
        state.confirm_state = ConfirmState.PENDING

        return json.dumps({
            "status":        "pending_confirmation",
            "token_out":     symbol,
            "amount_in_bnb": amt_bnb,
            "expected_out":  round(out_human, 4),
            "slippage_pct":  slip_pct,
            "fee_tier":      fee,
            "readback":      (
                f"I'll swap {amt_bnb} BNB for approximately {round(out_human, 4)} {symbol}, "
                f"slippage capped at {slip_pct}%, fee tier {fee}. "
                f"Say confirm to proceed, or say cancel to abort."
            ),
        })

    elif name == "execute_swap":
        confirmed = args.get("confirmed", False)
        if not confirmed:
            return json.dumps({"error": "confirmed must be true"})
        if state.confirm_state != ConfirmState.PENDING:
            return json.dumps({
                "error": "No pending swap intent. Call extract_swap_intent first."
            })
        if state.pending_intent is None:
            return json.dumps({"error": "Internal error: intent is None"})

        intent = state.pending_intent
        state.confirm_state = ConfirmState.AUTHORIZED
        try:
            tx_hash = await asyncio.to_thread(
                executor.swap,
                intent.token_out_address,
                intent.amount_in_bnb,
                intent.slippage,
            )
        except Exception as e:
            state.confirm_state  = ConfirmState.IDLE
            state.pending_intent = None
            return json.dumps({"error": f"Swap failed: {e}"})

        state.confirm_state  = ConfirmState.IDLE
        state.pending_intent = None

        append_tx_log({
            "hash":       tx_hash,
            "token_out":  intent.token_out_symbol,
            "address":    intent.token_out_address,
            "amount_in":  intent.amount_in_bnb,
            "timestamp":  time.time(),
            "bscscan":    f"https://bscscan.com/tx/{tx_hash}",
        })
        print(f"\n[TX] {tx_hash}", flush=True)
        print(f"[TX] https://bscscan.com/tx/{tx_hash}", flush=True)

        return json.dumps({
            "status":    "confirmed",
            "tx_hash":   tx_hash,
            "token_out": intent.token_out_symbol,
            "amount_in": intent.amount_in_bnb,
            "bscscan":   f"https://bscscan.com/tx/{tx_hash}",
        })

    return json.dumps({"error": f"Unknown tool: {name}"})


# ── Async coroutines ──────────────────────────────────────────────────────────

async def mic_stream(ws, stop_event, mic_muted):
    """Capture mic audio and stream PCM16 to the Realtime API."""
    loop       = asyncio.get_event_loop()
    chunk_size = int(SAMPLE_RATE * CHUNK_MS / 1000)
    silence    = base64.b64encode(b"\x00" * (chunk_size * 2)).decode()

    def callback(indata, frames, time_info, status):
        audio_b64 = silence if mic_muted.is_set() else base64.b64encode(bytes(indata)).decode()
        asyncio.run_coroutine_threadsafe(
            send(ws, {"type": "input_audio_buffer.append", "audio": audio_b64}), loop
        )

    with sd.RawInputStream(
        samplerate=SAMPLE_RATE, blocksize=chunk_size,
        dtype="int16", channels=CHANNELS, callback=callback,
    ):
        print("[mic] Listening... speak anytime.", flush=True)
        while not stop_event.is_set():
            await asyncio.sleep(0.1)


async def screenshot_loop(ws, stop_event, api_key: str):
    """Inject periodic screen descriptions as text context (no response triggered).

    Routes vision through GPT-4o REST API since the Realtime API does not
    support input_image for gpt-4o-realtime-preview.
    """
    interval = int(os.environ.get("SCREENSHOT_INTERVAL_S", "5"))
    while not stop_event.is_set():
        await asyncio.sleep(interval)
        if stop_event.is_set():
            break
        try:
            img         = screenshot_b64()
            description = await asyncio.to_thread(describe_screenshot_sync, img, api_key)
            await send(ws, {
                "type": "conversation.item.create",
                "item": {
                    "type": "message", "role": "user",
                    "content": [
                        {"type": "input_text",
                         "text": f"[Screen update at {time.strftime('%H:%M:%S')}] {description}"}
                    ],
                },
            })
            print(f"[screen] {time.strftime('%H:%M:%S')} — {description[:80]}...", flush=True)
        except Exception as e:
            print(f"[screen] Error: {e}", flush=True)


async def receive_loop(
    ws, stop_event, mic_muted,
    state: DeFiState, executor: SwapExecutor, registry: dict, max_bnb: float,
):
    """Handle all server events: audio playback, transcripts, and tool calls."""
    audio_buf      = bytearray()
    buf_lock       = threading.Lock()
    playback_ready = threading.Event()
    PREBUF         = SAMPLE_RATE * 2 * 150 // 1000   # 150ms prebuffer

    def speaker_callback(outdata, frames, time_info, status):
        needed = frames * 2
        if not playback_ready.is_set():
            outdata[:] = b"\x00" * needed
            return
        with buf_lock:
            avail = min(len(audio_buf), needed)
            if avail > 0:
                outdata[:avail] = bytes(audio_buf[:avail])
                del audio_buf[:avail]
            if avail < needed:
                outdata[avail:] = b"\x00" * (needed - avail)

    with sd.RawOutputStream(
        samplerate=SAMPLE_RATE,
        blocksize=int(SAMPLE_RATE * CHUNK_MS / 1000),
        dtype="int16", channels=CHANNELS,
        callback=speaker_callback, latency="low",
    ):
        try:
            while not stop_event.is_set():
                try:
                    raw = await asyncio.wait_for(ws.recv(), timeout=1.0)
                except asyncio.TimeoutError:
                    continue
                msg = json.loads(raw)
                t   = msg.get("type", "")

                if t == "response.audio.delta":
                    mic_muted.set()
                    pcm = base64.b64decode(msg["delta"])
                    with buf_lock:
                        audio_buf.extend(pcm)
                        if not playback_ready.is_set() and len(audio_buf) >= PREBUF:
                            playback_ready.set()

                elif t == "response.audio_transcript.delta":
                    print(msg.get("delta", ""), end="", flush=True)

                elif t == "response.audio_transcript.done":
                    print(flush=True)

                elif t == "response.done":
                    # Handle tool calls from this response turn
                    function_calls = [
                        item for item in msg.get("response", {}).get("output", [])
                        if item.get("type") == "function_call"
                    ]
                    if function_calls:
                        for item in function_calls:
                            name    = item["name"]
                            call_id = item["call_id"]
                            args    = json.loads(item.get("arguments", "{}"))
                            print(f"\n[tool] {name}({json.dumps(args)})", flush=True)
                            result = await handle_tool_call(
                                name, args, state, executor, registry, max_bnb
                            )
                            print(f"[tool] → {result[:160]}", flush=True)
                            await send(ws, {
                                "type": "conversation.item.create",
                                "item": {
                                    "type":    "function_call_output",
                                    "call_id": call_id,
                                    "output":  result,
                                },
                            })
                        await send(ws, {"type": "response.create"})
                    else:
                        # Audio-only response — drain buffer then unmute mic
                        while True:
                            with buf_lock:
                                if len(audio_buf) == 0:
                                    break
                            await asyncio.sleep(0.05)
                        await asyncio.sleep(0.2)
                        playback_ready.clear()
                        mic_muted.clear()

                elif t == "input_audio_buffer.speech_started":
                    mic_muted.clear()
                    print("\n[you] ...", end="", flush=True)
                    with buf_lock:
                        audio_buf.clear()
                    playback_ready.clear()

                elif t == "input_audio_buffer.speech_stopped":
                    print(" [thinking]", flush=True)

                elif t == "conversation.item.input_audio_transcription.completed":
                    transcript = msg.get("transcript", "").strip()
                    if transcript:
                        print(f"[you] {transcript}", flush=True)

                elif t == "error":
                    print(f"[error] {msg.get('error', msg)}", flush=True)

                elif t == "session.created":
                    print("[connected] Session ready.", flush=True)

                elif t == "session.updated":
                    print("[config] DeFi session configured. Tools active.", flush=True)

        except websockets.exceptions.ConnectionClosed as e:
            print(f"[ws] Connection closed: {e}", flush=True)


# ── Entry point ───────────────────────────────────────────────────────────────

async def main():
    load_env()

    for key in ("OPENAI_API_KEY", "BSC_PRIVATE_KEY", "BSC_RPC_URL"):
        if not os.environ.get(key):
            print(f"Error: {key} not set. Run the gate scripts in gates/.")
            sys.exit(1)

    max_bnb = float(os.environ.get("MAX_SWAP_BNB", "0.01"))

    print("[init] Loading token registry...", flush=True)
    registry = load_registry()
    print(f"[init] {len(registry)} tokens loaded.", flush=True)

    print("[init] Connecting to BSC...", flush=True)
    executor = SwapExecutor(
        private_key=os.environ["BSC_PRIVATE_KEY"],
        max_bnb=max_bnb,
        rpc_url=os.environ["BSC_RPC_URL"],
    )
    bal = executor.w3.eth.get_balance(executor.account.address)
    print(f"[init] Wallet:   {executor.account.address}", flush=True)
    print(f"[init] Balance:  {executor.w3.from_wei(bal, 'ether'):.4f} BNB", flush=True)
    print(f"[init] Max swap: {max_bnb} BNB", flush=True)

    state = DeFiState()

    headers = {
        "Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
        "OpenAI-Beta":   "realtime=v1",
    }

    print("\nConnecting to OpenAI Realtime API...", flush=True)
    async with websockets.connect(WS_URL, additional_headers=headers) as ws:
        await send(ws, {
            "type": "session.update",
            "session": {
                "modalities":                ["audio", "text"],
                "instructions":              SYSTEM_PROMPT,
                "voice":                     "alloy",
                "input_audio_format":        "pcm16",
                "output_audio_format":       "pcm16",
                "input_audio_transcription": {"model": "whisper-1"},
                "turn_detection": {
                    "type":                "server_vad",
                    "threshold":           0.7,
                    "prefix_padding_ms":   300,
                    "silence_duration_ms": 800,
                    "create_response":     True,
                    "interrupt_response":  True,
                },
                "temperature":  0.8,
                "tools":        TOOLS,
                "tool_choice":  "auto",
            },
        })

        # Initial screenshot — describe via REST API, inject as text, trigger greeting
        try:
            print("[screen] Capturing initial screenshot...", flush=True)
            img         = screenshot_b64()
            description = await asyncio.to_thread(
                describe_screenshot_sync, img, os.environ["OPENAI_API_KEY"]
            )
            await send(ws, {
                "type": "conversation.item.create",
                "item": {
                    "type": "message", "role": "user",
                    "content": [
                        {"type": "input_text",
                         "text": f"Here is my current screen: {description}"},
                    ],
                },
            })
            await send(ws, {"type": "response.create"})
            print(f"[screen] Initial capture: {description[:80]}...", flush=True)
        except Exception as e:
            print(f"[screen] Initial capture failed: {e}", flush=True)

        stop_event = asyncio.Event()
        mic_muted  = asyncio.Event()

        try:
            await asyncio.gather(
                mic_stream(ws, stop_event, mic_muted),
                screenshot_loop(ws, stop_event, os.environ["OPENAI_API_KEY"]),
                receive_loop(ws, stop_event, mic_muted, state, executor, registry, max_bnb),
            )
        except KeyboardInterrupt:
            pass
        finally:
            stop_event.set()
            print("\n[done] Goodbye.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[done] Goodbye.")
