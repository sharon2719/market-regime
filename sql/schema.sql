CREATE TABLE IF NOT EXISTS prices (
    ticker      VARCHAR,
    date        DATE,
    open        DOUBLE,
    high        DOUBLE,
    low         DOUBLE,
    close       DOUBLE,
    adj_close   DOUBLE,
    volume      BIGINT,
    PRIMARY KEY (ticker, date)
);

CREATE TABLE IF NOT EXISTS regimes (
    ticker        VARCHAR,
    date          DATE,
    regime_id     INTEGER,
    regime_label  VARCHAR,
    confidence    DOUBLE,
    PRIMARY KEY (ticker, date)
);