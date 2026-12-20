"""Compute close-only signals using strictly earlier channel boundaries."""
import numpy as np
import pandas as pd


def features(tape, entry, exit_, window):
    prior = tape.settle.shift(1)
    true_range = pd.concat(
        [tape.high - tape.low, (tape.high - prior).abs(), (tape.low - prior).abs()],
        axis=1,
    ).max(axis=1)
    result = pd.DataFrame(index=tape.index)
    result["atr"] = true_range.ewm(alpha=1 / window, adjust=False, min_periods=window).mean()
    result["sigma"] = tape.settle.diff().ewm(
        span=window, adjust=False, min_periods=window
    ).std()
    result["upper"] = tape.settle.shift(1).rolling(entry).max()
    result["lower"] = tape.settle.shift(1).rolling(entry).min()
    result["long_exit"] = tape.settle.shift(1).rolling(exit_).min()
    result["short_exit"] = tape.settle.shift(1).rolling(exit_).max()
    result["direction"] = np.select(
        [tape.settle > result.upper, tape.settle < result.lower], [1, -1], default=0
    )
    return result


def bottom_up(factors, horizons=(21, 63, 252), vol_days=40, target=0.1):
    """Continuous weights from excess-return factors, at the close of their date."""
    volatility = factors.ewm(span=vol_days, min_periods=vol_days).std()
    forecast = sum(np.sign(factors.rolling(days).sum()) for days in horizons) / len(horizons)
    raw = forecast.div(volatility.replace(0, np.nan))
    return raw.mul(target / np.sqrt(252) / factors.shape[1])
