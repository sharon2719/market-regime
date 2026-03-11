import duckdb
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

con = duckdb.connect("db/market.duckdb")
df = con.execute("""
    SELECT p.date, p.close, r.regime_id, r.regime_label
    FROM prices p
    JOIN regimes r ON p.date = r.date AND r.ticker = 'SPY'
    WHERE p.ticker = 'SPY'
    ORDER BY p.date
""").fetchdf()
con.close()

COLORS = {0: "#e74c3c", 1: "#2ecc71", 2: "#8e44ad", 3: "#f39c12"}
LABELS = {0: "Bear/Recovery", 1: "Bull", 2: "Crisis", 3: "Choppy"}

fig, ax = plt.subplots(figsize=(14, 6))

for regime_id, color in COLORS.items():
    mask = df["regime_id"] == regime_id
    ax.fill_between(df["date"], df["close"].min(), df["close"].max(),
                    where=mask, alpha=0.25, color=color)

ax.plot(df["date"], df["close"], color="black", linewidth=1)
ax.set_title("SPY Price with Market Regimes (2019-2026)")
ax.set_ylabel("Price")

patches = [mpatches.Patch(color=COLORS[i], label=LABELS[i]) for i in COLORS]
ax.legend(handles=patches, loc="upper left")

plt.tight_layout()
plt.savefig("db/regimes_plot.png", dpi=150)
plt.show()
print("Plot saved to db/regimes_plot.png")