"""Notebook 导出的完整执行代码。先运行 scripts/reproduce_extras.py 建立实验输入。"""
# %%
from pathlib import Path
import os, sys, json, sqlite3, shutil, hashlib
extra = os.environ.get('REPRO_EXTRA_PACKAGES')
if extra: sys.path.insert(0, extra)
import pandas as pd
from IPython.display import display
ROOT = next(p for p in (Path.cwd(), *Path.cwd().parents) if (p / 'source/extras').is_dir())
TABLES = ROOT / 'results/extras/lecture-02/examples'
TABLES.mkdir(parents=True, exist_ok=True)
RUNTIME = ROOT / '.cache/extras-02'
(RUNTIME / 'work/lecture-02-run').mkdir(parents=True, exist_ok=True)
shutil.copy2(ROOT / 'results/extras/lecture-02/lab/research_simulated.sqlite', RUNTIME / 'work/lecture-02-run/research_simulated.sqlite')
os.chdir(RUNTIME)
# 采集脚本已真实联网成功；课堂短例回放该次快照，避免反复请求触发限流。
import akshare as ak
def _classroom_snapshot(symbol, period, start_date, end_date, adjust):
    assert (symbol, period, start_date, end_date, adjust) == ('601318', 'daily', '20250620', '20250704', '')
    return pd.read_csv(ROOT / 'results/extras/lecture-02/pingan-snapshot-01/601318_raw.csv', parse_dates=['日期'])
ak.stock_zh_a_hist = _classroom_snapshot
con = sqlite3.connect('work/lecture-02-run/research_simulated.sqlite')
sql_outputs = []
_table_hashes = {}


# %%
import pandas as pd                    # 1. 导入表格工具，简称 pd
prices = pd.DataFrame({                # 2. 字典的键是列名，值是一列数据
    "symbol": ["SIM001", "SIM001"],
    "close": [100.0, 105.0],
})
prices["change"] = prices["close"] / 100 - 1  # 3. 整列计算并新增列
print(prices.head())                    # 4. 显示前几行
print(prices.shape)                     # 5. 查看（行数，列数）

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block02_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
from pathlib import Path                            # 1. 处理文件路径
import akshare as ak                                # 2. 导入采集工具

raw = ak.stock_zh_a_hist(                            # 3. 请求历史行情
    symbol="601318",                                # 4. 六位代码是字符串
    period="daily",                                 # 5. 日频
    start_date="20250620", end_date="20250704",      # 6. 日期区间
    adjust="",                                      # 7. 空串表示不复权
)
required = {"日期", "开盘", "最高", "最低", "收盘", "成交量", "成交额"}
if raw.empty or not required.issubset(raw.columns):  # 8. 先验证返回结构
    raise RuntimeError("空数据或字段发生变化，请核查接口")
print(raw.head())                                   # 9. 看真实返回，不预设结果
Path("work").mkdir(exist_ok=True)
raw.to_csv("work/pingan_raw_example.csv",            # 10. 保存原始返回
           index=False, encoding="utf-8-sig")

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block04_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
rename_map = {"日期": "trade_date", "开盘": "open", "最高": "high",
              "最低": "low", "收盘": "close", "成交量": "volume",
              "成交额": "amount"}                   # 1. 固定映射
df = raw.rename(columns=rename_map)[list(rename_map.values())].copy()
df["symbol"] = "601318"                             # 2. 接口按单股取数，补上代码
df["trade_date"] = pd.to_datetime(df["trade_date"], errors="raise")
for col in ["open", "high", "low", "close", "volume", "amount"]:
    df[col] = pd.to_numeric(df[col], errors="raise")  # 3. 明确数值列
df["volume"] = df["volume"] * 100                    # 4. 手 → 股
df = df.sort_values(["symbol", "trade_date"]).reset_index(drop=True)

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block05_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
from io import StringIO
import pandas as pd

text = """symbol,trade_date,open,high,low,close,volume,amount
SIM001,2024-01-03,10.0,10.5,9.9,10.4,120000,1236000
SIM001,2024-01-02,9.8,10.1,9.7,10.0,100000,990000
SIM002,2024-01-02,20.0,20.3,19.8,20.1,80000,1604000
"""                                                  # 1. 独立模拟小表
df = pd.read_csv(StringIO(text), dtype={"symbol": "string"})
df["trade_date"] = pd.to_datetime(df["trade_date"], errors="raise")
print(df.head())                                      # 2. 看值
print(df.dtypes)                                      # 3. 看类型
print(df.shape)                                       # 4. 应为 (3, 8)
print(df.isna().sum())                                 # 5. 每列缺失数
print(df.groupby("symbol")["trade_date"].agg(["min", "max", "count"]))
df = df.sort_values(["symbol", "trade_date"]).reset_index(drop=True)

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block06_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
key = ["symbol", "trade_date"]
value_cols = key + ["open", "high", "low", "close", "volume", "amount"]
exact = df.duplicated(subset=value_cols, keep="first") # 1. 完全相同的额外副本
exact_rejects = df.loc[exact].copy()                   # 2. 留下隔离证据
unique_rows = df.loc[~exact].copy()
conflict = unique_rows.duplicated(subset=key, keep=False)
conflict_rejects = unique_rows.loc[conflict].copy()     # 3. 冲突键的全部行
candidate = unique_rows.loc[~conflict].copy()
candidate = candidate.sort_values(key).reset_index(drop=True)

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block07_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
numeric = ["open", "high", "low", "close", "volume", "amount"]
for col in numeric:
    candidate[col] = pd.to_numeric(candidate[col], errors="coerce")
required_missing = candidate[key + numeric].isna().any(axis=1)
finite = candidate[numeric].apply(
    lambda col: col.map(lambda x: pd.notna(x) and float("-inf") < x < float("inf"))
).all(axis=1)
positive_price = (candidate[["open", "high", "low", "close"]] > 0).all(axis=1)
ohlc_ok = (candidate["high"] >= candidate[["open", "close", "low"]].max(axis=1)) & (
    candidate["low"] <= candidate[["open", "close"]].min(axis=1))
nonnegative = (candidate[["volume", "amount"]] >= 0).all(axis=1)
valid = ~required_missing & finite & positive_price & ohlc_ok & nonnegative
rejected = candidate.loc[~valid].copy()
clean = candidate.loc[valid].sort_values(key).reset_index(drop=True)

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block08_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
clean = clean.sort_values(["symbol", "trade_date"]).reset_index(drop=True)
g = clean.groupby("symbol", sort=False)              # 1. 每只股票一组
summary = g.agg(n_obs=("close", "count"),             # 2. 每组有效价格数
                first_date=("trade_date", "min"),
                last_date=("trade_date", "max"),
                total_volume=("volume", "sum"))
print(summary)

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block09_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
clean["prev_close"] = g["close"].shift(1)             # 1. 组内向后移动一行
clean["prev_date"] = g["trade_date"].shift(1)
clean["return_observed"] = clean["close"] / clean["prev_close"] - 1
print(clean[["symbol", "trade_date", "close", "prev_close", "return_observed"]])

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block10_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
clean["ma5"] = clean.groupby("symbol")["close"].transform(
    lambda s: s.rolling(window=5, min_periods=5).mean())
clean["ma20"] = clean.groupby("symbol")["close"].transform(
    lambda s: s.rolling(window=20, min_periods=20).mean())
clean["momentum_20obs"] = clean["close"] / clean.groupby("symbol")["close"].shift(20) - 1
# 在 t 日收盘后才能确认的 ma5，最早留到下一条观测作信号演示
clean["ma5_lag1"] = clean.groupby("symbol")["ma5"].shift(1)

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block11_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
from contextlib import closing                       # 1. 结束后关闭连接
from pathlib import Path
import sqlite3
import pandas as pd

db = Path("work/lecture-02-run/research_simulated.sqlite")
if not db.is_file():                                 # 2. 防止错路径创建空数据库
    raise FileNotFoundError("请先运行 lab.py，并核对输出目录")
# 3. 把本章查询放在三引号内
query = """
SELECT symbol, trade_date, close
FROM prices
ORDER BY symbol, trade_date
LIMIT 5;
"""
with closing(sqlite3.connect(db)) as con:             # 4. 打开已有实验库
    result = pd.read_sql_query(query, con)            # 5. 查询结果转成表格
    print(result.to_string(index=False))             # 6. 展示结果


# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block12_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
# 前一示例按原文关闭了连接；SQL 实操重新打开同一个实验库。
con = sqlite3.connect('work/lecture-02-run/research_simulated.sqlite')

# %%
_sql_source = '-- 01 股票说明表：每个代码最多对应一行\nCREATE TABLE IF NOT EXISTS securities (\n    symbol TEXT NOT NULL PRIMARY KEY,\n    name TEXT NOT NULL,\n    industry TEXT\n);\n\n-- 02 行情表：价格为正，数量非负，交易日必须有值\nCREATE TABLE IF NOT EXISTS prices (\n    symbol TEXT NOT NULL,\n    trade_date TEXT NOT NULL,\n    open REAL NOT NULL CHECK (open > 0),\n    high REAL NOT NULL CHECK (high > 0),\n    low REAL NOT NULL CHECK (low > 0),\n    close REAL NOT NULL CHECK (close > 0),\n    volume REAL NOT NULL CHECK (volume >= 0),\n    amount REAL NOT NULL CHECK (amount >= 0),\n    PRIMARY KEY (symbol, trade_date),\n    CHECK (low <= open AND low <= close),\n    CHECK (high >= open AND high >= close AND high >= low)\n);\n\n-- 03 跨股票按日期查询时可使用这个索引\nCREATE INDEX IF NOT EXISTS idx_prices_date ON prices(trade_date);'
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block13_sql_{len(sql_outputs):02d}.csv', index=False)
            sql_outputs.append({'block': 13, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))})
        _pending = ''
assert not _pending.strip()
con.commit()


# %%
_sql_source = "-- 01 只取本问题需要的列\nSELECT symbol, trade_date, close, volume\n-- 02 指定行情表\nFROM prices\n-- 03 先选择股票，再选择日期范围；BETWEEN 包含两个端点\nWHERE symbol = 'SIM001'\n  AND trade_date BETWEEN '2024-01-01' AND '2024-02-29'\n-- 04 显式排序，不依赖数据库碰巧返回的顺序\nORDER BY trade_date ASC;"
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block14_sql_{len(sql_outputs):02d}.csv', index=False)
            sql_outputs.append({'block': 14, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))})
        _pending = ''
assert not _pending.strip()
con.commit()


# %%
# 01 con 是已打开的 sqlite3 连接
sql = "SELECT trade_date, close FROM prices WHERE symbol = ? ORDER BY trade_date"
# 02 逗号让括号中的一个值构成单元素元组
rows = con.execute(sql, ("SIM001",)).fetchall()
# 03 只展示前五行，避免把全部结果挤满屏幕
print(rows[:5])

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block15_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
_sql_source = "-- 01 每只股票输出一行，给计算结果起一个清晰名字\nSELECT symbol,\n       COUNT(*) AS n_rows,\n       COUNT(amount) AS n_amount,\n       MIN(trade_date) AS first_date,\n       MAX(trade_date) AS last_date,\n       AVG(amount) AS avg_amount\n-- 02 WHERE 在分组之前筛选原始行\nFROM prices\nWHERE trade_date >= '2024-01-01'\n-- 03 按代码形成分组\nGROUP BY symbol\n-- 04 HAVING 在分组之后筛选统计结果\nHAVING COUNT(*) >= 20\n-- 05 稳定排序；平均成交额相同时用代码决定先后\nORDER BY avg_amount DESC, symbol ASC;"
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block16_sql_{len(sql_outputs):02d}.csv', index=False)
            sql_outputs.append({'block': 16, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))})
        _pending = ''
assert not _pending.strip()
con.commit()


# %%
_sql_source = "-- 01 p 和 s 是两张表的短别名，用来说明字段来自哪里\nSELECT p.symbol, p.trade_date, p.close,\n       s.name, s.industry\n-- 02 prices 放在左侧，它的行需要保留\nFROM prices AS p\n-- 03 按证券代码匹配右表，匹配不到时右侧字段为 NULL\nLEFT JOIN securities AS s ON p.symbol = s.symbol\n-- 04 这里只筛左表条件，不把缺失的右表记录排除\nWHERE p.trade_date >= '2024-01-01'\nORDER BY p.symbol, p.trade_date;"
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block17_sql_{len(sql_outputs):02d}.csv', index=False)
            sql_outputs.append({'block': 17, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))})
        _pending = ''
assert not _pending.strip()
con.commit()


# %%
_sql_source = '-- 01 右表代码唯一时，这个检查应返回零行\nSELECT symbol, COUNT(*) AS n\nFROM securities\nGROUP BY symbol\nHAVING COUNT(*) > 1;\n\n-- 02 量化统计连接后仍缺少说明的行情行数\nSELECT COUNT(*) AS unmatched_rows\nFROM prices AS p\nLEFT JOIN securities AS s ON p.symbol = s.symbol\nWHERE s.symbol IS NULL;'
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block18_sql_{len(sql_outputs):02d}.csv', index=False)
            sql_outputs.append({'block': 18, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))})
        _pending = ''
assert not _pending.strip()
con.commit()


# %%
_sql_source = "-- 01 CTE 是有名字的中间查询，先把上一条价格算出来\nWITH lagged AS (\n    SELECT symbol, trade_date, close,\n           LAG(close) OVER (\n               PARTITION BY symbol ORDER BY trade_date\n           ) AS prev_close\n    FROM prices\n)\n-- 02 在外层使用中间结果，明确处理第一条和零分母\nSELECT symbol, trade_date, close, prev_close,\n       CASE WHEN prev_close > 0\n            THEN 1.0 * close / prev_close - 1.0\n            ELSE NULL END AS price_return\nFROM lagged\n-- 03 日期筛选放在窗口计算之后，保留区间第一天的历史参照\nWHERE trade_date BETWEEN '2024-01-01' AND '2024-02-29'\nORDER BY symbol, trade_date;"
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block19_sql_{len(sql_outputs):02d}.csv', index=False)
            sql_outputs.append({'block': 19, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))})
        _pending = ''
assert not _pending.strip()
con.commit()


# %%
_sql_source = '-- 01 在每个股票分组内，按日期倒序编号\nWITH ranked AS (\n    SELECT symbol, trade_date, close,\n           ROW_NUMBER() OVER (\n               PARTITION BY symbol ORDER BY trade_date DESC\n           ) AS rn\n    FROM prices\n)\n-- 02 外层挑出每组编号为 1 的那一整行\nSELECT symbol, trade_date, close\nFROM ranked\nWHERE rn = 1\nORDER BY symbol;'
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block20_sql_{len(sql_outputs):02d}.csv', index=False)
            sql_outputs.append({'block': 20, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))})
        _pending = ''
assert not _pending.strip()
con.commit()


# %%
key = ["symbol", "trade_date"]
assert not clean.duplicated(key).any(), "主键重复"
assert clean[key].notna().all().all(), "键包含缺失"
assert clean.groupby("symbol")["trade_date"].apply(
    lambda s: s.is_monotonic_increasing).all(), "日期未排序"
first = clean.groupby("symbol").head(1)
assert first["prev_close"].isna().all(), "疑似跨股票滞后"
assert clean.groupby("symbol")["ma5"].apply(
    lambda s: s.iloc[:4].isna().all()).all(), "均线边界异常"

# %%
for _name in ('prices','raw','df','candidate','clean','summary','result','rejected','exact_rejects','conflict_rejects'):
    _value = globals().get(_name)
    if isinstance(_value, (pd.DataFrame, pd.Series)):
        _csv = _value.to_csv(index=True)
        _sha = hashlib.sha256(_csv.encode()).hexdigest()
        if _table_hashes.get(_name) != _sha:
            (TABLES / f'block22_{_name}.csv').write_text(_csv, encoding='utf8')
            _table_hashes[_name] = _sha
        if _name in ('prices','df','clean','summary','result'): display(_value.head())


# %%
_sql_source = '-- 01 保留全部行情；缺少说明的 name 为 NULL\nSELECT p.symbol, p.trade_date, p.close, s.name\nFROM prices AS p\nLEFT JOIN securities AS s ON p.symbol = s.symbol\nORDER BY p.symbol, p.trade_date;\n\n-- 02 去重后报告缺少说明的证券代码\nSELECT DISTINCT p.symbol\nFROM prices AS p\nLEFT JOIN securities AS s ON p.symbol = s.symbol\nWHERE s.symbol IS NULL\nORDER BY p.symbol;\n\n-- 03 这两个数字应相等，前提是右表代码唯一\nSELECT (SELECT COUNT(*) FROM prices) AS before_rows,\n       (SELECT COUNT(*) FROM prices AS p\n        LEFT JOIN securities AS s ON p.symbol = s.symbol) AS after_rows;'
_pending = ''
for _line in _sql_source.splitlines(True):
    _pending += _line
    if sqlite3.complete_statement(_pending):
        _cursor = con.execute(_pending)
        if _cursor.description:
            _table = pd.DataFrame(_cursor.fetchall(), columns=[v[0] for v in _cursor.description])
            display(_table)
            _table.to_csv(TABLES / f'block23_sql_{len(sql_outputs):02d}.csv', index=False)
            sql_outputs.append({'block': 23, 'query': _pending, 'rows': len(_table), 'values': json.loads(_table.to_json(orient='records', force_ascii=False))})
        _pending = ''
assert not _pending.strip()
con.commit()


# %%
(TABLES / 'sql_results.json').write_text(json.dumps(sql_outputs, ensure_ascii=False, indent=2), encoding='utf8')
con.close()