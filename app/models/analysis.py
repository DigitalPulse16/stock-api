from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Enum
from sqlalchemy.sql import func
from app.database import Base
import enum


class AnalysisType(str, enum.Enum):
    intraday = "intraday"
    swing = "swing"
    longterm = "longterm"


class AnalysisRecord(Base):
    __tablename__ = "analysis_records"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), index=True, nullable=False)
    analysis_type = Column(Enum(AnalysisType), nullable=False)
    bias = Column(String(10))  # bullish, bearish, neutral
    confidence_score = Column(Float)
    risk_level = Column(String(10))  # low, medium, high
    result_json = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
