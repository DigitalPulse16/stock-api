"""
Intraday morning-opening screener for the Indian (NSE) market.

Scans a liquid universe of stocks, computes intraday technicals (gap, opening
range, VWAP, RSI, MACD, volume, support/resistance, breakout) and ranks the
best candidates for the day with an actionable buy/sell plan (entry, target,
stoploss, risk:reward).
"""
import logging
import time as _time
from datetime import datetime, time, timedelta, timezone
from typing import List, Dict, Any, Optional, Tuple

import numpy as np
import pandas as pd
import yfinance as yf

from app.services.universe import INTRADAY_UNIVERSE, nse_tickers
from app.services.technical_analysis import (
    calc_rsi, calc_macd, calc_atr, calc_bollinger_bands,
    find_support_resistance, detect_breakout, detect_candlestick_patterns,
)

logger = logging.getLogger(__name__)
# Quiet noisy yfinance download errors (we handle failures ourselves)
logging.getLogger("yfinance").setLevel(logging.CRITICAL)

IST = timezone(timedelta(hours=5, minutes=30))

# Chunk size for yfinance multi-ticker downloads (avoids oversized requests)
CHUNK_SIZE = 15


def _download_chunk(chunk: List[str], period: str, interval: str) -> Dict[str, pd.DataFrame]:
    """Download one chunk with retries; return {ticker: df}."""
    result: Dict[str, pd.DataFrame] = {}
    for attempt in range(3):
        try:
            df = yf.download(
                tickers=chunk,
                period=period,
                interval=interval,
                auto_adjust=True,
                progress=False,
                group_by="ticker",
                threads=False,
            )
        except Exception as exc:
            logger.warning("chunk download attempt %d failed: %s", attempt + 1, exc)
            _time.sleep(2 ** attempt)
            continue
        if df is None or df.empty:
            _time.sleep(2 ** attempt)
            continue

        # Determine layout
        if isinstance(df.columns, pd.MultiIndex) and df.columns.nlevels >= 2:
            top = df.columns.get_level_values(0)
            if set(top.unique()) & set(chunk):
                for t in chunk:
                    if t not in df.columns.get_level_values(0):
                        continue
                    sub = _clean_df(df[t].copy())
                    if sub is not None and len(sub) >= 20:
                        result[t] = sub
            else:
                for t in chunk:
                    try:
                        sub = _clean_df(df.xs(t, level=1, axis=1).copy())
                    except Exception:
                        continue
                    if sub is not None and len(sub) >= 20:
                        result[t] = sub
        else:
            # single ticker in chunk
            sub = _clean_df(df)
            if sub is not None and len(sub) >= 20 and len(chunk) == 1:
                result[chunk[0]] = sub

        # If we got at least some, accept; otherwise retry
        if result:
            return result
        _time.sleep(2 ** attempt)

    # Fallback: per-ticker downloads
    for t in chunk:
        if t in result:
            continue
        try:
            sdf = yf.download(t, period=period, interval=interval, auto_adjust=True, progress=False)
            sub = _clean_df(sdf)
            if sub is not None and len(sub) >= 20:
                result[t] = sub
        except Exception:
            continue
        _time.sleep(0.3)
    return result


def _download_universe(symbols: List[str], period: str = "2d", interval: str = "5m") -> Dict[str, pd.DataFrame]:
    """Download OHLCV for many tickers; return {ticker: df}."""
    tickers = nse_tickers(symbols)
    result: Dict[str, pd.DataFrame] = {}
    for i in range(0, len(tickers), CHUNK_SIZE):
        chunk = tickers[i:i + CHUNK_SIZE]
        got = _download_chunk(chunk, period, interval)
        result.update(got)
        _time.sleep(0.5)
    return result


def _clean_df(df: pd.DataFrame) -> Optional[pd.DataFrame]:
    try:
        df = df.copy()
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [c[0] for c in df.columns]
        df.columns = [str(c).lower().strip() for c in df.columns]
        needed = ["open", "high", "low", "close", "volume"]
        if not all(c in df.columns for c in needed):
            return None
        df = df[needed].copy()
        df.dropna(inplace=True)
        if df.empty:
            return None
        # ensure datetime index
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)
        return df
    except Exception as exc:
        logger.debug("clean_df failed: %s", exc)
        return None


def _split_sessions(df: pd.DataFrame) -> Tuple[pd.DataFrame, Optional[pd.DataFrame]]:
    """Split into today's session and previous session (by date)."""
    if df.empty:
        return df, None
    idx = df.index
    # normalize to date
    dates = sorted(set(d.date() for d in idx))
    if len(dates) < 2:
        return df, None
    today_date = dates[-1]
    prev_date = dates[-2]
    today_df = df[df.index.map(lambda x: x.date()) == today_date]
    prev_df = df[df.index.map(lambda x: x.date()) == prev_date]
    return today_df, (prev_df if not prev_df.empty else None)


def _opening_range(today_df: pd.DataFrame, minutes: int = 15) -> Tuple[Optional[float], Optional[float]]:
    """High/low of first `minutes` of session (3 bars of 5m)."""
    if today_df.empty:
        return None, None
    bars = max(1, minutes // 5)
    first = today_df.head(bars)
    if first.empty:
        return None, None
    return float(first["high"].max()), float(first["low"].min())


def _compute_one(ticker: str, df: pd.DataFrame) -> Optional[Dict[str, Any]]:
    try:
        today_df, prev_df = _split_sessions(df)
        if today_df is None or today_df.empty or len(today_df) < 3:
            return None

        close = today_df["close"]
        high = today_df["high"]
        low = today_df["low"]
        volume = today_df["volume"]
        open_price = float(today_df["open"].iloc[0])
        current_price = float(close.iloc[-1])

        # previous close
        prev_close = None
        if prev_df is not None and not prev_df.empty:
            prev_close = float(prev_df["close"].iloc[-1])

        gap_pct = None
        if prev_close:
            gap_pct = round((open_price - prev_close) / prev_close * 100, 2)

        change_pct = None
        if prev_close:
            change_pct = round((current_price - prev_close) / prev_close * 100, 2)

        # indicators on today's session (need enough bars; fallback to full df if too few)
        ind_df = today_df if len(today_df) >= 14 else df
        rsi_s = calc_rsi(ind_df["close"])
        rsi = _last(rsi_s)
        macd_line, signal_line, hist = calc_macd(ind_df["close"])
        macd = _last(macd_line)
        macd_sig = _last(signal_line)
        macd_hist = _last(hist)
        atr_s = calc_atr(ind_df["high"], ind_df["low"], ind_df["close"])
        atr = _last(atr_s)
        bb_u, bb_m, bb_l = calc_bollinger_bands(ind_df["close"])
        bb_upper = _last(bb_u)
        bb_lower = _last(bb_l)
        bb_middle = _last(bb_m)

        # VWAP (session)
        tp = (today_df["high"] + today_df["low"] + today_df["close"]) / 3
        cum_vol = today_df["volume"].cumsum()
        cum_pv = (tp * today_df["volume"]).cumsum()
        vwap = float((cum_pv / cum_vol.replace(0, np.nan)).dropna().iloc[-1]) if not cum_pv.dropna().empty else None

        # volume ratio vs session average of last 5 days? use today's avg vs recent
        vol_avg_today = float(today_df["volume"].rolling(5).mean().dropna().iloc[-1]) if len(today_df) >= 5 else float(today_df["volume"].mean())
        last_vol = float(today_df["volume"].iloc[-1])
        volume_ratio = round(last_vol / vol_avg_today, 2) if vol_avg_today else None
        # also overall volume surge vs previous session average bar volume
        if prev_df is not None and not prev_df.empty:
            prev_bar_vol = float(prev_df["volume"].mean())
            if prev_bar_vol:
                volume_ratio = round(last_vol / prev_bar_vol, 2)

        # EMA short-term
        ema9 = _last(ind_df["close"].ewm(span=9, adjust=False).mean())
        ema21 = _last(ind_df["close"].ewm(span=21, adjust=False).mean())

        # support/resistance from recent bars (today + last part of prev)
        sr_df = df.tail(60) if len(df) >= 60 else df
        support_levels, resistance_levels = find_support_resistance(sr_df, lookback=12, n_levels=3)
        key_support = support_levels[-1] if support_levels else None
        key_resistance = resistance_levels[0] if resistance_levels else None

        # fallback S/R from ATR if missing
        if key_support is None and atr:
            key_support = round(current_price - 2 * atr, 2)
        if key_resistance is None and atr:
            key_resistance = round(current_price + 2 * atr, 2)

        # breakout
        breakout, breakout_dir = detect_breakout(today_df if len(today_df) >= 5 else df, resistance_levels, support_levels)

        # opening range
        or_high, or_low = _opening_range(today_df, 15)

        # ORB breakout
        orb_bullish = (or_high is not None and current_price > or_high)
        orb_bearish = (or_low is not None and current_price < or_low)

        # trend
        above_vwap = (current_price > vwap) if vwap else None
        ema_bull = (ema9 is not None and ema21 is not None and ema9 > ema21)

        # candle patterns
        cands = detect_candlestick_patterns(today_df if len(today_df) >= 3 else df)

        # ---- scoring for intraday ----
        bull = 0
        bear = 0
        reasons: List[str] = []
        warnings: List[str] = []

        # gap
        if gap_pct is not None:
            if gap_pct >= 1.0:
                bull += 2
                reasons.append(f"Gap up {gap_pct:+.2f}% from previous close.")
            elif gap_pct <= -1.0:
                bear += 2
                reasons.append(f"Gap down {gap_pct:+.2f}% from previous close.")
            else:
                reasons.append(f"Flat open ({gap_pct:+.2f}% gap).")

        # RSI
        if rsi is not None:
            if rsi < 35:
                bull += 2; reasons.append(f"RSI oversold ({rsi:.1f}) - bounce likely.")
            elif rsi > 65:
                bear += 2; reasons.append(f"RSI overbought ({rsi:.1f}) - pullback likely.")
            elif rsi >= 55:
                bull += 1; reasons.append(f"RSI bullish momentum ({rsi:.1f}).")
            elif rsi <= 45:
                bear += 1; reasons.append(f"RSI bearish momentum ({rsi:.1f}).")
            else:
                reasons.append(f"RSI neutral ({rsi:.1f}).")

        # MACD
        if macd_hist is not None:
            if macd_hist > 0:
                bull += 1; reasons.append("MACD histogram positive.")
            else:
                bear += 1; reasons.append("MACD histogram negative.")

        # VWAP
        if above_vwap is True:
            bull += 2; reasons.append("Price above VWAP - buyers in control.")
        elif above_vwap is False:
            bear += 2; reasons.append("Price below VWAP - sellers in control.")

        # EMA
        if ema_bull:
            bull += 1; reasons.append("EMA9 > EMA21 (short-term uptrend).")
        else:
            bear += 1; reasons.append("EMA9 < EMA21 (short-term downtrend).")

        # volume
        if volume_ratio is not None:
            if volume_ratio >= 1.5:
                reasons.append(f"Volume {volume_ratio:.1f}x above average - strong conviction.")
                if above_vwap:
                    bull += 1
                else:
                    bear += 1
            elif volume_ratio < 0.6:
                warnings.append("Low volume - weak conviction, be cautious.")

        # breakout / ORB
        if breakout:
            if breakout_dir == "bullish":
                bull += 3; reasons.append("Bullish breakout above resistance with volume.")
            elif breakout_dir == "bearish":
                bear += 3; reasons.append("Bearish breakdown below support with volume.")
        if orb_bullish:
            bull += 2; reasons.append("Opening range breakout to the upside.")
        if orb_bearish:
            bear += 2; reasons.append("Opening range breakdown to the downside.")

        # candle patterns
        bullish_candles = ["hammer", "bullish engulfing", "morning star", "bullish marubozu"]
        bearish_candles = ["shooting star", "bearish engulfing", "evening star", "bearish marubozu"]
        for p in cands:
            pl = p.lower()
            if any(bc in pl for bc in bullish_candles):
                bull += 1; reasons.append(f"Bullish candle: {p}.")
            elif any(bc in pl for bc in bearish_candles):
                bear += 1; reasons.append(f"Bearish candle: {p}.")
            elif "bullish" in pl:
                bull += 1; reasons.append(f"Bullish pattern: {p}.")
            elif "bearish" in pl:
                bear += 1; reasons.append(f"Bearish pattern: {p}.")

        # Bollinger squeeze warning
        bb_width = None
        if bb_upper and bb_lower and bb_middle:
            bb_width = (bb_upper - bb_lower) / bb_middle * 100
            if bb_width < 2:
                warnings.append("Bollinger squeeze - breakout likely.")

        total = bull + bear
        if total == 0:
            bias = "neutral"
            confidence = 50.0
        else:
            bpct = bull / total
            if bpct >= 0.62:
                bias = "bullish"
            elif bpct <= 0.38:
                bias = "bearish"
            else:
                bias = "neutral"
            dominance = abs(bull - bear) / total
            confidence = round(50 + dominance * 45, 1)
            confidence = min(confidence, 95.0)

        # risk level via ATR %
        risk_level = "medium"
        if atr and current_price:
            atr_pct = atr / current_price * 100
            if atr_pct < 0.8:
                risk_level = "low"
            elif atr_pct > 1.8:
                risk_level = "high"

        # composite intraday score (for ranking)
        score = (bull - bear) * 5 + confidence * 0.3
        if volume_ratio and volume_ratio >= 1.5:
            score += 5
        if breakout:
            score += 8

        # ---- actionable plan ----
        atr_val = atr or current_price * 0.01
        action = "WATCH"
        entry = current_price
        target = None
        stoploss = None

        if bias == "bullish":
            action = "BUY"
            # entry: prefer pullback to vwap/support but use current for simplicity
            entry = round(current_price, 2)
            # target: nearest resistance or +2 ATR
            if key_resistance and key_resistance > current_price:
                target = round(key_resistance, 2)
            else:
                target = round(current_price + 2 * atr_val, 2)
            # stoploss: key support or -1.5 ATR
            if key_support and key_support < current_price:
                stoploss = round(key_support, 2)
            else:
                stoploss = round(current_price - 1.5 * atr_val, 2)
        elif bias == "bearish":
            action = "SELL"
            entry = round(current_price, 2)
            if key_support and key_support < current_price:
                target = round(key_support, 2)
            else:
                target = round(current_price - 2 * atr_val, 2)
            if key_resistance and key_resistance > current_price:
                stoploss = round(key_resistance, 2)
            else:
                stoploss = round(current_price + 1.5 * atr_val, 2)

        # risk:reward
        risk_reward = None
        if target is not None and stoploss is not None and entry:
            risk = abs(entry - stoploss)
            reward = abs(target - entry)
            if risk > 0:
                risk_reward = round(reward / risk, 2)

        # filter: require R:R >= 1.2 for actionable
        if action in ("BUY", "SELL") and (risk_reward is None or risk_reward < 1.2):
            action = "WATCH"
            warnings.append("Risk:reward below 1.2 - downgraded to WATCH.")

        sym_display = ticker.replace(".NS", "").replace(".BO", "")
        return {
            "symbol": ticker,
            "display_symbol": sym_display,
            "exchange": "NSE" if ticker.endswith(".NS") else "BSE",
            "action": action,
            "current_price": round(current_price, 2),
            "open_price": round(open_price, 2),
            "prev_close": round(prev_close, 2) if prev_close else None,
            "gap_pct": gap_pct,
            "change_pct": change_pct,
            "bias": bias,
            "confidence_score": confidence,
            "risk_level": risk_level,
            "intraday_score": round(score, 2),
            "rsi": round(rsi, 2) if rsi is not None else None,
            "macd": round(macd, 4) if macd is not None else None,
            "macd_signal": round(macd_sig, 4) if macd_sig is not None else None,
            "macd_histogram": round(macd_hist, 4) if macd_hist is not None else None,
            "ema_9": round(ema9, 2) if ema9 is not None else None,
            "ema_21": round(ema21, 2) if ema21 is not None else None,
            "vwap": round(vwap, 2) if vwap is not None else None,
            "atr": round(atr, 2) if atr is not None else None,
            "volume_ratio": volume_ratio,
            "bb_upper": round(bb_upper, 2) if bb_upper is not None else None,
            "bb_lower": round(bb_lower, 2) if bb_lower is not None else None,
            "bb_width": round(bb_width, 2) if bb_width is not None else None,
            "support_levels": [round(x, 2) for x in support_levels],
            "resistance_levels": [round(x, 2) for x in resistance_levels],
            "key_support": round(key_support, 2) if key_support is not None else None,
            "key_resistance": round(key_resistance, 2) if key_resistance is not None else None,
            "breakout": bool(breakout),
            "breakout_direction": breakout_dir,
            "orb_high": round(or_high, 2) if or_high is not None else None,
            "orb_low": round(or_low, 2) if or_low is not None else None,
            "orb_breakout": "bullish" if orb_bullish else ("bearish" if orb_bearish else None),
            "candle_patterns": cands,
            "entry_price": entry,
            "target_price": target,
            "stop_loss": stoploss,
            "risk_reward": risk_reward,
            "reasons": reasons,
            "warnings": warnings,
            "bars_today": len(today_df),
        }
    except Exception as exc:
        logger.exception("failed analysing %s: %s", ticker, exc)
        return None


def _last(s: pd.Series) -> Optional[float]:
    v = s.dropna()
    return float(v.iloc[-1]) if len(v) else None


def run_morning_scan(symbols: Optional[List[str]] = None, top_n: int = 10) -> Dict[str, Any]:
    """Run the full intraday scan and return ranked picks."""
    if symbols is None:
        symbols = INTRADAY_UNIVERSE

    data = _download_universe(symbols, period="5d", interval="5m")

    results: List[Dict[str, Any]] = []
    for ticker, df in data.items():
        r = _compute_one(ticker, df)
        if r is not None:
            results.append(r)

    # sort by intraday_score desc, then confidence
    results.sort(key=lambda x: (x["intraday_score"], x["confidence_score"]), reverse=True)

    picks = [r for r in results if r["action"] in ("BUY", "SELL")]
    watch = [r for r in results if r["action"] == "WATCH"]

    # top picks
    top_picks = picks[:top_n]
    # if not enough actionable, fill from watch
    if len(top_picks) < top_n:
        top_picks = results[:top_n]

    now = datetime.now(IST)
    market_open = _market_open(now)

    return {
        "generated_at": now.isoformat(),
        "market_open": market_open,
        "universe_size": len(symbols),
        "scanned": len(results),
        "failed": len(symbols) - len(data),
        "top_picks": top_picks,
        "actionable_count": len(picks),
        "watchlist": watch[:15],
        "all_results": results,
    }


def _market_open(now: datetime) -> bool:
    # NSE: 9:15 - 15:30 IST, weekdays
    if now.weekday() >= 5:
        return False
    t = now.timetz() if now.tzinfo else now.time()
    start = time(9, 15, tzinfo=IST)
    end = time(15, 30, tzinfo=IST)
    return start <= now.timetz() <= end if now.tzinfo else (time(9,15) <= now.time() <= time(15,30))