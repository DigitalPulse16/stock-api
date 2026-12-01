"""
Combines technical signals into a bias, confidence score, risk level,
scenarios, and human-readable reasons.
"""
from typing import Dict, Any, List, Tuple
from app.schemas.analysis import Bias, RiskLevel


def score_analysis(
    technical: Dict[str, Any],
    current_price: float,
    analysis_type: str,
) -> Dict[str, Any]:
    """
    Produce bias, confidence score (0–100), risk level, reasons, and scenarios.
    """
    ind = technical["indicators"]
    trend = technical["trend"]
    sr = technical["support_resistance"]

    bull_points = 0
    bear_points = 0
    reasons: List[str] = []
    warnings: List[str] = []

    # ── RSI ──
    rsi = ind.get("rsi")
    if rsi is not None:
        if rsi < 30:
            bull_points += 2
            reasons.append(f"RSI is oversold ({rsi:.1f}), suggesting potential reversal upward.")
        elif rsi > 70:
            bear_points += 2
            reasons.append(f"RSI is overbought ({rsi:.1f}), signaling potential pullback.")
        elif 40 < rsi < 60:
            reasons.append(f"RSI is neutral ({rsi:.1f}), no strong momentum signal.")
        elif rsi >= 60:
            bull_points += 1
            reasons.append(f"RSI ({rsi:.1f}) shows bullish momentum.")
        else:
            bear_points += 1
            reasons.append(f"RSI ({rsi:.1f}) shows bearish momentum.")

    # ── MACD ──
    macd_hist = ind.get("macd_histogram")
    macd_val = ind.get("macd")
    macd_sig = ind.get("macd_signal")
    if macd_hist is not None:
        if macd_hist > 0 and macd_val and macd_val > 0:
            bull_points += 2
            reasons.append("MACD is above signal line and in positive territory (bullish momentum).")
        elif macd_hist < 0 and macd_val and macd_val < 0:
            bear_points += 2
            reasons.append("MACD is below signal line and in negative territory (bearish momentum).")
        elif macd_hist > 0:
            bull_points += 1
            reasons.append("MACD histogram is positive (short-term bullish momentum building).")
        else:
            bear_points += 1
            reasons.append("MACD histogram is negative (short-term bearish pressure).")

    # ── Trend via SMAs ──
    if trend.get("primary_trend") == "uptrend":
        bull_points += 3
        reasons.append("Price is in a primary uptrend (above key moving averages).")
    elif trend.get("primary_trend") == "downtrend":
        bear_points += 3
        reasons.append("Price is in a primary downtrend (below key moving averages).")
    else:
        reasons.append("Price is moving sideways with no clear directional trend.")

    if trend.get("short_term_trend") == "uptrend":
        bull_points += 1
        reasons.append("Short-term trend is bullish (EMA9 > EMA21).")
    elif trend.get("short_term_trend") == "downtrend":
        bear_points += 1
        reasons.append("Short-term trend is bearish (EMA9 < EMA21).")

    # ── Golden/Death Cross ──
    if trend.get("golden_cross"):
        bull_points += 3
        reasons.append("Golden Cross detected (SMA50 crossed above SMA200) — strong long-term bullish signal.")
        warnings.append("Golden Crosses can produce false signals in choppy markets.")
    if trend.get("death_cross"):
        bear_points += 3
        reasons.append("Death Cross detected (SMA50 crossed below SMA200) — strong long-term bearish signal.")

    # ── Bollinger Bands ──
    bb_upper = ind.get("bb_upper")
    bb_lower = ind.get("bb_lower")
    bb_width = ind.get("bb_width")
    if bb_upper and bb_lower:
        if current_price >= bb_upper:
            bear_points += 1
            warnings.append("Price is at/above upper Bollinger Band — potential overextension.")
        elif current_price <= bb_lower:
            bull_points += 1
            reasons.append("Price is at/below lower Bollinger Band — potential mean reversion setup.")
    if bb_width and bb_width < 3:
        warnings.append("Bollinger Bands are very tight (low volatility squeeze) — expect a breakout soon.")

    # ── Volume ──
    vol_ratio = ind.get("volume_ratio")
    if vol_ratio is not None:
        if vol_ratio > 2.0:
            reasons.append(f"Volume is {vol_ratio:.1f}x above average — strong conviction in current move.")
            if trend.get("primary_trend") == "uptrend":
                bull_points += 1
            else:
                bear_points += 1
        elif vol_ratio < 0.5:
            warnings.append("Volume is significantly below average — low conviction move, treat with caution.")

    # ── VWAP ──
    vwap = ind.get("vwap")
    if vwap:
        if current_price > vwap:
            bull_points += 1
            reasons.append("Price is above VWAP — buyers are in control intraday.")
        else:
            bear_points += 1
            reasons.append("Price is below VWAP — sellers have intraday control.")

    # ── Breakout ──
    if trend.get("breakout_detected"):
        direction = trend.get("breakout_direction")
        if direction == "bullish":
            bull_points += 3
            reasons.append("Bullish breakout detected above resistance with above-average volume.")
        elif direction == "bearish":
            bear_points += 3
            reasons.append("Bearish breakdown detected below support with above-average volume.")

    # ── Candlestick patterns ──
    patterns = trend.get("detected_patterns", [])
    bullish_candles = ["Hammer", "Bullish Engulfing", "Morning Star", "Bullish Marubozu"]
    bearish_candles = ["Shooting Star", "Bearish Engulfing", "Evening Star", "Bearish Marubozu"]

    for p in patterns:
        if any(bc in p for bc in bullish_candles):
            bull_points += 1
            reasons.append(f"Bullish candlestick pattern detected: {p}.")
        elif any(bc in p for bc in bearish_candles):
            bear_points += 1
            reasons.append(f"Bearish candlestick pattern detected: {p}.")
        elif "bullish" in p.lower():
            bull_points += 1
            reasons.append(f"Bullish chart pattern: {p}.")
        elif "bearish" in p.lower():
            bear_points += 1
            reasons.append(f"Bearish chart pattern: {p}.")
        else:
            reasons.append(f"Neutral pattern observed: {p}.")

    # ── Compute bias and confidence ──
    total = bull_points + bear_points
    if total == 0:
        bias = Bias.neutral
        confidence = 50.0
    else:
        bull_pct = bull_points / total
        if bull_pct >= 0.65:
            bias = Bias.bullish
        elif bull_pct <= 0.35:
            bias = Bias.bearish
        else:
            bias = Bias.neutral

        # Confidence = how dominant one side is, scaled to 50–95
        dominance = abs(bull_points - bear_points) / total
        confidence = round(50 + dominance * 45, 1)
        confidence = min(confidence, 95.0)  # never 100 — never certain

    # ── Risk level via ATR ──
    atr = ind.get("atr")
    risk_level = RiskLevel.medium
    if atr and current_price:
        atr_pct = (atr / current_price) * 100
        if atr_pct < 1.5:
            risk_level = RiskLevel.low
        elif atr_pct > 3.5:
            risk_level = RiskLevel.high

    # ── Scenarios ──
    key_support = sr.get("key_support")
    key_resistance = sr.get("key_resistance")
    scenarios = _build_scenarios(bias, current_price, key_support, key_resistance, atr)

    return {
        "bias": bias,
        "confidence_score": confidence,
        "risk_level": risk_level,
        "reasons": reasons,
        "warnings": warnings,
        "scenarios": scenarios,
    }


def _build_scenarios(
    bias: Bias,
    price: float,
    support: float | None,
    resistance: float | None,
    atr: float | None,
) -> List[Dict]:
    scenarios = []
    atr_val = atr or price * 0.02  # fallback to 2% if ATR unavailable

    if bias == Bias.bullish:
        scenarios.append({
            "label": "Bullish Case",
            "description": "Momentum continues upward. Price could test resistance or make new highs.",
            "target_price": round(resistance or price * 1.05, 2),
            "stop_loss": round(support or price - 2 * atr_val, 2),
        })
        scenarios.append({
            "label": "Bearish Case",
            "description": "Bullish setup fails. Pullback toward support or a deeper retracement.",
            "target_price": round(support or price * 0.95, 2),
            "stop_loss": None,
        })
    elif bias == Bias.bearish:
        scenarios.append({
            "label": "Bearish Case",
            "description": "Selling pressure continues. Price could test support or break lower.",
            "target_price": round(support or price * 0.95, 2),
            "stop_loss": round(resistance or price + 2 * atr_val, 2),
        })
        scenarios.append({
            "label": "Bullish Reversal Case",
            "description": "Oversold conditions or support holds. Potential bounce toward resistance.",
            "target_price": round(resistance or price * 1.05, 2),
            "stop_loss": None,
        })
    else:
        scenarios.append({
            "label": "Base Case (Neutral)",
            "description": "Price consolidates between support and resistance. Watch for a directional breakout.",
            "target_price": round(resistance or price * 1.04, 2),
            "stop_loss": round(support or price * 0.96, 2),
        })

    return scenarios
