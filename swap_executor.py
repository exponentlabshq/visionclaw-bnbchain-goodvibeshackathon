"""PancakeSwap V3 swap executor.

No AI dependencies — pure web3.py.
Addresses and ABIs loaded from abi/ directory built by Gate 5.
QuoterV2 struct-style interface verified live by Gate 6.
"""
import json
from pathlib import Path

from web3 import Web3
from eth_account import Account

_BASE = Path(__file__).parent

_ADDRESSES  = json.loads((_BASE / "abi" / "addresses.json").read_text())
_ROUTER_ABI = json.loads((_BASE / "abi" / "router_v3.json").read_text())
_QUOTER_ABI = json.loads((_BASE / "abi" / "quoter_v3.json").read_text())

ROUTER_ADDR = _ADDRESSES["ROUTER_V3"]   # 0x13f4EA83D0bd40E75C8222255bc855a974568Dd4
QUOTER_ADDR = _ADDRESSES["QUOTER_V3"]   # 0xB048Bbc1Ee6b733FFfCFb9e9CeF7375518e25997
WBNB        = _ADDRESSES["WBNB"]        # 0xbb4CdB9CBd36B01bD1cBaEBF2De08d9173bc095c
CHAIN_ID    = _ADDRESSES["CHAIN_ID"]    # 56


class SwapExecutor:
    def __init__(self, private_key: str, max_bnb: float, rpc_url: str):
        self.w3      = Web3(Web3.HTTPProvider(rpc_url))
        self.account = Account.from_key(private_key)
        self.max_bnb = max_bnb
        self.router  = self.w3.eth.contract(
            address=self.w3.to_checksum_address(ROUTER_ADDR), abi=_ROUTER_ABI
        )
        self.quoter  = self.w3.eth.contract(
            address=self.w3.to_checksum_address(QUOTER_ADDR), abi=_QUOTER_ABI
        )
        self.wbnb    = self.w3.to_checksum_address(WBNB)

    def quote(self, token_out: str, amount_in_wei: int, fee: int) -> int:
        """QuoterV2 struct-style read call. Returns amountOut in wei.

        Gate 6 confirmed this interface live on BSC Mainnet:
          fee=500  → 4.7249 CAKE per 0.01 BNB
          fee=2500 → 4.7234 CAKE
          fee=10000 → 4.6587 CAKE
        """
        result = self.quoter.functions.quoteExactInputSingle({
            "tokenIn":           self.wbnb,
            "tokenOut":          self.w3.to_checksum_address(token_out),
            "amountIn":          amount_in_wei,
            "fee":               fee,
            "sqrtPriceLimitX96": 0,
        }).call()
        # Returns (amountOut, sqrtPriceX96After, initializedTicksCrossed, gasEstimate)
        return result[0]

    def best_fee_tier(self, token_out: str, amount_in_wei: int) -> tuple[int, int]:
        """Try all 3 PancakeSwap V3 fee tiers. O(log 3) = O(1).
        Returns (best_fee, best_amountOut_wei).
        """
        best_out, best_fee = 0, 500
        for fee in [500, 2500, 10000]:
            try:
                out = self.quote(token_out, amount_in_wei, fee)
                if out > best_out:
                    best_out, best_fee = out, fee
            except Exception:
                pass
        return best_fee, best_out

    def swap(self, token_out: str, amount_in_bnb: float,
             slippage: float = 0.005) -> str:
        """Execute BNB → token via PancakeSwap V3 exactInputSingle.

        Native BNB is sent as tx.value; the SmartRouter wraps it to WBNB
        internally before executing the pool swap.

        Returns: tx hash hex string (0x-prefixed).
        Raises:  AssertionError if cap exceeded or tx reverts.
        """
        assert amount_in_bnb <= self.max_bnb, (
            f"Exceeds max cap of {self.max_bnb} BNB (requested {amount_in_bnb})"
        )
        amount_in_wei      = self.w3.to_wei(amount_in_bnb, "ether")
        fee, expected_out  = self.best_fee_tier(token_out, amount_in_wei)
        assert expected_out > 0, "No quote available — pool may be illiquid"
        min_out            = int(expected_out * (1 - slippage))
        token_out_cs       = self.w3.to_checksum_address(token_out)

        tx = self.router.functions.exactInputSingle({
            "tokenIn":           self.wbnb,
            "tokenOut":          token_out_cs,
            "fee":               fee,
            "recipient":         self.account.address,
            "amountIn":          amount_in_wei,
            "amountOutMinimum":  min_out,
            "sqrtPriceLimitX96": 0,
        }).build_transaction({
            "from":     self.account.address,
            "value":    amount_in_wei,          # native BNB → router wraps to WBNB
            "gas":      300_000,
            "gasPrice": self.w3.eth.gas_price,
            "nonce":    self.w3.eth.get_transaction_count(self.account.address),
            "chainId":  CHAIN_ID,
        })

        signed  = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed.raw_transaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
        assert receipt.status == 1, f"Transaction reverted: {tx_hash.hex()}"
        return receipt.transactionHash.hex()
