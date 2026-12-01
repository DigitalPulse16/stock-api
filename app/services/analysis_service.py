"""
Orchestrates market data fetch → technical analysis → scoring → response assembly.
"""
from app.schemas.analysis import (
    AnalysisRequest, AnalysisResponse, AnalysisType,
    TechnicalIndicators, TrendAnalysis, SupportResistance,
    MarketDataSummary, Scenario,
)
from app.services.market_data import fetch_ohlcv
from app.services.technical_analysis import run_technical_analysis
from app.services.scoring import score_analysis
import logging

logger = logging.getLogger(__name__)


def run_analysis(request: AnalysisRequest) -> AnalysisResponse:
    symbol = request.symbol.strip()

    # 1. Fetch OHLCV data
    df, info = fetch_ohlcv(symbol, request.analysis_type, request.interval)

    # Use the resolved symbol (e.g. RVNL.NS) for display
    resolved = info.get("resolved_symbol", symbol.upper())

    # 2. Technical analysis
    technical = run_technical_analysis(df)

    # 3. Build market data summary
    latest = df.iloc[-1]
    first = df.iloc[0]
    current_price = float(latest["close"])
    change_pct = round((current_price - float(first["close"])) / float(first["close"]) * 100, 2)

    period_map = {
        AnalysisType.intraday: "5 days (5-min bars)",
        AnalysisType.swing: "6 months (daily bars)",
        AnalysisType.longterm: "2 years (weekly bars)",
    }

    market_data = MarketDataSummary(
        symbol=resolved,
        current_price=current_price,
        open=round(float(latest["open"]), 4),
        high=round(float(latest["high"]), 4),
        low=round(float(latest["low"]), 4),
        close=current_price,
        volume=float(latest["volume"]),
        change_pct=change_pct,
        data_points=len(df),
        period=period_map.get(request.analysis_type, "N/A"),
    )

    # 4. Scoring
    scored = score_analysis(technical, current_price, request.analysis_type)

    # 5. Assemble response
    ind = technical["indicators"]
    trend = technical["trend"]
    sr = technical["support_resistance"]

    return AnalysisResponse(
        symbol=resolved,
        analysis_type=request.analysis_type,
        bias=scored["bias"],
        confidence_score=scored["confidence_score"],
        risk_level=scored["risk_level"],
        market_data=market_data,
        indicators=TechnicalIndicators(**ind),
        trend=TrendAnalysis(**trend),
        support_resistance=SupportResistance(**sr),
        scenarios=[Scenario(**s) for s in scored["scenarios"]],
        reasons=scored["reasons"],
        warnings=scored["warnings"],
    )
