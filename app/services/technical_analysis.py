"""
Technical analysis engine.
Calculates RSI, MACD, SMA, EMA, Bollinger Bands, VWAP, ATR, volume analysis.
Detects trends, support/resistance, breakouts, and chart patterns.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


# ── Indicator calculations ───────────────────────────────────────────────────

def calc_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def calc_macd(
    close: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def calc_bollinger_bands(
    close: pd.Series, period: int = 20, std_dev: float = 2.0
) -> Tuple[pd.Series, pd.Series, pd.Series]:
    middle = close.rolling(period).mean()
    std = close.rolling(period).std()
    upper = middle + std_dev * std
    lower = middle - std_dev * std
    return upper, middle, lower


def calc_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    return tr.ewm(com=period - 1, min_periods=period).mean()


def calc_vwap(df: pd.DataFrame) -> pd.Series:
    """VWAP — resets per session (best for intraday; approximated for daily)."""
    typical_price = (df["high"] + df["low"] + df["close"]) / 3
    cum_vol = df["volume"].cumsum()
    cum_pv = (typical_price * df["volume"]).cumsum()
    return cum_pv / cum_vol.replace(0, np.nan)


# ── Support / Resistance ─────────────────────────────────────────────────────

def find_support_resistance(
    df: pd.DataFrame, lookback: int = 20, n_levels: int = 3
) -> Tuple[List[float], List[float]]:
    """
    Identify support/resistance via local minima/maxima over a rolling window.
    """
    highs = df["high"].values
    lows = df["low"].values
    close = df["close"].values

    resistance_pts: List[float] = []
    support_pts: List[float] = []

    for i in range(lookback, len(df) - 1):
        window_h = highs[i - lookback: i + 1]
        window_l = lows[i - lookback: i + 1]
        if highs[i] == window_h.max():
            resistance_pts.append(float(highs[i]))
        if lows[i] == window_l.min():
            support_pts.append(float(lows[i]))

    # Cluster close levels
    def cluster(levels: List[float], tol_pct: float = 0.015) -> List[float]:
        if not levels:
            return []
        levels = sorted(set(levels))
        clusters: List[List[float]] = [[levels[0]]]
        for lvl in levels[1:]:
            if (lvl - clusters[-1][-1]) / clusters[-1][-1] < tol_pct:
                clusters[-1].append(lvl)
            else:
                clusters.append([lvl])
        return [round(np.mean(c), 4) for c in clusters]

    current_price = float(close[-1])
    resistance_levels = [r for r in cluster(resistance_pts) if r > current_price][-n_levels:]
    support_levels = [s for s in cluster(support_pts) if s < current_price][:n_levels]

    return support_levels, resistance_levels


# ── Pattern detection ────────────────────────────────────────────────────────

def detect_candlestick_patterns(df: pd.DataFrame) -> List[str]:
    """Detect common single/multi-bar candlestick patterns on the last 3 bars."""
    patterns: List[str] = []
    if len(df) < 3:
        return patterns

    o, h, l, c = (
        df["open"].values,
        df["high"].values,
        df["low"].values,
        df["close"].values,
    )
    i = -1  # last bar

    body = abs(c[i] - o[i])
    full_range = h[i] - l[i]
    if full_range == 0:
        return patterns

    upper_wick = h[i] - max(o[i], c[i])
    lower_wick = min(o[i], c[i]) - l[i]

    # Doji
    if body / full_range < 0.1:
        patterns.append("Doji")

    # Hammer
    if lower_wick > 2 * body and upper_wick < body and c[i] > o[i]:
        patterns.append("Hammer")

    # Shooting Star
    if upper_wick > 2 * body and lower_wick < body and c[i] < o[i]:
        patterns.append("Shooting Star")

    # Bullish Engulfing
    if (c[-2] < o[-2]) and (c[-1] > o[-1]) and (c[-1] > o[-2]) and (o[-1] < c[-2]):
        patterns.append("Bullish Engulfing")

    # Bearish Engulfing
    if (c[-2] > o[-2]) and (c[-1] < o[-1]) and (c[-1] < o[-2]) and (o[-1] > c[-2]):
        patterns.append("Bearish Engulfing")

    # Morning Star (3 bars)
    if len(df) >= 3:
        if (c[-3] < o[-3]) and (abs(c[-2] - o[-2]) < (h[-2] - l[-2]) * 0.3) and (c[-1] > o[-1]):
            patterns.append("Morning Star")
        if (c[-3] > o[-3]) and (abs(c[-2] - o[-2]) < (h[-2] - l[-2]) * 0.3) and (c[-1] < o[-1]):
            patterns.append("Evening Star")

    # Marubozu (strong momentum candle)
    if body / full_range > 0.9:
        if c[i] > o[i]:
            patterns.append("Bullish Marubozu")
        else:
            patterns.append("Bearish Marubozu")

    return patterns


def detect_chart_patterns(df: pd.DataFrame) -> List[str]:
    """Detect higher-level chart structures on recent data."""
    patterns: List[str] = []
    if len(df) < 30:
        return patterns

    close = df["close"].values
    recent = close[-30:]

    highs_30 = df["high"].values[-30:]
    lows_30 = df["low"].values[-30:]

    # Simple double top/bottom detection
    h1 = highs_30[:15].max()
    h2 = highs_30[15:].max()
    l1 = lows_30[:15].min()
    l2 = lows_30[15:].min()

    if abs(h1 - h2) / h1 < 0.02 and close[-1] < h1 * 0.97:
        patterns.append("Double Top (bearish)")
    if abs(l1 - l2) / l1 < 0.02 and close[-1] > l1 * 1.03:
        patterns.append("Double Bottom (bullish)")

    # Higher highs / higher lows = uptrend structure
    mid = len(recent) // 2
    if recent[:mid].mean() < recent[mid:].mean():
        if lows_30[:mid].min() < lows_30[mid:].min():
            patterns.append("Higher Highs & Higher Lows (uptrend structure)")
    else:
        if highs_30[:mid].max() > highs_30[mid:].max():
            patterns.append("Lower Highs & Lower Lows (downtrend structure)")

    # Consolidation / range
    pct_range = (highs_30.max() - lows_30.min()) / lows_30.min()
    if pct_range < 0.05:
        patterns.append("Tight Consolidation / Range")

    return patterns


def detect_breakout(
    df: pd.DataFrame,
    resistance_levels: List[float],
    support_levels: List[float],
) -> Tuple[bool, Optional[str]]:
    """Detect if price has broken above resistance or below support with volume confirmation."""
    if len(df) < 5 or not resistance_levels and not support_levels:
        return False, None

    current = float(df["close"].iloc[-1])
    avg_vol = float(df["volume"].rolling(20).mean().iloc[-1])
    last_vol = float(df["volume"].iloc[-1])
    volume_confirm = last_vol > avg_vol * 1.5

    if resistance_levels:
        nearest_res = min(resistance_levels, key=lambda x: abs(x - current))
        if current > nearest_res and volume_confirm:
            return True, "bullish"

    if support_levels:
        nearest_sup = max(support_levels, key=lambda x: abs(x - current))
        if current < nearest_sup and volume_confirm:
            return True, "bearish"

    return False, None


# ── Main entry point ─────────────────────────────────────────────────────────

def run_technical_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Run full technical analysis on an OHLCV dataframe.
    Returns a dict with all indicator values, trend analysis, and patterns.
    """
    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"]

    # ── Indicators ──
    rsi = calc_rsi(close)
    macd_line, signal_line, histogram = calc_macd(close)
    bb_upper, bb_middle, bb_lower = calc_bollinger_bands(close)
    atr = calc_atr(high, low, close)
    vwap = calc_vwap(df)

    sma_20 = close.rolling(20).mean()
    sma_50 = close.rolling(50).mean() if len(df) >= 50 else pd.Series([None] * len(df))
    sma_200 = close.rolling(200).mean() if len(df) >= 200 else pd.Series([None] * len(df))
    ema_9 = close.ewm(span=9, adjust=False).mean()
    ema_21 = close.ewm(span=21, adjust=False).mean()

    vol_avg = volume.rolling(20).mean()

    def last(s: pd.Series) -> Optional[float]:
        v = s.dropna()
        return round(float(v.iloc[-1]), 4) if len(v) else None

    current_price = last(close)
    indicators = {
        "rsi": last(rsi),
        "macd": last(macd_line),
        "macd_signal": last(signal_line),
        "macd_histogram": last(histogram),
        "sma_20": last(sma_20),
        "sma_50": last(sma_50),
        "sma_200": last(sma_200),
        "ema_9": last(ema_9),
        "ema_21": last(ema_21),
        "bb_upper": last(bb_upper),
        "bb_middle": last(bb_middle),
        "bb_lower": last(bb_lower),
        "bb_width": round((last(bb_upper) - last(bb_lower)) / last(bb_middle) * 100, 4)
            if last(bb_upper) and last(bb_lower) and last(bb_middle) else None,
        "vwap": last(vwap),
        "atr": last(atr),
        "volume_avg": round(float(vol_avg.dropna().iloc[-1]), 0) if not vol_avg.dropna().empty else None,
        "volume_ratio": round(float(volume.iloc[-1]) / float(vol_avg.dropna().iloc[-1]), 2)
            if not vol_avg.dropna().empty else None,
    }

    # ── Trend determination ──
    above_sma20 = current_price > indicators["sma_20"] if indicators["sma_20"] else None
    above_sma50 = current_price > indicators["sma_50"] if indicators["sma_50"] else None
    above_sma200 = current_price > indicators["sma_200"] if indicators["sma_200"] else None

    # Golden/Death cross (SMA50 vs SMA200)
    golden_cross = death_cross = False
    if indicators["sma_50"] and indicators["sma_200"]:
        prev_sma50 = sma_50.dropna().iloc[-2] if len(sma_50.dropna()) > 1 else None
        prev_sma200 = sma_200.dropna().iloc[-2] if len(sma_200.dropna()) > 1 else None
        if prev_sma50 and prev_sma200:
            if prev_sma50 < prev_sma200 and indicators["sma_50"] > indicators["sma_200"]:
                golden_cross = True
            elif prev_sma50 > prev_sma200 and indicators["sma_50"] < indicators["sma_200"]:
                death_cross = True

    # Primary trend via price vs SMAs
    bullish_signals = sum(filter(None, [above_sma20, above_sma50, above_sma200]))
    bearish_signals = sum(1 for x in [above_sma20, above_sma50, above_sma200] if x is False)

    if bullish_signals >= 2:
        primary_trend = "uptrend"
    elif bearish_signals >= 2:
        primary_trend = "downtrend"
    else:
        primary_trend = "sideways"

    # Short-term trend via EMA9 vs EMA21
    if indicators["ema_9"] and indicators["ema_21"]:
        short_term = "uptrend" if indicators["ema_9"] > indicators["ema_21"] else "downtrend"
    else:
        short_term = primary_trend

    # Trend strength via ADX approximation (slope of SMAs)
    recent_close = close.tail(10)
    slope = (float(recent_close.iloc[-1]) - float(recent_close.iloc[0])) / float(recent_close.iloc[0]) * 100
    if abs(slope) > 5:
        trend_strength = "strong"
    elif abs(slope) > 2:
        trend_strength = "moderate"
    else:
        trend_strength = "weak"

    # ── Patterns ──
    candle_patterns = detect_candlestick_patterns(df)
    chart_patterns = detect_chart_patterns(df)
    all_patterns = candle_patterns + chart_patterns

    # ── Support / Resistance ──
    support_levels, resistance_levels = find_support_resistance(df)
    key_support = support_levels[-1] if support_levels else None
    key_resistance = resistance_levels[0] if resistance_levels else None

    # ── Breakout ──
    breakout, breakout_direction = detect_breakout(df, resistance_levels, support_levels)

    return {
        "indicators": indicators,
        "trend": {
            "primary_trend": primary_trend,
            "short_term_trend": short_term,
            "trend_strength": trend_strength,
            "above_sma_20": above_sma20,
            "above_sma_50": above_sma50,
            "above_sma_200": above_sma200,
            "golden_cross": golden_cross,
            "death_cross": death_cross,
            "detected_patterns": all_patterns,
            "breakout_detected": breakout,
            "breakout_direction": breakout_direction,
        },
        "support_resistance": {
            "support_levels": support_levels,
            "resistance_levels": resistance_levels,
            "key_support": key_support,
            "key_resistance": key_resistance,
        },
    }
