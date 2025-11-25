"""Risk management helpers: position sizing, stop-loss helpers, trade manager.

This module provides:
- PositionSizer: compute quantity based on balance, risk fraction and stop distance.
- StopLoss: helpers to compute stop prices from distance or percent.
- TradeManager: in-memory manager to enforce max concurrent trades.

These utilities are intentionally simple and meant as a starting point — adapt
them to your broker's sizing semantics and account currency. Always test with
dry-run/demo accounts before using live funds.
"""
from typing import Optional
import threading


class PositionSizer:
    """Compute position size using fixed-fraction risk model.

    Examples:
    - size_by_percent_stop(balance=10000, price=100, stop_percent=0.02, risk_fraction=0.01)
      => risk $ = 10000 * 0.01 = $100. Stop distance = 100 * 0.02 = $2. Quantity = 100/2 = 50 units.
    - size_by_price_stop(balance, price, stop_price, risk_fraction)
    """

    def __init__(self, risk_fraction: float = 0.01) -> None:
        if not 0 < risk_fraction < 1:
            raise ValueError("risk_fraction must be between 0 and 1")
        self.risk_fraction = risk_fraction

    def size_by_percent_stop(self, balance: float, price: float, stop_percent: float) -> float:
        """Return quantity given stop distance as percent (e.g., 0.02 for 2%)."""
        if stop_percent <= 0:
            raise ValueError("stop_percent must be > 0")
        dollar_risk = balance * self.risk_fraction
        stop_amount = abs(price * stop_percent)
        if stop_amount == 0:
            raise ValueError("stop_amount evaluated to zero")
        qty = dollar_risk / stop_amount
        return qty

    def size_by_price_stop(self, balance: float, price: float, stop_price: float) -> float:
        """Return quantity given an absolute stop price (stop_price)."""
        stop_distance = abs(price - stop_price)
        if stop_distance <= 0:
            raise ValueError("stop_price must produce non-zero distance from price")
        dollar_risk = balance * self.risk_fraction
        qty = dollar_risk / stop_distance
        return qty

    def size_by_dollar_risk(self, dollar_risk: float, price: float) -> float:
        """Return quantity to risk a fixed dollar amount."""
        if dollar_risk <= 0:
            raise ValueError("dollar_risk must be > 0")
        qty = dollar_risk / price
        return qty


class StopLoss:
    """Helpers for computing stop prices.

    `side` is 'buy' or 'sell'. For a buy, the stop is below the entry price; for
    a sell, the stop is above the entry price.
    """

    @staticmethod
    def price_from_percent(entry_price: float, side: str, percent: float) -> float:
        if percent <= 0:
            raise ValueError("percent must be > 0")
        side = side.lower()
        if side == "buy":
            return entry_price * (1.0 - percent)
        if side == "sell":
            return entry_price * (1.0 + percent)
        raise ValueError("side must be 'buy' or 'sell'")

    @staticmethod
    def price_from_distance(entry_price: float, side: str, distance: float) -> float:
        if distance <= 0:
            raise ValueError("distance must be > 0")
        side = side.lower()
        if side == "buy":
            return entry_price - abs(distance)
        if side == "sell":
            return entry_price + abs(distance)
        raise ValueError("side must be 'buy' or 'sell'")


class TradeManager:
    """In-memory manager to limit concurrent open trades.

    Use `register_open` and `register_close` to track trades. Thread-safe.
    """

    def __init__(self, max_concurrent_trades: int = 3) -> None:
        if max_concurrent_trades < 1:
            raise ValueError("max_concurrent_trades must be >= 1")
        self.max_concurrent_trades = max_concurrent_trades
        self._open_trades = set()
        self._lock = threading.Lock()

    def can_open(self) -> bool:
        with self._lock:
            return len(self._open_trades) < self.max_concurrent_trades

    def register_open(self, trade_id: str) -> bool:
        """Register an open trade. Returns True if registered, False if limit reached."""
        with self._lock:
            if len(self._open_trades) >= self.max_concurrent_trades:
                return False
            self._open_trades.add(trade_id)
            return True

    def register_close(self, trade_id: str) -> None:
        with self._lock:
            self._open_trades.discard(trade_id)

    def open_count(self) -> int:
        with self._lock:
            return len(self._open_trades)


__all__ = ["PositionSizer", "StopLoss", "TradeManager"]
