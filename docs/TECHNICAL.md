# Technical: VisionClaw DeFi — Architecture, Setup & Demo

**Good Vibes Only: OpenClaw Edition | BNBChain Hackathon**

---

## 1. Architecture

- **System overview:** Python-native agent. macOS `screencapture` → JPEG; GPT-4o REST API describes screen as text; OpenAI Realtime WebSocket for voice; 3 tools (query_price, extract_intent, execute_swap); web3.py + PancakeSwap V3 SmartRouter for on-chain execution.
- **Components:** `vision_defi.py` (main loop, tools, ConfirmState), `swap_executor.py` (QuoterV2 + SmartRouter), `token_registry.py` (883 BEP-20 tokens), `abi/` (router_v3.json, quoter_v3.json, addresses.json).
- **Data flow:** Screenshot every 5s → GPT-4o REST → text injected as `input_text` into Realtime session → User speaks → Tool call → execute_swap signs and broadcasts via web3.py.
- **On-chain vs off-chain:** Swap settles on BSC Mainnet. Vision, voice, and intent extraction are off-chain (OpenAI).
- **Security:** ConfirmState gate (user must say "confirm"); MAX_SWAP_BNB cap; amountOutMinimum (slippage); private key in .env only.

```mermaid
flowchart TB
    subgraph Mac
        SC[screencapture]
        SD[sounddevice]
    end
    subgraph Python
        VD[vision_defi.py]
        SE[swap_executor.py]
        TR[token_registry.py]
    end
    subgraph OpenAI
        REST[GPT-4o REST]
        WS[Realtime WebSocket]
    end
    subgraph BSC
        RPC[BSC RPC]
        ROUTER[PancakeSwap V3 Router]
    end
    SC --> VD
    SD --> VD
    VD --> REST
    VD --> WS
    VD --> SE
    SE --> TR
    SE --> RPC
    RPC --> ROUTER
```

---

## 2. Setup & Run

### Prerequisites

- Python 3.11+
- macOS (screencapture, Screen Recording permission)
- `brew install portaudio`
- Dependencies: web3, eth-account, sounddevice, websockets, requests, numpy

### Environment

Create `.env`:

```
OPENAI_API_KEY=sk-...
BSC_PRIVATE_KEY=0x...        # from gate1_generate_wallet.py
BSC_RPC_URL=https://bsc-dataseed.binance.org/
MAX_SWAP_BNB=0.02
SLIPPAGE_PCT=0.5
```

### Install

```bash
pip install -r requirements.txt
```

### Pre-PRD Gates (run in order)

```bash
python3 gates/gate0_verify_env.py
python3 gates/gate1_generate_wallet.py
python3 gates/gate2_verify_openai.py
python3 gates/gate3_verify_bsc_rpc.py
python3 gates/gate4_check_balance.py   # fund wallet first
python3 gates/gate5_write_abis.py
python3 gates/gate6_verify_quoter.py
python3 gates/gate7_build_token_registry.py
python3 gates/gate8_verify_screencapture.py
python3 gates/gate9_verify_audio.py
python3 gates/gate10_verify_screencapture_perf.py
python3 gates/gate11_verify_realtime_ws.py
python3 gates/gate12_dry_run.py
```

### Run

```bash
python3 vision_defi.py
```

- Open PancakeSwap (pancakeswap.finance) in Chrome or Safari.
- Grant Screen Recording permission to Terminal.
- Speak: "I'd like to swap 0.005 BNB for CAKE."
- AI reads back params. Say: "Confirm."
- Swap broadcasts; TX hash printed and on BscScan.

---

## 3. Demo Guide

### Access

- **Local:** `python3 vision_defi.py` (macOS, PancakeSwap open in browser)
- **Network:** BSC Mainnet (chain ID 56)

### User flow

1. Start agent. Wallet balance and token count printed.
2. AI greets: *"I see you have BNB and CAKE selected..."*
3. User: *"Swap 0.005 BNB for CAKE."*
4. AI: *"I'll swap 0.005 BNB for approximately 2.36 CAKE. Say confirm."*
5. User: *"Confirm."*
6. Agent broadcasts; prints TX hash. AI: *"The swap is confirmed."*

### Key actions

- Run gates 0–12 to validate environment.
- Verify onchain: https://bscscan.com/tx/0xcff3c85883cd624e9b15c27a490c32ad2313a4f7ebfc21fb888a7b188a8d482f

### Troubleshooting

| Issue | Fix |
|-------|-----|
| Screen Recording denied | System Settings → Privacy → Screen Recording → Terminal |
| PortAudio error | `brew install portaudio` |
| Gate 4 balance = 0 | Fund wallet (see transaction-details.md) |
| Gate 11 temperature error | Use temp ≥ 0.6 (fix in gate11) |
