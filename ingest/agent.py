import duckdb
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Load current market state from DuckDB
con = duckdb.connect("db/market.duckdb")

regime = con.execute("""
    SELECT regime_label, confidence, date
    FROM regimes
    WHERE ticker = 'SPY'
    ORDER BY date DESC
    LIMIT 1
""").fetchdf()

features = con.execute("""
    SELECT * FROM v_features
    ORDER BY date DESC
    LIMIT 5
""").fetchdf()

con.close()

# Build context for the agent
current = regime.iloc[0]
recent = features.to_string(index=False)

prompt = f"""
You are a quantitative market analyst. Based on the following market data, provide a concise daily market intelligence digest.

CURRENT MARKET REGIME
---------------------
Date: {current['date']}
Regime: {current['regime_label']}
Confidence: {current['confidence']:.1%}

RECENT FEATURE MATRIX (last 5 days)
-------------------------------------
{recent}

Please provide:
1. REGIME INTERPRETATION — what this regime means and how long it typically lasts
2. RISK STANCE — risk-on or risk-off and why
3. 3 THINGS TO WATCH — specific indicators or levels to monitor
4. SUGGESTED POSITIONING — broad asset allocation thoughts (not financial advice)

Be concise, specific, and data-driven. Reference the actual numbers above.
"""

# Call Groq
client = Groq(api_key=os.environ["GROQ_API_KEY"])

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.3
)

digest = response.choices[0].message.content

print("\n" + "="*60)
print("DAILY MARKET INTELLIGENCE DIGEST")
print("="*60)
print(digest)
print("="*60)

# Save to file
with open("db/latest_digest.txt", "w") as f:
    f.write(f"Date: {current['date']}\n")
    f.write(f"Regime: {current['regime_label']} ({current['confidence']:.1%} confidence)\n\n")
    f.write(digest)

print("\nDigest saved to db/latest_digest.txt")