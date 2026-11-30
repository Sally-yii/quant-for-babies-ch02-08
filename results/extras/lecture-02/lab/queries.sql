-- SIMULATED DATA ONLY

-- select
SELECT symbol, trade_date, close, volume
FROM prices
WHERE symbol = 'SIM001' AND trade_date >= '2024-01-10'
ORDER BY trade_date
LIMIT 5;

-- aggregate
SELECT symbol, COUNT(*) AS n_bars,
       AVG(close) AS avg_close, SUM(amount) AS total_amount
FROM prices
GROUP BY symbol
ORDER BY symbol;

-- left_join
SELECT s.symbol, s.name, COUNT(q.trade_date) AS n_bars
FROM securities AS s
LEFT JOIN prices AS q
  ON s.symbol = q.symbol AND q.trade_date >= '2024-01-01'
GROUP BY s.symbol, s.name
ORDER BY s.symbol;

-- lag
WITH previous AS (
  SELECT symbol, trade_date, close,
         LAG(close) OVER (
           PARTITION BY symbol ORDER BY trade_date
         ) AS prev_close
  FROM prices
)
SELECT symbol, trade_date, close, prev_close,
       1.0 * close / NULLIF(prev_close, 0) - 1 AS return_observed
FROM previous
ORDER BY symbol, trade_date;

-- latest
WITH ranked AS (
  SELECT symbol, trade_date, close,
         ROW_NUMBER() OVER (
           PARTITION BY symbol ORDER BY trade_date DESC
         ) AS rn
  FROM prices
)
SELECT symbol, trade_date, close
FROM ranked WHERE rn = 1
ORDER BY symbol;