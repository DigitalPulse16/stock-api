from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


class AnalysisType(str, Enum):
    intraday = "intraday"
    swing = "swing"
    longterm = "longterm"


class Bias(str, Enum):
    bullish = "bullish"
    bearish = "bearish"
    neutral = "neutral"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class AnalysisRequest(BaseModel):
    symbol: str = Field(..., description="Stock ticker symbol e.g. AAPL, MSFT")
    analysis_type: AnalysisType = Field(AnalysisType.swing, description="Analysis timeframe")
    interval: Optional[str] = Field(None, description="Intraday interval: 1min, 5min, 15min, 30min, 60min")

    class Config:
        json_schema_extra = {
            "example": {"symbol": "AAPL", "analysis_type": "swing"}
        }


class TechnicalIndicators(BaseModel):
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_histogram: Optional[float] = None
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None
    ema_9: Optional[float] = None
    ema_21: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_middle: Optional[float] = None
    bb_lower: Optional[float] = None
    bb_width: Optional[float] = None
    vwap: Optional[float] = None
    atr: Optional[float] = None
    volume_avg: Optional[float] = None
    volume_ratio: Optional[float] = None  # current vs avg


class SupportResistance(BaseModel):
    support_levels: List[float] = []
    resistance_levels: List[float] = []
    key_support: Optional[float] = None
    key_resistance: Optional[float] = None


class TrendAnalysis(BaseModel):
    primary_trend: str  # uptrend, downtrend, sideways
    short_term_trend: str
    trend_strength: str  # weak, moderate, strong
    above_sma_20: Optional[bool] = None
    above_sma_50: Optional[bool] = None
    above_sma_200: Optional[bool] = None
    golden_cross: bool = False
    death_cross: bool = False
    detected_patterns: List[str] = []
    breakout_detected: bool = False
    breakout_direction: Optional[str] = None


class Scenario(BaseModel):
    label: str  # bullish case, bearish case, base case
    description: str
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None


class MarketDataSummary(BaseModel):
    symbol: str
    current_price: float
    open: float
    high: float
    low: float
    close: float
    volume: float
    change_pct: float
    data_points: int
    period: str


class AnalysisResponse(BaseModel):
    symbol: str
    analysis_type: AnalysisType
    bias: Bias
    confidence_score: float = Field(..., ge=0, le=100, description="0-100 confidence")
    risk_level: RiskLevel
    market_data: MarketDataSummary
    indicators: TechnicalIndicators
    trend: TrendAnalysis
    support_resistance: SupportResistance
    scenarios: List[Scenario] = []
    reasons: List[str] = []
    warnings: List[str] = []
    disclaimer: str = (
        "This analysis is for informational purposes only and does not constitute "
        "financial advice. Past performance does not guarantee future results. "
        "Always do your own research before making investment decisions."
    )

    class Config:
        use_enum_values = True
