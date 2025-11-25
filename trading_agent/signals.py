from typing import List, Dict
import numpy as np


def moving_average(prices: List[float], window: int) -> List[float]:
    if len(prices) < window:
        return []
    arr = np.array(prices, dtype=float)
    return list(np.convolve(arr, np.ones(window) / window, mode="valid"))


def generate_signal(prices: List[float], short: int = 5, long: int = 20) -> Dict[str, str]:
    """Return a signal dict for the latest price series.

    - 'buy' when short MA crosses above long MA
    - 'sell' when short MA crosses below long MA
    - 'hold' otherwise
    """
    if len(prices) < long + 1:
        return {"signal": "hold", "reason": "insufficient data"}

    short_ma = moving_average(prices, short)
    long_ma = moving_average(prices, long)

    # Align ends: take last two points where both exist
    if len(short_ma) < 2 or len(long_ma) < 2:
        return {"signal": "hold", "reason": "ma length"}

    # Because moving_average with 'valid' short_ma is shorter than original, align by end
    s_prev, s_curr = short_ma[-2], short_ma[-1]
    l_prev, l_curr = long_ma[-2], long_ma[-1]

    if s_prev <= l_prev and s_curr > l_curr:
        return {"signal": "buy", "reason": "ma_cross_up"}
    if s_prev >= l_prev and s_curr < l_curr:
        return {"signal": "sell", "reason": "ma_cross_down"}
    return {"signal": "hold", "reason": "no_cross"}
