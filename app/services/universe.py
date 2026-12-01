"""
Curated universe of liquid Indian (NSE) stocks suitable for intraday trading.
"""
from typing import List

INTRADAY_UNIVERSE: List[str] = [
    "RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "INFY", "SBIN", "BHARTIARTL",
    "ITC", "LT", "KOTAKBANK", "AXISBANK", "BAJFINANCE", "MARUTI", "SUNPHARMA",
    "WIPRO", "HCLTECH", "ASIANPAINT", "TITAN", "ULTRACEMCO", "NESTLEIND",
    "POWERGRID", "NTPC", "ONGC", "COALINDIA", "TATASTEEL", "JSWSTEEL",
    "HINDALCO", "GRASIM", "ADANIENT", "ADANIPORTS", "TATAPOWER", "TATACONSUM",
    "BAJAJ-AUTO", "EICHERMOT", "HEROMOTOCO", "M&M", "TECHM", "HINDUNILVR",
    "DABUR", "MARICO", "BRITANNIA", "DIVISLAB", "DRREDDY", "CIPLA",
    "APOLLOHOSP", "INDIGO", "ETERNAL", "IRCTC", "HAL", "BEL", "BHEL",
    "DLF", "GODREJCP", "PIDILITIND", "HAVELLS", "SIEMENS", "ABB",
    "VEDL", "NMDC", "SAIL", "BPCL", "IOC", "GAIL", "BANKBARODA", "PNB",
    "CANBK", "FEDERALBNK", "INDUSINDBK", "CHOLAFIN", "SBILIFE", "HDFCLIFE",
    "SBICARD", "TORNTPHARM", "LUPIN", "AUROPHARMA", "BIOCON",
    "MOTHERSON", "BOSCHLTD", "MRF", "EXIDEIND",
]


def nse_tickers(symbols):
    return [s if (s.endswith(".NS") or s.endswith(".BO")) else s + ".NS" for s in symbols]