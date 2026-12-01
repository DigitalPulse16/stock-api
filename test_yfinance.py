import yfinance as yf
import pandas as pd

def test_ticker(ticker):
    print(f"Testing {ticker}...")
    try:
        df = yf.download(tickers=ticker, period="5d", interval="5m", auto_adjust=True, progress=False)
        print(f"Downloaded {len(df)} rows for {ticker}")
        if not df.empty:
            print(df.head())
    except Exception as e:
        print(f"Error downloading {ticker}: {e}")

test_ticker("RVNL.NS")
test_ticker("RVNL.BO")
