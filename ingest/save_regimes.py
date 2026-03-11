import duckdb
import numpy as np
import pandas as pd
import pickle

# Load model and features
con = duckdb.connect("db/market.duckdb")
df = con.execute("SELECT * FROM v_features ORDER BY date").fetchdf()

FEATURES = ["daily_return", "vol_20d", "momentum_50d", "momentum_200d"]
df = df.dropna(subset=FEATURES).copy()

with open("db/hmm_model.pkl", "rb") as f:
    model = pickle.load(f)

X = df[FEATURES].values
df["regime_id"] = model.predict(X)

# Get probability/confidence of predicted regime
probs = model.predict_proba(X)
df["confidence"] = probs[np.arange(len(probs)), df["regime_id"].values]

# Map regime labels
LABELS = {0: "Bear/Recovery", 1: "Bull", 2: "Crisis", 3: "Choppy"}
df["regime_label"] = df["regime_id"].map(LABELS)
df["ticker"] = "SPY"

# Save to DuckDB
con.execute("DELETE FROM regimes WHERE ticker = 'SPY'")
out = df[["ticker", "date", "regime_id", "regime_label", "confidence"]]
con.execute("INSERT INTO regimes SELECT * FROM out")

print("Saved regimes to DuckDB!")
print(con.execute("SELECT * FROM regimes ORDER BY date DESC LIMIT 5").fetchdf().to_string())
con.close()