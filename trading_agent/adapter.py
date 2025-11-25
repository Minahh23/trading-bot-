from abc import ABC, abstractmethod
from typing import List, Dict, Any


class BrokerAdapter(ABC):
    """Abstract broker adapter. Implement per-broker.

    Methods should be safe to call in simulated/dry-run mode.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.simulated = bool(config.get("simulated", True))

    @abstractmethod
    def connect(self) -> None:
        """Prepare connection (auth, websockets, etc.)"""

    @abstractmethod
    def get_markets(self) -> List[str]:
        """Return list of tradable symbols/pairs."""

    @abstractmethod
    def get_price(self, symbol: str) -> float:
        """Return latest price for symbol."""

    @abstractmethod
    def get_historical_prices(self, symbol: str, window: int) -> List[float]:
        """Return recent price history (most recent last)."""

    @abstractmethod
    def place_order(self, symbol: str, side: str, amount: float) -> Dict[str, Any]:
        """Place an order. side in {'buy','sell'}."""

    @abstractmethod
    def close(self) -> None:
        """Cleanup connections."""
