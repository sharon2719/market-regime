-- Daily log returns
CREATE OR REPLACE VIEW v_returns AS
SELECT
    ticker,
    date,
    close,
    LN(close / LAG(close)     OVER (PARTITION BY ticker ORDER BY date)) AS daily_return,
    LN(close / LAG(close, 5)  OVER (PARTITION BY ticker ORDER BY date)) AS return_5d,
    LN(close / LAG(close, 20) OVER (PARTITION BY ticker ORDER BY date)) AS return_20d,
    LN(close / LAG(close, 60) OVER (PARTITION BY ticker ORDER BY date)) AS return_60d
FROM prices;

-- Realized volatility
CREATE OR REPLACE VIEW v_volatility AS
SELECT
    ticker,
    date,
    STDDEV(daily_return) OVER (PARTITION BY ticker ORDER BY date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) * SQRT(252) AS vol_20d,
    STDDEV(daily_return) OVER (PARTITION BY ticker ORDER BY date ROWS BETWEEN 59 PRECEDING AND CURRENT ROW) * SQRT(252) AS vol_60d
FROM v_returns;

-- Momentum
CREATE OR REPLACE VIEW v_momentum AS
SELECT
    ticker,
    date,
    close,
    (close - AVG(close) OVER (PARTITION BY ticker ORDER BY date ROWS BETWEEN 49  PRECEDING AND CURRENT ROW))
        / AVG(close) OVER (PARTITION BY ticker ORDER BY date ROWS BETWEEN 49  PRECEDING AND CURRENT ROW) AS momentum_50d,
    (close - AVG(close) OVER (PARTITION BY ticker ORDER BY date ROWS BETWEEN 199 PRECEDING AND CURRENT ROW))
        / AVG(close) OVER (PARTITION BY ticker ORDER BY date ROWS BETWEEN 199 PRECEDING AND CURRENT ROW) AS momentum_200d
FROM prices;

-- Final feature view for SPY (ML-ready, self-contained)
CREATE OR REPLACE VIEW v_features AS
WITH base AS (
    SELECT
        ticker,
        date,
        close,
        LN(close / LAG(close)      OVER (PARTITION BY ticker ORDER BY date)) AS daily_return,
        LN(close / LAG(close, 5)   OVER (PARTITION BY ticker ORDER BY date)) AS return_5d,
        LN(close / LAG(close, 20)  OVER (PARTITION BY ticker ORDER BY date)) AS return_20d,
        LN(close / LAG(close, 60)  OVER (PARTITION BY ticker ORDER BY date)) AS return_60d,
        AVG(close) OVER (PARTITION BY ticker ORDER BY date ROWS BETWEEN 49  PRECEDING AND CURRENT ROW) AS ma_50d,
        AVG(close) OVER (PARTITION BY ticker ORDER BY date ROWS BETWEEN 199 PRECEDING AND CURRENT ROW) AS ma_200d
    FROM prices
    WHERE ticker = 'SPY'
),
with_vol AS (
    SELECT *,
        STDDEV(daily_return) OVER (ORDER BY date ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) * SQRT(252) AS vol_20d,
        STDDEV(daily_return) OVER (ORDER BY date ROWS BETWEEN 59 PRECEDING AND CURRENT ROW) * SQRT(252) AS vol_60d,
        (close - ma_50d)  / ma_50d  AS momentum_50d,
        (close - ma_200d) / ma_200d AS momentum_200d
    FROM base
)
SELECT
    date,
    daily_return,
    return_5d,
    return_20d,
    return_60d,
    vol_20d,
    vol_60d,
    momentum_50d,
    momentum_200d
FROM with_vol
WHERE date >= '2019-07-01'
ORDER BY date;