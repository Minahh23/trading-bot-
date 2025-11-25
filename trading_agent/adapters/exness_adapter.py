from typing import List, Dict, Any
from ..adapter import BrokerAdapter


class ExnessAdapter(BrokerAdapter):
    """Adapter scaffold for Exness.

    This file is a template — implement Exness REST/WebSocket API calls here.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = config.get("api_key")

    def connect(self) -> None:
        if self.simulated:
            print("ExnessAdapter: running in simulated mode")
        else:
            print("ExnessAdapter: live mode requested but not implemented")
            raise NotImplementedError("Exness live mode not implemented in scaffold")

    def get_markets(self) -> List[str]:
        return ["EURUSD", "GBPUSD", "BTCUSD"]

    def get_price(self, symbol: str) -> float:
        # Simulated random price
        import random

        base = 1.0 if "USD" in symbol and not symbol.startswith("BTC") else 100.0
        return round(base + random.uniform(-0.5, 0.5), 5)

    def get_historical_prices(self, symbol: str, window: int) -> List[float]:
        import random

        base = 1.0 if "USD" in symbol and not symbol.startswith("BTC") else 100.0
        return [round(base + random.uniform(-1, 1), 5) for _ in range(window)]

    def place_order(self, symbol: str, side: str, amount: float) -> Dict[str, Any]:
        if self.simulated:
            print(f"[SIM] Exness place {side} {amount} {symbol}")
            return {"status": "simulated", "symbol": symbol}
        else:
            raise NotImplementedError("Exness live mode not implemented in scaffold")

    def close(self) -> None:
        pass
