import time
import hmac
import hashlib
import requests
from typing import List, Dict, Any
from ..adapter import BrokerAdapter


class BinanceAdapter(BrokerAdapter):
    """Adapter for Binance Spot REST API.

    Supports unauthenticated price queries and authenticated market orders.
    Configure `api_key` and `api_secret` in config for live trading.
    """

    BASE = "https://api.binance.com"

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = config.get("api_key")
        self.api_secret = config.get("api_secret")
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def connect(self) -> None:
        if self.simulated:
            print("BinanceAdapter: running in simulated mode")
        else:
            if not (self.api_key and self.api_secret):
                raise ValueError("BinanceAdapter: api_key and api_secret required for live mode")
            print("BinanceAdapter: ready (live)")

    def get_markets(self) -> List[str]:
        # Could fetch exchangeInfo; return configured symbols fallback
        return self.config.get("markets", ["BTCUSDT", "ETHUSDT"])

    def get_price(self, symbol: str) -> float:
        resp = self.session.get(f"{self.BASE}/api/v3/ticker/price", params={"symbol": symbol})
        resp.raise_for_status()
        data = resp.json()
        return float(data["price"])

    def get_historical_prices(self, symbol: str, window: int) -> List[float]:
        # Use klines endpoint, interval 1m by default
        params = {"symbol": symbol, "interval": "1m", "limit": window}
        resp = self.session.get(f"{self.BASE}/api/v3/klines", params=params)
        resp.raise_for_status()
        data = resp.json()
        # kline format: [openTime, open, high, low, close, ...]
        return [float(k[4]) for k in data]

    def _sign(self, data: Dict[str, Any]) -> str:
        query = "&".join([f"{k}={data[k]}" for k in sorted(data)])
        return hmac.new(self.api_secret.encode(), query.encode(), hashlib.sha256).hexdigest()

    def place_order(self, symbol: str, side: str, amount: float) -> Dict[str, Any]:
        if self.simulated:
            print(f"[SIM] Binance place {side} {amount} {symbol}")
            return {"status": "simulated", "symbol": symbol, "side": side, "amount": amount}

        # Place a MARKET order. `amount` is treated as quantity.
        ts = int(time.time() * 1000)
        data = {"symbol": symbol, "side": side.upper(), "type": "MARKET", "quantity": amount, "timestamp": ts}
        signature = self._sign(data)
        data["signature"] = signature
        resp = self.session.post(f"{self.BASE}/api/v3/order", params=data)
        resp.raise_for_status()
        return resp.json()

    def close(self) -> None:
        try:
            self.session.close()
        except Exception:
            pass
