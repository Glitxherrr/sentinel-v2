from skills.sentinel_market_data.logic import get_market_intelligence


def classify_context(packet):
    s = packet["sensor_readings"]
    score = 0

    if s["htf_trend_bias"] in ("BULLISH", "BEARISH"):
        score += 3

    if s["zigzag_valid"]:
        score += 3

    if s["local_ema_stack"] == s["zigzag_direction"]:
        score += 2
    elif s["local_ema_stack"] == "UNSTACKED":
        score -= 1

    if s["rsi"] is not None:
        if 30 < s["rsi"] < 70:
            score += 2
        else:
            score -= 1

    if score <= 2:
        tier = "HOSTILE"
        risk_mode = "Capital protection. Expect chop and fake moves."
    elif score <= 5:
        tier = "NEUTRAL"
        risk_mode = "Reduce size. Be selective."
    elif score <= 8:
        tier = "FAVORABLE"
        risk_mode = "Normal trading conditions."
    else:
        tier = "HIGH_CONVICTION"
        risk_mode = "Best conditions. Be patient."

    return tier, score, risk_mode


def main():
    packet = get_market_intelligence("BTCUSDT", "1h")

    # =========================
    # RAW SENSOR STATE
    # =========================
    print("\n=== RAW SENSOR STATE ===")
    print({
        "sensor_readings": packet["sensor_readings"],
        "constraints": packet["constraints"]
    })

    # =========================
    # MARKET CONTEXT
    # =========================
    tier, score, risk_mode = classify_context(packet)

    print("\n=== MARKET GUIDANCE ===")
    print(f"context_tier={tier}")
    print(f"context_score={score}/10")
    print(f"risk_mode={risk_mode}")
    print(f"fakeout_risk={packet['fakeout_risk']}")

    # =========================
    # TRADING GUIDANCE
    # =========================
    s = packet["sensor_readings"]

    print("\n=== TRADING GUIDANCE (NON-EXECUTABLE) ===")
    print(f"- Market phase: {s['market_phase']}")
    print(f"- Higher-timeframe bias: {s['htf_trend_bias']}")
    print(f"- Current structure: {s['structure_state']}")
    print(f"- Local momentum: {s['local_ema_stack']}")

    if s["market_phase"] == "TREND_CONTINUATION":
        print("- Trend is intact")
        print("- Favor continuation trades")
        print("- Pullbacks preferred")

    elif s["market_phase"] == "TREND_PULLBACK":
        print("- Market is correcting against HTF trend")
        print("- Expect overlap and choppy reactions")
        print("- Best trades are reactions")

    elif s["market_phase"] == "RANGE / TRANSITION":
        print("- No directional control")
        print("- Expect fakeouts and whipsaws")
        print("- Reduce activity")

    elif s["market_phase"] == "TREND_REVERSAL":
        print("- Possible regime change")
        print("- Confirmation required")
        print("- Avoid early positioning")

    # =========================
    # FAKEOUT GUIDANCE
    # =========================
    if packet["fakeout_risk"] == "HIGH":
        print("- Fakeout risk HIGH: crowded positioning")
        print("- Avoid chasing moves")

    elif packet["fakeout_risk"] == "MEDIUM":
        print("- Fakeout risk MEDIUM: wait for confirmation")

    else:
        print("- Fakeout risk LOW: continuations more trustworthy")

    # =========================
    # INVALIDATION CONTEXT
    # =========================
    c = packet["constraints"]
    print("\n=== INVALIDATION CONTEXT ===")
    print(f"- Current price: {c['current_price']}")
    print(f"- Structural invalidation: {c['invalidation_point']}")
    print(f"- ATR (volatility): {c['atr']}")

    print("\nexecution=HUMAN_ONLY")
    print("automation=DISABLED")


if __name__ == "__main__":
    main()
