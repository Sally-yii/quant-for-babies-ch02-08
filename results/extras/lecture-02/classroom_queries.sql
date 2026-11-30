-- 01 股票说明表：每个代码最多对应一行
CREATE TABLE IF NOT EXISTS securities (
    symbol TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL,
    industry TEXT
);

-- 02 行情表：价格为正，数量非负，交易日必须有值
CREATE TABLE IF NOT EXISTS prices (
    symbol TEXT NOT NULL,
    trade_date TEXT NOT NULL,
    open REAL NOT NULL CHECK (open > 0),
    high REAL NOT NULL CHECK (high > 0),
    low REAL NOT NULL CHECK (low > 0),
    close REAL NOT NULL CHECK (close > 0),
    volume REAL NOT NULL CHECK (volume >= 0),
    amount REAL NOT NULL CHECK (amount >= 0),
    PRIMARY KEY (symbol, trade_date),
    CHECK (low <= open AND low <= close),
    CHECK (high >= open AND high >= close AND high >= low)
);

-- 03 跨股票按日期查询时可使用这个索引
CREATE INDEX IF NOT EXISTS idx_prices_date ON prices(trade_date);

-- 01 只取本问题需要的列
SELECT symbol, trade_date, close, volume
-- 02 指定行情表
FROM prices
-- 03 先选择股票，再选择日期范围；BETWEEN 包含两个端点
WHERE symbol = 'SIM001'
  AND trade_date BETWEEN '2024-01-01' AND '2024-02-29'
-- 04 显式排序，不依赖数据库碰巧返回的顺序
ORDER BY trade_date ASC;

-- 01 每只股票输出一行，给计算结果起一个清晰名字
SELECT symbol,
       COUNT(*) AS n_rows,
       COUNT(amount) AS n_amount,
       MIN(trade_date) AS first_date,
       MAX(trade_date) AS last_date,
       AVG(amount) AS avg_amount
-- 02 WHERE 在分组之前筛选原始行
FROM prices
WHERE trade_date >= '2024-01-01'
-- 03 按代码形成分组
GROUP BY symbol
-- 04 HAVING 在分组之后筛选统计结果
HAVING COUNT(*) >= 20
-- 05 稳定排序；平均成交额相同时用代码决定先后
ORDER BY avg_amount DESC, symbol ASC;

-- 01 p 和 s 是两张表的短别名，用来说明字段来自哪里
SELECT p.symbol, p.trade_date, p.close,
       s.name, s.industry
-- 02 prices 放在左侧，它的行需要保留
FROM prices AS p
-- 03 按证券代码匹配右表，匹配不到时右侧字段为 NULL
LEFT JOIN securities AS s ON p.symbol = s.symbol
-- 04 这里只筛左表条件，不把缺失的右表记录排除
WHERE p.trade_date >= '2024-01-01'
ORDER BY p.symbol, p.trade_date;

-- 01 右表代码唯一时，这个检查应返回零行
SELECT symbol, COUNT(*) AS n
FROM securities
GROUP BY symbol
HAVING COUNT(*) > 1;

-- 02 量化统计连接后仍缺少说明的行情行数
SELECT COUNT(*) AS unmatched_rows
FROM prices AS p
LEFT JOIN securities AS s ON p.symbol = s.symbol
WHERE s.symbol IS NULL;

-- 01 CTE 是有名字的中间查询，先把上一条价格算出来
WITH lagged AS (
    SELECT symbol, trade_date, close,
           LAG(close) OVER (
               PARTITION BY symbol ORDER BY trade_date
           ) AS prev_close
    FROM prices
)
-- 02 在外层使用中间结果，明确处理第一条和零分母
SELECT symbol, trade_date, close, prev_close,
       CASE WHEN prev_close > 0
            THEN 1.0 * close / prev_close - 1.0
            ELSE NULL END AS price_return
FROM lagged
-- 03 日期筛选放在窗口计算之后，保留区间第一天的历史参照
WHERE trade_date BETWEEN '2024-01-01' AND '2024-02-29'
ORDER BY symbol, trade_date;

-- 01 在每个股票分组内，按日期倒序编号
WITH ranked AS (
    SELECT symbol, trade_date, close,
           ROW_NUMBER() OVER (
               PARTITION BY symbol ORDER BY trade_date DESC
           ) AS rn
    FROM prices
)
-- 02 外层挑出每组编号为 1 的那一整行
SELECT symbol, trade_date, close
FROM ranked
WHERE rn = 1
ORDER BY symbol;

-- 01 保留全部行情；缺少说明的 name 为 NULL
SELECT p.symbol, p.trade_date, p.close, s.name
FROM prices AS p
LEFT JOIN securities AS s ON p.symbol = s.symbol
ORDER BY p.symbol, p.trade_date;

-- 02 去重后报告缺少说明的证券代码
SELECT DISTINCT p.symbol
FROM prices AS p
LEFT JOIN securities AS s ON p.symbol = s.symbol
WHERE s.symbol IS NULL
ORDER BY p.symbol;

-- 03 这两个数字应相等，前提是右表代码唯一
SELECT (SELECT COUNT(*) FROM prices) AS before_rows,
       (SELECT COUNT(*) FROM prices AS p
        LEFT JOIN securities AS s ON p.symbol = s.symbol) AS after_rows;