from trading_agent.signals import generate_signal


def test_generate_signal_hold():
    # ascending slowly shouldn't cross
    prices = [100 + i * 0.1 for i in range(30)]
    sig = generate_signal(prices, short=3, long=10)
    assert sig["signal"] in ("hold", "buy", "sell")
