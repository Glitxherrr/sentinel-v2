def verify_claim(claim: str, market_packet: dict) -> bool:
    claim = claim.lower()
    sensor_readings = market_packet.get("sensor_readings", {})
    htf_bias = sensor_readings.get("htf_trend_bias")
    ema_stack = sensor_readings.get("local_ema_stack")

    if "bullish" in claim:
        return htf_bias == "BULLISH"

    if "bearish" in claim:
        return htf_bias == "BEARISH"

    if "oversold" in claim:
        rsi_value = sensor_readings.get("rsi")
        return rsi_value is not None and rsi_value < 30

    if "overbought" in claim:
        rsi_value = sensor_readings.get("rsi")
        return rsi_value is not None and rsi_value > 70

    if "ema aligned" in claim:
        if "bullish" in claim:
            return ema_stack == "BULLISH"

        if "bearish" in claim:
            return ema_stack == "BEARISH"

        return ema_stack in {"BULLISH", "BEARISH"}

    return False
