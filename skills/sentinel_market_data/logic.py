from core.indicators import rsi, ema
from core.structure import detect_structure
from core.utils import fetch_klines
from core.derivatives import fetch_derivatives_snapshot

HTF_INTERVAL = "4h"


def get_market_intelligence(symbol: str, interval: str = "1h"):
    # =========================
    # PRICE DATA
    # =========================
    klines = fetch_klines(symbol, interval, limit=300)
    closes = [k["close"] for k in klines]
    current_price = closes[-1]

    rsi_value = rsi(closes, 14)

    ema_9 = ema(closes, 9)
    ema_14 = ema(closes, 14)
    ema_21 = ema(closes, 21)

    if ema_9 is not None and ema_14 is not None and ema_21 is not None:
        if ema_9 > ema_14 > ema_21:
            local_ema_stack = "BULLISH"
        elif ema_9 < ema_14 < ema_21:
            local_ema_stack = "BEARISH"
        else:
            local_ema_stack = "UNSTACKED"
    else:
        local_ema_stack = "UNKNOWN"

    # =========================
    # STRUCTURE
    # =========================
    structure = detect_structure(klines)
    zigzag_signal = structure["zigzag_signal"]

    if zigzag_signal == "U1_REVERSAL":
        zigzag_direction = "BULLISH"
    elif zigzag_signal == "D1_REVERSAL":
        zigzag_direction = "BEARISH"
    else:
        zigzag_direction = "NONE"

    # =========================
    # HTF BIAS
    # =========================
    htf_klines = fetch_klines(symbol, HTF_INTERVAL, limit=300)
    htf_closes = [k["close"] for k in htf_klines]

    htf_ema_50 = ema(htf_closes, 50)
    htf_ema_200 = ema(htf_closes, 200)

    if htf_ema_50 is not None and htf_ema_200 is not None:
        htf_bias = "BULLISH" if htf_ema_50 > htf_ema_200 else "BEARISH"
    else:
        htf_bias = "UNKNOWN"

    zigzag_valid = zigzag_direction == htf_bias and zigzag_direction != "NONE"

    # =========================
    # MARKET PHASE
    # =========================
    if zigzag_valid:
        market_phase = "TREND_CONTINUATION"

    elif zigzag_direction != "NONE" and zigzag_direction != htf_bias:
        market_phase = "TREND_PULLBACK"

    elif zigzag_direction == "NONE" or local_ema_stack == "UNSTACKED":
        market_phase = "RANGE / TRANSITION"

    else:
        market_phase = "TREND_REVERSAL"

    # =========================
    # DERIVATIVES (CROWD STATE)
    # =========================
    derivatives = fetch_derivatives_snapshot(symbol)

    funding_bps = derivatives.get("funding", {}).get("fundingBps")
    open_interest = derivatives.get("open_interest", {}).get("openInterest")
    long_short_ratio = derivatives.get("long_short_ratio", {}).get("longShortRatio")

    fakeout_score = 0

    if funding_bps is not None:
        if abs(funding_bps) > 8:
            fakeout_score += 2
        elif abs(funding_bps) > 4:
            fakeout_score += 1

    if long_short_ratio is not None:
        if long_short_ratio > 2.0 or long_short_ratio < 0.5:
            fakeout_score += 2
        elif long_short_ratio > 1.5 or long_short_ratio < 0.7:
            fakeout_score += 1

    if fakeout_score >= 4:
        fakeout_risk = "HIGH"
    elif fakeout_score >= 2:
        fakeout_risk = "MEDIUM"
    else:
        fakeout_risk = "LOW"

    # =========================
    # RETURN PACKET
    # =========================
    return {
        "sensor_readings": {
            "htf_trend_bias": htf_bias,
            "local_ema_stack": local_ema_stack,
            "rsi": rsi_value,
            "structure_state": structure["state"],
            "zigzag_signal": zigzag_signal,
            "zigzag_direction": zigzag_direction,
            "zigzag_valid": zigzag_valid,
            "market_phase": market_phase
        },
        "constraints": {
            "current_price": current_price,
            "invalidation_point": structure["invalidation"],
            "atr": structure["atr"],
            "nearest_supply": structure["supply_zone"]
        },
        "crowd_metrics": {
            "funding_bps": funding_bps,
            "open_interest": open_interest,
            "long_short_ratio": long_short_ratio
        },
        "fakeout_risk": fakeout_risk
    }
