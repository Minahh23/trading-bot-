import requests
from typing import List, Dict, Any
from ..adapter import BrokerAdapter


class OandaAdapter(BrokerAdapter):
    """Adapter scaffold for OANDA REST API (v3).

    Requires `account_id` and `token` in config for live trading.
    This implementation provides pricing and a basic order placement method.
    """

    PRACTICE_BASE = "https://api-fxpractice.oanda.com"
    LIVE_BASE = "https://api-fxtrade.oanda.com"

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.token = config.get("token")
        self.account_id = config.get("account_id")
        self.base = self.PRACTICE_BASE if config.get("practice", True) else self.LIVE_BASE
        self.session = requests.Session()
        if self.token:
            self.session.headers.update({"Authorization": f"Bearer {self.token}"})

    def connect(self) -> None:
        if self.simulated:
            print("OandaAdapter: running in simulated mode")
        else:
            if not (self.token and self.account_id):
                raise ValueError("OandaAdapter: token and account_id required for live mode")
            print("OandaAdapter: ready (live)")

    def get_markets(self) -> List[str]:
        return self.config.get("markets", ["EUR_USD", "USD_JPY"])

    def get_price(self, symbol: str) -> float:
        if self.simulated:
            import random

            return round(1.0 + random.uniform(-0.01, 0.01), 5)

        params = {"instruments": symbol}
        resp = self.session.get(f"{self.base}/v3/accounts/{self.account_id}/pricing", params=params)
        resp.raise_for_status()
        data = resp.json()
        prices = data.get("prices", [])
        if not prices:
            raise RuntimeError("No pricing data returned")
        # take mid of first price
        p = prices[0]
        bids = p.get("bids", [])
        asks = p.get("asks", [])
        if bids and asks:
            bid = float(bids[0]["price"]) if isinstance(bids[0], dict) else float(bids[0][0])
            ask = float(asks[0]["price"]) if isinstance(asks[0], dict) else float(asks[0][0])
            return (bid + ask) / 2.0
        # fallback
        return float(p.get("closeoutBid", 0) or p.get("closeoutAsk", 0))

    def get_historical_prices(self, symbol: str, window: int) -> List[float]:
        if self.simulated:
            import random

            return [round(1.0 + random.uniform(-0.01, 0.01), 5) for _ in range(window)]

        params = {"count": window, "granularity": "M1"}
        resp = self.session.get(f"{self.base}/v3/instruments/{symbol}/candles", params=params)
        resp.raise_for_status()
        data = resp.json()
        candles = data.get("candles", [])
        return [float(c["mid"]["c"]) for c in candles]

    def place_order(self, symbol: str, side: str, amount: float) -> Dict[str, Any]:
        if self.simulated:
            print(f"[SIM] OANDA place {side} {amount} {symbol}")
            return {"status": "simulated", "symbol": symbol}

        payload = {
            "order": {
                "instrument": symbol,
                "units": str(int(amount)) if side.lower() == "buy" else str(-int(amount)),
                "type": "MARKET",
                "positionFill": "DEFAULT",
            }
        }
        resp = self.session.post(f"{self.base}/v3/accounts/{self.account_id}/orders", json=payload)
        resp.raise_for_status()
        return resp.json()

    def close(self) -> None:
        try:
            self.session.close()
        except Exception:
            pass
