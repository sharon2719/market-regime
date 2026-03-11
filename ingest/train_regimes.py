import duckdb
import numpy as np
import pandas as pd
from hmmlearn.hmm import GaussianHMM
import matplotlib.pyplot as plt
import pickle
from pathlib import Path

# Load features from DuckDB
con = duckdb.connect("db/market.duckdb")
df = con.execute("SELECT * FROM v_features ORDER BY date").fetchdf()
con.close()

# Feature matrix for HMM
FEATURES = ["daily_return", "vol_20d", "momentum_50d", "momentum_200d"]
X = df[FEATURES].dropna().values

# Train HMM with 4 hidden states (regimes)
model = GaussianHMM(
    n_components=4,
    covariance_type="full",
    n_iter=1000,
    random_state=42
)
model.fit(X)

# Predict regimes
df = df.dropna(subset=FEATURES).copy()
df["regime_id"] = model.predict(X)

# Print regime stats to understand what each state means
print("\nRegime Statistics:")
print(df.groupby("regime_id")[FEATURES].mean().round(4))

# Save model
Path("db").mkdir(exist_ok=True)
with open("db/hmm_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("\nModel saved to db/hmm_model.pkl")
print(f"\nCurrent regime: {df['regime_id'].iloc[-1]}")
print(df.tail(5)[["date", "regime_id"]])