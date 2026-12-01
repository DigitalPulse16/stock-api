"""
Market data fetching service using yfinance.
Supports Indian stocks (NSE/BSE) by name or ticker, and US stocks.
"""
import yfinance as yf
import pandas as pd
from typing import Optional, Tuple
from app.schemas.analysis import AnalysisType
import logging

logger = logging.getLogger(__name__)

ANALYSIS_CONFIG = {
    AnalysisType.intraday: {"period": "5d",  "interval": "5m"},
    AnalysisType.swing:    {"period": "6mo", "interval": "1d"},
    AnalysisType.longterm: {"period": "2y",  "interval": "1wk"},
}

# Map of common Indian company names / aliases → NSE ticker (without .NS)
INDIAN_NAME_MAP = {
    "RAIL VIKAS NIGAM": "RVNL", "RVNL": "RVNL",
    "RELIANCE INDUSTRIES": "RELIANCE", "RELIANCE": "RELIANCE",
    "TCS": "TCS", "TATA CONSULTANCY": "TCS", "TATA CONSULTANCY SERVICES": "TCS",
    "INFOSYS": "INFY", "INFY": "INFY",
    "HDFC BANK": "HDFCBANK", "HDFCBANK": "HDFCBANK",
    "ICICI BANK": "ICICIBANK", "ICICIBANK": "ICICIBANK",
    "STATE BANK OF INDIA": "SBIN", "STATE BANK": "SBIN", "SBI": "SBIN", "SBIN": "SBIN",
    "WIPRO": "WIPRO",
    "HCL TECHNOLOGIES": "HCLTECH", "HCL TECH": "HCLTECH", "HCLTECH": "HCLTECH",
    "BAJAJ FINANCE": "BAJFINANCE", "BAJFINANCE": "BAJFINANCE",
    "BAJAJ FINSERV": "BAJAJFINSV",
    "BHARTI AIRTEL": "BHARTIARTL", "AIRTEL": "BHARTIARTL", "BHARTIARTL": "BHARTIARTL",
    "ADANI PORTS": "ADANIPORTS", "ADANIPORTS": "ADANIPORTS",
    "ADANI ENTERPRISES": "ADANIENT", "ADANIENT": "ADANIENT",
    "ADANI GREEN": "ADANIGREEN",
    "ADANI POWER": "ADANIPOWER",
    "ASIAN PAINTS": "ASIANPAINT", "ASIANPAINT": "ASIANPAINT",
    "KOTAK MAHINDRA BANK": "KOTAKBANK", "KOTAK BANK": "KOTAKBANK", "KOTAK": "KOTAKBANK",
    "AXIS BANK": "AXISBANK", "AXISBANK": "AXISBANK",
    "MARUTI SUZUKI": "MARUTI", "MARUTI": "MARUTI",
    "TATA MOTORS": "TATAMOTORS", "TATAMOTORS": "TATAMOTORS",
    "TATA STEEL": "TATASTEEL", "TATASTEEL": "TATASTEEL",
    "NTPC": "NTPC",
    "ONGC": "ONGC",
    "POWER GRID": "POWERGRID", "POWER GRID CORPORATION": "POWERGRID",
    "ULTRATECH CEMENT": "ULTRACEMCO", "ULTRATECH": "ULTRACEMCO",
    "HINDALCO": "HINDALCO",
    "JSW STEEL": "JSWSTEEL", "JSWSTEEL": "JSWSTEEL",
    "NESTLE INDIA": "NESTLEIND", "NESTLE": "NESTLEIND",
    "DIVIS LABORATORIES": "DIVISLAB", "DIVIS": "DIVISLAB",
    "DR REDDYS": "DRREDDY", "DR REDDY": "DRREDDY", "DRREDDY": "DRREDDY",
    "CIPLA": "CIPLA",
    "SUN PHARMA": "SUNPHARMA", "SUN PHARMACEUTICAL": "SUNPHARMA",
    "TITAN": "TITAN", "TITAN COMPANY": "TITAN",
    "INDUSIND BANK": "INDUSINDBK", "INDUSIND": "INDUSINDBK",
    "HERO MOTOCORP": "HEROMOTOCO", "HERO MOTO": "HEROMOTOCO",
    "BAJAJ AUTO": "BAJAJ-AUTO",
    "EICHER MOTORS": "EICHERMOT",
    "UPL": "UPL",
    "GRASIM": "GRASIM", "GRASIM INDUSTRIES": "GRASIM",
    "TECH MAHINDRA": "TECHM", "TECHM": "TECHM",
    "LARSEN AND TOUBRO": "LT", "LARSEN & TOUBRO": "LT", "L&T": "LT", "LT": "LT",
    "ITC": "ITC", "ITC LIMITED": "ITC",
    "BRITANNIA": "BRITANNIA", "BRITANNIA INDUSTRIES": "BRITANNIA",
    "HAL": "HAL", "HINDUSTAN AERONAUTICS": "HAL",
    "BEL": "BEL", "BHARAT ELECTRONICS": "BEL",
    "BHEL": "BHEL", "BHARAT HEAVY ELECTRICALS": "BHEL",
    "IRCTC": "IRCTC",
    "IRFC": "IRFC", "INDIAN RAILWAY FINANCE": "IRFC",
    "COAL INDIA": "COALINDIA", "COALINDIA": "COALINDIA",
    "VEDANTA": "VEDL", "VEDL": "VEDL",
    "MAHINDRA AND MAHINDRA": "M&M", "M&M": "M&M", "MAHINDRA": "M&M",
    "ZOMATO": "ZOMATO",
    "PAYTM": "PAYTM", "ONE97 COMMUNICATIONS": "PAYTM",
    "NYKAA": "NYKAA", "FSN ECOMMERCE": "NYKAA",
    "POLICYBAZAAR": "POLICYBZR", "PB FINTECH": "POLICYBZR",
    "DMART": "DMART", "AVENUE SUPERMARTS": "DMART",
    "TATA CONSUMER": "TATACONSUM",
    "TATA POWER": "TATAPOWER",
    "HAVELLS": "HAVELLS",
    "PIDILITE": "PIDILITIND",
    "SIEMENS": "SIEMENS",
    "ABB": "ABB",
    "MUTHOOT FINANCE": "MUTHOOTFIN",
    "SHRIRAM FINANCE": "SHRIRAMFIN",
    "GODREJ CONSUMER": "GODREJCP",
    "GODREJ PROPERTIES": "GODREJPROP",
    "PRESTIGE ESTATES": "PRESTIGE",
    "DLF": "DLF",
    "OBEROI REALTY": "OBEROIRLTY",
    "HINDUSTAN UNILEVER": "HINDUNILVR", "HUL": "HINDUNILVR",
    "DABUR": "DABUR",
    "MARICO": "MARICO",
    "COLGATE": "COLPAL", "COLGATE PALMOLIVE": "COLPAL",
    "BERGER PAINTS": "BERGEPAINT",
    "KANSAI NEROLAC": "KANSAINER",
    "INDIGO": "INDIGO", "INTERGLOBE AVIATION": "INDIGO",
    "SPICEJET": "SPICEJET",
    "AUROBINDO PHARMA": "AUROPHARMA",
    "LUPIN": "LUPIN",
    "TORRENT PHARMA": "TORNTPHARM",
    "BIOCON": "BIOCON",
    "MOTHERSON SUMI": "MOTHERSON",
    "BOSCH": "BOSCHLTD",
    "MRF": "MRF",
    "APOLLO TYRES": "APOLLOTYRE",
    "CEAT": "CEATLTD",
    "EXIDE": "EXIDEIND",
    "AMARA RAJA": "AMARAJABAT",
    "TATA CHEMICALS": "TATACHEM",
    "UPL LIMITED": "UPL",
    "COROMANDEL": "COROMANDEL",
    "CHAMBAL FERTILISERS": "CHAMBLFERT",
    "NMDC": "NMDC",
    "SAIL": "SAIL", "STEEL AUTHORITY": "SAIL",
    "NALCO": "NATIONALUM",
    "MOIL": "MOIL",
    "OIL INDIA": "OIL",
    "BPCL": "BPCL", "BHARAT PETROLEUM": "BPCL",
    "HPCL": "HPCL", "HINDUSTAN PETROLEUM": "HPCL",
    "IOC": "IOC", "INDIAN OIL": "IOC",
    "GAIL": "GAIL",
    "PETRONET": "PETRONET",
    "GUJARAT GAS": "GUJGASLTD",
    "MAHANAGAR GAS": "MGL",
    "INDRAPRASTHA GAS": "IGL",
    "CONCOR": "CONCOR", "CONTAINER CORPORATION": "CONCOR",
    "GATEWAY DISTRIPARKS": "GDPL",
    "INDIAN BANK": "INDIANB",
    "BANK OF BARODA": "BANKBARODA",
    "CANARA BANK": "CANBK",
    "PUNJAB NATIONAL BANK": "PNB",
    "UNION BANK": "UNIONBANK",
    "FEDERAL BANK": "FEDERALBNK",
    "BANDHAN BANK": "BANDHANBNK",
    "RBL BANK": "RBLBANK",
    "YES BANK": "YESBANK",
    "IDFC FIRST BANK": "IDFCFIRSTB",
    "IDBI BANK": "IDBI",
    "LIC HOUSING": "LICHSGFIN",
    "HDFC LIFE": "HDFCLIFE",
    "SBI LIFE": "SBILIFE",
    "ICICI PRUDENTIAL": "ICICIPRULI",
    "SBI CARDS": "SBICARD",
    "CHOLAMANDALAM": "CHOLAFIN",
    "MANAPPURAM": "MANAPPURAM",
}


def _resolve_symbol(raw: str) -> str:
    """
    Resolve a user input (name or ticker) to a Yahoo Finance-compatible symbol.
    Priority: already has suffix → NSE name map → raw NSE ticker → US ticker.
    """
    s = raw.upper().strip()

    # Already fully qualified
    if s.endswith(".NS") or s.endswith(".BO"):
        return s

    # Exact match in name map
    if s in INDIAN_NAME_MAP:
        return INDIAN_NAME_MAP[s] + ".NS"

    # Partial / substring match (handles "Rail Vikas Nigam Limited" etc.)
    for name, ticker in INDIAN_NAME_MAP.items():
        if name in s:
            return ticker + ".NS"
        # Check if user input is contained in the map key
        if len(s) >= 4 and s in name:
            return ticker + ".NS"

    # No spaces and short → likely a raw NSE ticker
    if " " not in s and len(s) <= 15:
        return s  # caller will add .NS suffix in fallback loop

    # Multi-word unrecognised → strip spaces and try as NSE ticker
    return s.replace(" ", "") + ".NS"


def _download(sym: str, period: str, interval: str) -> Optional[pd.DataFrame]:
    """Download OHLCV from yfinance. Returns None on empty or error."""
    try:
        df = yf.download(
            tickers=sym,
            period=period,
            interval=interval,
            auto_adjust=True,
            progress=False,
        )
        if df is None or df.empty:
            return None

        # Flatten MultiIndex columns (yfinance >=0.2.x multi-ticker format)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [col[0] for col in df.columns]

        df.columns = [str(c).lower().strip() for c in df.columns]

        needed = ["open", "high", "low", "close", "volume"]
        if not all(c in df.columns for c in needed):
            return None

        df = df[needed].copy()
        df.dropna(inplace=True)
        return df if not df.empty else None
    except Exception as exc:
        logger.debug(f"Download failed for {sym}: {exc}")
        return None


def fetch_ohlcv(
    symbol: str,
    analysis_type: AnalysisType,
    interval: Optional[str] = None,
) -> Tuple[pd.DataFrame, dict]:
    cfg          = ANALYSIS_CONFIG.get(analysis_type, ANALYSIS_CONFIG[AnalysisType.swing])
    period       = cfg["period"]
    use_interval = interval or cfg["interval"]
    raw          = symbol.strip()
    primary      = _resolve_symbol(raw)

    # Build a fallback list so we try multiple variants before giving up
    candidates = [primary]

    base = primary.replace(".NS", "").replace(".BO", "")

    # If primary didn't already have an exchange suffix, try NSE then BSE
    if not primary.endswith(".NS") and not primary.endswith(".BO"):
        candidates += [primary + ".NS", primary + ".BO"]
    elif primary.endswith(".NS"):
        candidates.append(base + ".BO")   # BSE fallback
    else:
        candidates.append(base + ".NS")   # NSE fallback

    df = None
    resolved_sym = primary
    for sym in candidates:
        logger.info(f"Trying symbol: {sym}")
        df = _download(sym, period, use_interval)
        if df is not None and len(df) >= 10:
            resolved_sym = sym
            break

    if df is None or df.empty:
        raise ValueError(
            f"No market data found for '{raw}'. "
            f"Tried: {', '.join(candidates)}. "
            "For Indian stocks use NSE ticker (e.g. RVNL, RELIANCE, INFY) "
            "or company name. For US stocks use standard ticker (AAPL, TSLA)."
        )

    if len(df) < 20:
        raise ValueError(
            f"Insufficient data for '{resolved_sym}' — only {len(df)} bars. "
            "Try 'swing' or 'longterm' analysis type for more data."
        )

    info = _get_fast_info(resolved_sym)
    info["resolved_symbol"] = resolved_sym

    logger.info(f"Fetched {len(df)} bars for {resolved_sym} ({use_interval}, {period})")
    return df, info


def _get_fast_info(symbol: str) -> dict:
    info: dict = {}
    try:
        fi = yf.Ticker(symbol).fast_info
        info = {
            "name":           getattr(fi, "display_name", symbol),
            "market_cap":     getattr(fi, "market_cap", None),
            "52w_high":       getattr(fi, "year_high", None),
            "52w_low":        getattr(fi, "year_low", None),
            "dividend_yield": getattr(fi, "dividend_yield", None),
            "sector": "N/A", "industry": "N/A",
            "pe_ratio": None, "roe": None,
            "debt_to_equity": None, "free_cash_flow": None,
        }
    except Exception:
        logger.debug(f"fast_info unavailable for {symbol}")
    return info
