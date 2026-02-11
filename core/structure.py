from core.indicators import atr


def detect_structure(
    klines,
    percent_reversal=1.0,
    atr_multiplier=2.0,
    atr_length=14
):
    if not klines:
        return {
            "state": "NEUTRAL",
            "zigzag_signal": None,
            "invalidation": None,
            "atr": None,
            "supply_zone": None
        }

    closes = [k["close"] for k in klines]
    highs = [k["high"] for k in klines]
    lows = [k["low"] for k in klines]

    atr_value = atr(klines, atr_length)

    direction = 0
    last_pivot_price = closes[0]
    zigzag_signal = None
    invalidation = None

    for i in range(1, len(closes)):
        price = closes[i]

        if last_pivot_price == 0:
            percent_move = 0
        else:
            percent_move = abs(price - last_pivot_price) / last_pivot_price * 100
        atr_move = atr_multiplier * atr_value if atr_value else 0

        reversal_hit = (
            percent_move >= percent_reversal
            or abs(price - last_pivot_price) >= atr_move
        )

        if direction >= 0:
            if price < last_pivot_price and reversal_hit:
                direction = -1
                zigzag_signal = "D1_REVERSAL"
                last_pivot_price = price
                invalidation = highs[i]

        else:
            if price > last_pivot_price and reversal_hit:
                direction = 1
                zigzag_signal = "U1_REVERSAL"
                last_pivot_price = price
                invalidation = lows[i]

    structure_state = (
        "BULLISH" if direction == 1
        else "BEARISH" if direction == -1
        else "NEUTRAL"
    )

    return {
        "state": structure_state,
        "zigzag_signal": zigzag_signal,
        "invalidation": invalidation,
        "atr": atr_value,
        "supply_zone": None
    }
