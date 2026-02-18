# Image Prompt: VisionClaw DeFi — Detailed Infographic

Use this prompt to generate a detailed infographic for the VisionClaw DeFi solution. The image should be professional, accurate, and suitable for hackathon presentation or documentation.

---

## Full Prompt

**Create a detailed, professional infographic for "VisionClaw DeFi" — a voice-first BNB swap agent built for the BNBChain hackathon. The infographic should have a clean, modern layout with a dark or gradient background (deep blue/teal to suggest DeFi and BNBChain branding). Use a clear visual hierarchy with distinct sections.**

### Header Section
- **Title:** "VisionClaw DeFi — Voice-First BNB Swap Agent"
- **Subtitle:** "Good Vibes Only: OpenClaw Edition | BNBChain Hackathon"
- **Track badge:** "Agent (AI × Onchain Actions) + DeFi"

### Problem Section (left or top)
- **Label:** "The Problem"
- **Content:** BNBChain investors browsing PancakeSwap must manually read liquidity/price data, switch tabs, and confirm MetaMask popups. No ambient intelligence connects what they *see* on screen to what they can *do* onchain via natural speech.
- **Visual:** Icon of a user overwhelmed by browser tabs, MetaMask popup, and manual data entry.

### Solution Pillars (three prominent badges or pillars)
- **"Zero Browser Clicks"** — All actions via voice and CLI
- **"Zero OpenClaw"** — Direct BSC RPC, minimal attack surface
- **"Zero MetaMask"** — web3.py signs transactions, no browser wallet

### Architecture Flow (center, flowchart style)
Show a left-to-right or top-to-bottom flow with clear arrows:

1. **User** — Browsing PancakeSwap in Chrome/Safari (icon: laptop + browser)
2. **macOS screencapture** — Captures screen every 5s, JPEG (~116ms latency) (icon: camera/screen)
3. **GPT-4o REST** — Describes screen as text (vision pipeline workaround) (icon: eye + document)
4. **OpenAI Realtime API** — Full-duplex voice: mic in, speaker out, 24kHz PCM16 (icon: microphone + speaker)
5. **vision_defi.py** — Main agent with 3 tools (icon: brain/cog)
6. **swap_executor.py** — QuoterV2 + SmartRouter, web3.py (icon: gear)
7. **BSC Mainnet** — PancakeSwap V3, chain ID 56 (icon: blockchain/link)
8. **BscScan** — TX hash proof (icon: checkmark/verified)

### The 3 Tools (compact callout box)
- `query_token_price` — Get quote for token + amount
- `extract_swap_intent` — Parse user intent (token, amount, slippage)
- `execute_swap` — Sign and broadcast via web3.py

### ConfirmState Machine (small state diagram)
- **IDLE** → (user speaks swap) → **PENDING** → (user says "Confirm") → **AUTHORIZED** → (TX broadcast) → **IDLE**
- Show this as a circular or linear state diagram with arrows.

### User Voice Flow (conversation bubble style)
- **User:** "I'd like to swap 0.005 BNB for CAKE."
- **AI:** "I'll swap 0.005 BNB for approximately 2.36 CAKE, slippage 0.5%, fee tier 500. Say confirm."
- **User:** "Confirm."
- **AI:** "The swap is confirmed. Check BscScan for details."

### Live Demo Proof (highlighted box)
- **Swap:** 0.005 BNB → 2.36 CAKE
- **Chain:** BSC Mainnet
- **Router:** PancakeSwap V3 SmartRouter (0x13f4EA...4)
- **TX Hash:** 0xcff3c85883cd624e9b15c27a490c32ad2313a4f7ebfc21fb888a7b188a8d482f
- **BscScan:** Verified onchain

### Technical Specs (compact table or list)
- **Token registry:** 883 BEP-20 tokens (PancakeSwap API)
- **Fee tiers:** 500, 2500, 10000 (best selected automatically)
- **Slippage cap:** 0.5%
- **Wallet:** BIP-39/44, zero-click generation (eth_account)
- **13-gate PRE-PRD:** All gates passed before product run

### Security (small shield/badge section)
- ConfirmState gate (must say "confirm")
- MAX_SWAP_BNB hard cap
- amountOutMinimum (slippage protection)
- Private key in .env only, never passed to OpenAI

### Footer
- **Built with:** Claude Code (Sonnet 4.6) | Python 3.11+ | web3.py | OpenAI Realtime API
- **Reproducible:** PRD + PRE-PRD + 3 Python files

---

## Shorter Alternative (for simpler infographic)

**Create a sleek infographic titled "VisionClaw DeFi" with: (1) Three pillars: Zero Clicks, Zero OpenClaw, Zero MetaMask; (2) A horizontal flow: User speaks → Screen captured → GPT-4o describes → Realtime API voices → Tools called → web3.py broadcasts to BSC → BscScan proof; (3) A callout: "0.005 BNB → 2.36 CAKE | TX: 0xcff3c85...482f | BSC Mainnet"; (4) ConfirmState: IDLE → PENDING → AUTHORIZED → IDLE. Modern DeFi/crypto aesthetic, dark background, clear typography.**
