import json
import time
import random
from typing import List, Dict, Any, Optional
from ..adapter import BrokerAdapter

try:
    from websocket import create_connection, WebSocketTimeoutException
except Exception:  # pragma: no cover - import error handled at runtime
    create_connection = None


class DerivAdapter(BrokerAdapter):
    """Deriv adapter with simulated and basic live market-data support.

    Live implementation uses Deriv's WebSocket API for market data and
    historical ticks. Order placement for live mode is left as NotImplemented
    to avoid accidental trades; implement carefully with contract details.
    """

    DEFAULT_ENDPOINT = "wss://ws.binaryws.com/websockets/v3"

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.token = config.get("token")
        self.endpoint = config.get("endpoint", self.DEFAULT_ENDPOINT)
        self._markets = config.get("markets", ["R_100", "BTCUSD", "EURUSD"])
        self.ws = None

    def connect(self) -> None:
        if self.simulated:
            print("DerivAdapter: running in simulated mode")
            return

        if create_connection is None:
            raise RuntimeError("websocket-client is required for live mode")

        # Open websocket and authorize
        self.ws = create_connection(self.endpoint, timeout=5)
        if not self.token:
            raise ValueError("DerivAdapter: API token is required for live mode")

        auth_req = {"authorize": self.token}
        self.ws.send(json.dumps(auth_req))
        try:
            raw = self.ws.recv()
        except WebSocketTimeoutException:
            raise RuntimeError("DerivAdapter: authorization timed out")
        resp = json.loads(raw)
        if resp.get("error"):
            raise RuntimeError(f"Deriv auth error: {resp}")
        if resp.get("authorize"):
            print("DerivAdapter: authorized")

    def get_markets(self) -> List[str]:
        return self._markets

    def _ws_request(self, payload: Dict[str, Any], timeout: float = 5.0) -> Dict[str, Any]:
        if self.simulated:
            raise RuntimeError("_ws_request called in simulated mode")
        if not self.ws:
            raise RuntimeError("WebSocket not connected")
        self.ws.settimeout(timeout)
        self.ws.send(json.dumps(payload))
        raw = self.ws.recv()
        return json.loads(raw)

    def get_price(self, symbol: str) -> float:
        if self.simulated:
            base = 100.0 + abs(hash(symbol)) % 100
            price = base + random.uniform(-1.0, 1.0)
            return round(price, 5)

        # Request a single tick
        req = {"ticks": symbol, "subscribe": 0}
        resp = self._ws_request(req)
        tick = resp.get("tick")
        if not tick:
            raise RuntimeError(f"No tick data: {resp}")
        return float(tick.get("quote"))

    def get_historical_prices(self, symbol: str, window: int) -> List[float]:
        if self.simulated:
            prices = []
            p = 100.0 + (abs(hash(symbol)) % 100)
            for i in range(window):
                p = p + random.uniform(-1.5, 1.5)
                prices.append(round(p, 5))
            return prices

        # Use ticks_history to fetch recent ticks. Note: Deriv has limits; adjust params.
        req = {
            "ticks_history": symbol,
            "end": "latest",
            "count": window,
            "adjust_start_time": 1,
        }
        resp = self._ws_request(req, timeout=10.0)
        history = resp.get("history") or resp.get("candles")
        if not history:
            # Some responses return 'history' object with 'prices' key
            if isinstance(resp.get("history"), dict) and resp["history"].get("prices"):
                return [float(x) for x in resp["history"]["prices"]]
            raise RuntimeError(f"No history data: {resp}")

        # 'history' may be a dict with 'prices' or a list of records
        if isinstance(history, dict) and history.get("prices"):
            return [float(x) for x in history["prices"]]

        # If history is a list of dicts with 'close' or 'quote'
        prices = []
        for entry in history:
            if isinstance(entry, dict):
                v = entry.get("close") or entry.get("quote") or entry.get("price")
                if v is not None:
                    prices.append(float(v))
            else:
                prices.append(float(entry))
        return prices

    def place_order(self, symbol: str, side: str, amount: float) -> Dict[str, Any]:
        # Implement a safe, confirmable live order flow for Deriv.
        if self.simulated:
            print(f"[SIM] Place {side} {amount} of {symbol}")
            return {"status": "simulated", "symbol": symbol, "side": side, "amount": amount}

        # Safety gate: require explicit config flag to allow live buys.
        if not self.config.get("confirm_live_orders", False):
            raise RuntimeError("DerivAdapter: live order placement is disabled by configuration. Set 'confirm_live_orders: true' to allow this (use with caution).")

        # Build a simple proposal. Contract parameters must be adapted to your account/intent.
        contract_type = self.config.get("contract_type", "CALL")
        amount_str = str(amount)
        proposal_req = {
            "proposal": 1,
            "amount": amount_str,
            "basis": "stake",
            "contract_type": contract_type,
            "symbol": symbol,
        }
        prop_resp = self._ws_request(proposal_req)
        proposal = prop_resp.get("proposal")
        if not proposal:
            raise RuntimeError(f"No proposal received: {prop_resp}")

        ask_price = proposal.get("ask_price") or proposal.get("price") or proposal.get("display_value")
        proposal_id = proposal.get("id") or proposal.get("proposal_id")
        if not proposal_id or ask_price is None:
            raise RuntimeError(f"Malformed proposal: {proposal}")

        # If the user wants automatic buy, require confirm_live_orders=True and proceed to buy.
        buy_req = {"buy": proposal_id, "price": ask_price}
        buy_resp = self._ws_request(buy_req)
        return buy_resp

    def close(self) -> None:
        if self.ws:
            try:
                self.ws.close()
            except Exception:
                pass
