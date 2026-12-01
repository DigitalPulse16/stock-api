# Stock Market Analysis API

A production-style AI-powered stock market analysis API built with Python and FastAPI.

## Phase Status

| Phase | Feature | Status |
|-------|---------|--------|
| 1 | Market data fetch + Technical indicators + Trend detection | ✅ Complete |
| 2 | Fundamental analysis (P/E, ROE, debt, cash flow score) | 🔧 Stub ready |
| 3 | AI Vision chart analysis (GPT-4o) | 🔧 Stub ready |

---

## Project Structure

```
stock-api/
├── app/
│   ├── main.py                   # FastAPI app entry point
│   ├── config.py                 # Settings via pydantic-settings
│   ├── database.py               # SQLAlchemy engine + session
│   ├── models/
│   │   └── analysis.py           # DB model for analysis records
│   ├── schemas/
│   │   └── analysis.py           # Pydantic request/response schemas
│   ├── api/
│   │   ├── router.py             # API v1 router
│   │   └── routes/
│   │       └── analysis.py       # /analysis endpoints
│   └── services/
│       ├── market_data.py        # yfinance OHLCV fetcher
│       ├── technical_analysis.py # RSI, MACD, BB, ATR, VWAP, patterns
│       ├── scoring.py            # Bias, confidence, risk, scenarios
│       ├── analysis_service.py   # Orchestration layer
│       ├── fundamentals.py       # Phase 2: fundamental scoring
│       └── ai_vision.py          # Phase 3: GPT-4o chart analysis
├── alembic/                      # DB migrations
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## Quick Start (Local)

### Prerequisites
- Python 3.11+
- PostgreSQL (or skip DB and run without persistence)

### 1. Clone and set up environment

```bash
cd stock-api
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — DATABASE_URL is only needed for Phase 2+ persistence
```

### 3. Run the API

```bash
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs for the interactive Swagger UI.

---

## Docker

```bash
# Start API + PostgreSQL
docker-compose up --build

# API available at http://localhost:8000
```

---

## API Usage

### POST /api/v1/analysis/technical

```bash
curl -X POST http://localhost:8000/api/v1/analysis/technical \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "analysis_type": "swing"}'
```

### GET /api/v1/analysis/technical/{symbol}

```bash
curl http://localhost:8000/api/v1/analysis/technical/TSLA
```

### POST /api/v1/analysis/intraday-picks (Morning Intraday Scan)

Scans a liquid universe of NSE stocks at the morning open and returns the best
intraday setups with buy/sell entry, target, stoploss, support/resistance,
breakout and opening-range breakout signals.

```bash
curl -X POST http://localhost:8000/api/v1/analysis/intraday-picks \
  -H "Content-Type: application/json" \
  -d '{"top_n": 10}'
```

### Telegram morning briefing

Set in `.env`:
```
TELEGRAM_BOT_TOKEN=...   # from @BotFather
TELEGRAM_CHAT_ID=...     # your chat id
ENABLE_TELEGRAM=true
BRIEFING_DRY_RUN=false
```

Manual trigger:
```bash
curl -X POST "http://localhost:8000/api/v1/analysis/briefing/send-now?top_n=10&dry_run=false"
# or preview text only:
curl "http://localhost:8000/api/v1/analysis/briefing/preview?top_n=10"
```

CLI (for cron / GitHub Actions / Task Scheduler):
```bash
python -m app.cli send-briefing --top-n 10 --dry-run
```

Free daily delivery via GitHub Actions: see `.github/workflows/morning-briefing.yml`
(runs 09:18 IST, Mon-Fri). Add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`
as repository secrets.

### Analysis types
| Type | Data | Interval |
|------|------|----------|
| `intraday` | Last 5 days | 5-minute bars |
| `swing` | Last 6 months | Daily bars |
| `longterm` | Last 2 years | Weekly bars |

---

## Sample Response

```json
{
  "symbol": "AAPL",
  "analysis_type": "swing",
  "bias": "bullish",
  "confidence_score": 72.5,
  "risk_level": "medium",
  "market_data": {
    "symbol": "AAPL",
    "current_price": 189.30,
    "change_pct": 4.2,
    "data_points": 126,
    "period": "6 months (daily bars)"
  },
  "indicators": {
    "rsi": 58.4,
    "macd": 1.23,
    "macd_signal": 0.87,
    "sma_20": 185.1,
    "sma_50": 180.3,
    "bb_upper": 195.2,
    "bb_lower": 175.0,
    "atr": 3.21,
    "volume_ratio": 1.4
  },
  "trend": {
    "primary_trend": "uptrend",
    "short_term_trend": "uptrend",
    "trend_strength": "moderate",
    "above_sma_20": true,
    "above_sma_50": true,
    "detected_patterns": ["Higher Highs & Higher Lows (uptrend structure)"]
  },
  "support_resistance": {
    "key_support": 181.50,
    "key_resistance": 195.00
  },
  "scenarios": [
    {
      "label": "Bullish Case",
      "description": "Momentum continues. Price could test resistance.",
      "target_price": 195.00,
      "stop_loss": 181.50
    }
  ],
  "reasons": [
    "RSI (58.4) shows bullish momentum.",
    "MACD is above signal line (bullish momentum).",
    "Price is in a primary uptrend (above key moving averages)."
  ],
  "disclaimer": "This analysis is for informational purposes only..."
}
```

---

## Running Without PostgreSQL

Phase 1 (technical analysis) works without a database. Simply run:

```bash
uvicorn app.main:app --reload
```

The `DATABASE_URL` in `.env` is only used for persisting analysis records (Phase 2+).

---

## Phase 2 & 3 Activation

**Fundamental analysis** — already implemented in `services/fundamentals.py`.
Wire it into `analysis_service.py` by calling `run_fundamental_analysis(info)` after the market data fetch.

**AI Chart Analysis** — set `OPENAI_API_KEY` in `.env`.
Add a `/analysis/chart` endpoint that accepts a file upload and calls `analyze_chart_image()`.
