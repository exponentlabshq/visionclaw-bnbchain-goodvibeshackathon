# VisionClaw DeFi — Voice-First BNB Swap Agent

**Good Vibes Only: OpenClaw Edition | BNBChain Hackathon**  
Track: Agent (AI Agent × Onchain Actions) + DeFi

<p align="center">
  <img src="VisionClaw-Thumbnail.jpeg" alt="VisionClaw Thumbnail" width="400" />
</p>

<p align="center">
  <img src="infographic.jpeg" alt="VisionClaw DeFi Infographic" width="600" />
</p>

---

## What It Does

VisionClaw DeFi is a Python-native AI agent that **watches your screen**, **hears your voice**, and **executes BNB → token swaps on BSC Mainnet** via PancakeSwap V3 — with **zero browser clicks**, **zero OpenClaw**, and **zero MetaMask popups**.

| Feature | Description |
|---------|-------------|
| Vision | macOS `screencapture` → GPT-4o REST → screen context as text |
| Voice | OpenAI Realtime API (full-duplex) for speech in/out |
| Swap | web3.py + PancakeSwap V3 SmartRouter on BSC Mainnet |
| Wallet | BIP-39/44 generated with zero clicks (eth_account) |

---

## Live Demo

**Swap:** 0.005 BNB → 2.36 CAKE on BSC Mainnet  
**TX:** [0xcff3c85883cd624e9b15c27a490c32ad2313a4f7ebfc21fb888a7b188a8d482f](https://bscscan.com/tx/0xcff3c85883cd624e9b15c27a490c32ad2313a4f7ebfc21fb888a7b188a8d482f)

---

## Quick Start

1. **Prerequisites:** Python 3.11+, macOS, `brew install portaudio`
2. **Install:** `pip install -r requirements.txt`
3. **Env:** Copy `.env.example` to `.env` and fill in `OPENAI_API_KEY`, `BSC_PRIVATE_KEY`, `BSC_RPC_URL` (see `docs/TECHNICAL.md`)
4. **Gates:** Run `gates/gate0_verify_env.py` through `gate12_dry_run.py` (13 gates)
5. **Run:** `python3 vision_defi.py` — open PancakeSwap in browser, speak your swap

---

## Documentation

| Document | Purpose |
|----------|---------|
| [docs/PROJECT.md](docs/PROJECT.md) | Problem, solution, impact, roadmap |
| [docs/TECHNICAL.md](docs/TECHNICAL.md) | Architecture, setup, demo guide |
| [post-mortem.md](post-mortem.md) | Build recap, verification, forensic accounting |
| [bsc.address](bsc.address) | On-chain addresses (SmartRouter, Quoter, WBNB, CAKE) |

**Initial prompt** (AI-first build from first prompt to live TX):

<p align="center">
  <img src="initial-prompt.jpeg" alt="Initial prompt" width="600" />
</p>

---

## Structure

```
hackathon-starter-kit-main/
├── vision_defi.py       # Main agent (tools, ConfirmState, vision, voice)
├── swap_executor.py     # QuoterV2 + SmartRouter, web3.py
├── token_registry.py    # 883 BEP-20 tokens
├── requirements.txt     # Python dependencies
├── .env.example         # Env template (copy to .env)
├── gates/               # 13-gate PRE-PRD critical path
├── abi/                 # router_v3.json, quoter_v3.json, addresses.json
├── docs/                # PROJECT.md, TECHNICAL.md, EXTRAS.md
└── post-mortem.md       # Full build report
```
