from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class ScanRequest(BaseModel):
    symbols: Optional[List[str]] = Field(None, description="List of NSE tickers or company names. Defaults to curated intraday universe.")
    top_n: int = Field(10, ge=1, le=50, description="Number of top picks to return")


class IntradayPick(BaseModel):
    symbol: str
    display_symbol: str
    exchange: str
    action: str  # BUY / SELL / WATCH
    current_price: float
    open_price: float
    prev_close: Optional[float] = None
    gap_pct: Optional[float] = None
    change_pct: Optional[float] = None
    bias: str
    confidence_score: float
    risk_level: str
    intraday_score: float
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_histogram: Optional[float] = None
    ema_9: Optional[float] = None
    ema_21: Optional[float] = None
    vwap: Optional[float] = None
    atr: Optional[float] = None
    volume_ratio: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_lower: Optional[float] = None
    bb_width: Optional[float] = None
    support_levels: List[float] = []
    resistance_levels: List[float] = []
    key_support: Optional[float] = None
    key_resistance: Optional[float] = None
    breakout: bool = False
    breakout_direction: Optional[str] = None
    orb_high: Optional[float] = None
    orb_low: Optional[float] = None
    orb_breakout: Optional[str] = None
    candle_patterns: List[str] = []
    entry_price: float
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    risk_reward: Optional[float] = None
    reasons: List[str] = []
    warnings: List[str] = []
    bars_today: int = 0


class MorningScanResponse(BaseModel):
    generated_at: str
    market_open: bool
    universe_size: int
    scanned: int
    failed: int
    top_picks: List[IntradayPick]
    actionable_count: int
    watchlist: List[IntradayPick] = []
    disclaimer: str = (
        "Intraday suggestions are for informational purposes only and do not constitute "
        "financial advice. Markets are risky; always do your own research and use proper "
        "risk management."
    )