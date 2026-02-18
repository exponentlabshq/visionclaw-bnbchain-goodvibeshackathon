"""Token registry: O(1) BEP-20 symbol → checksummed address lookup.

Loaded once at startup from token_registry.json (built by Gate 7).
All runtime lookups are O(1) dict access — no network calls.
"""
import json
from pathlib import Path

TokenRegistry = dict[str, str]  # symbol (uppercase) → checksummed address


def load_registry(path: str = "token_registry.json") -> TokenRegistry:
    """O(n) load at startup. Must run AFTER gates/gate7_build_token_registry.py."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(
            f"{path} not found. Run: python3 gates/gate7_build_token_registry.py"
        )
    return json.loads(p.read_text())


def resolve_symbol(symbol: str, registry: TokenRegistry) -> str | None:
    """O(1) lookup. Returns checksummed address or None if symbol unknown."""
    return registry.get(symbol.upper())
