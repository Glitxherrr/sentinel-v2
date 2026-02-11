import numpy as np

def ema(prices, length):
    prices = np.array(prices, dtype=float)
    if len(prices) < length:
        return None

    alpha = 2 / (length + 1)
    ema_val = prices[0]

    for price in prices[1:]:
        ema_val = alpha * price + (1 - alpha) * ema_val

    return float(ema_val)


def rsi(prices, length=14):
    prices = np.array(prices, dtype=float)

    if len(prices) < length + 1:
        return None

    deltas = np.diff(prices)
    gains = np.where(deltas > 0, deltas, 0.0)
    losses = np.where(deltas < 0, -deltas, 0.0)

    avg_gain = np.mean(gains[-length:])
    avg_loss = np.mean(losses[-length:])

    if avg_loss == 0:
        return 100.0

    rs = avg_gain / avg_loss
    return float(100 - (100 / (1 + rs)))


def atr(klines, length=14):
    if len(klines) < length + 1:
        return None

    trs = []
    for i in range(1, len(klines)):
        high = klines[i]["high"]
        low = klines[i]["low"]
        prev_close = klines[i - 1]["close"]

        tr = max(
            high - low,
            abs(high - prev_close),
            abs(low - prev_close)
        )
        trs.append(tr)

    return sum(trs[-length:]) / length
