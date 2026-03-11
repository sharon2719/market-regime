import duckdb
import yfinance as yf
import pandas as pd
from pathlib import Path

# Config
TICKERS = ["SPY", "QQQ", "GLD", "TLT", "^VIX"]
START_DATE = "2019-01-01"
DB_PATH = "db/market.duckdb"
SCHEMA_PATH = "sql/schema.sql"

# Connect to DuckDB
con = duckdb.connect(DB_PATH)

# Run schema
schema = Path(SCHEMA_PATH).read_text()
con.executemany("", [])  
for statement in schema.split(";"):
    s = statement.strip()
    if s:
        con.execute(s)

# Download and insert data
for ticker in TICKERS:
    print(f"Fetching {ticker}...")
    df = yf.download(ticker, start=START_DATE, auto_adjust=True)
    df = df.reset_index()
    df.columns = [c[0].lower() if isinstance(c, tuple) else c.lower() for c in df.columns]
    df["ticker"] = ticker.replace("^", "")
    df = df.rename(columns={"date": "date", "open": "open", "high": "high",
                             "low": "low", "close": "close", "volume": "volume"})
    df["adj_close"] = df["close"]
    df = df[["ticker", "date", "open", "high", "low", "close", "adj_close", "volume"]]
    df["date"] = pd.to_datetime(df["date"]).dt.date

    # Upsert — delete then insert
    con.execute(f"DELETE FROM prices WHERE ticker = '{df['ticker'][0]}'")
    con.execute("INSERT INTO prices SELECT * FROM df")
    print(f"  Inserted {len(df)} rows for {ticker}")

print("\nDone! Verifying...")
print(con.execute("SELECT ticker, COUNT(*) as rows FROM prices GROUP BY ticker").fetchdf())

con.close()