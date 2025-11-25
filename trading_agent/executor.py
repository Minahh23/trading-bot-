import yaml
import time
from typing import Dict, Any
from .adapters.deriv_adapter import DerivAdapter
from .adapters.exness_adapter import ExnessAdapter
from .adapters.binance_adapter import BinanceAdapter
from .adapters.oanda_adapter import OandaAdapter
from .signals import generate_signal


ADAPTERS = {
    "deriv": DerivAdapter,
    "exness": ExnessAdapter,
    "binance": BinanceAdapter,
    "oanda": OandaAdapter,
}


class ExecutionEngine:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.mode = config.get("mode", "dryrun")
        adapter_name = config.get("adapter", "deriv")
        adapter_cfg = config.get(adapter_name, {})
        AdapterCls = ADAPTERS.get(adapter_name)
        if AdapterCls is None:
            raise ValueError(f"Unknown adapter: {adapter_name}")
        self.adapter = AdapterCls(adapter_cfg)

    def start(self):
        print("ExecutionEngine: connecting adapter")
        self.adapter.connect()

    def stop(self):
        print("ExecutionEngine: closing adapter")
        self.adapter.close()

    def run_once(self):
        symbols = self.config.get("symbols") or self.adapter.get_markets()
        short = self.config.get("signal", {}).get("short_window", 5)
        long = self.config.get("signal", {}).get("long_window", 20)

        for s in symbols:
            hist = self.adapter.get_historical_prices(s, window=long + 5)
            sig = generate_signal(hist, short=short, long=long)
            print(f"{s}: signal={sig['signal']} ({sig['reason']})")
            if self.mode == "live" and sig["signal"] in ("buy", "sell"):
                # amount placeholder
                amount = 1.0
                resp = self.adapter.place_order(s, sig["signal"], amount)
                print("Order response:", resp)

    def run_loop(self, interval: float = 5.0):
        try:
            self.start()
            while True:
                self.run_once()
                time.sleep(interval)
        except KeyboardInterrupt:
            print("Interrupted by user")
        finally:
            self.stop()


def load_config(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
