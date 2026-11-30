"""课件 Python 片段，部分片段依赖前文变量；完整独立实验见同目录实验脚本。"""

# %% HTML 代码块 1
import pandas as pd

panel = pd.DataFrame({
    "symbol": ["SIM001", "SIM001", "SIM002", "SIM002"],
    "trade_date": pd.to_datetime(["2024-01-02", "2024-01-03"] * 2),
    "adj_close": [10.0, 10.5, 20.0, 19.8],
})
panel = panel.sort_values(["symbol", "trade_date"]).reset_index(drop=True)
panel["ret_1d"] = panel.groupby("symbol")["adj_close"].pct_change(fill_method=None)
wide = panel.pivot(index="trade_date", columns="symbol", values="adj_close")
print(panel)
print(wide)

# %% HTML 代码块 2
g = panel.groupby("symbol", sort=False)
panel["mom20"] = g["adj_close"].transform(
    lambda s: (s / s.shift(20) - 1).where(
        s.rolling(21, min_periods=1).count().eq(21)))

# %% HTML 代码块 3
import pandas as pd

r = pd.Series([0.01, -0.01, 0.02, -0.02])
print(f"样本标准差：{r.std(ddof=1):.6%}")
print(f"总体标准差：{r.std(ddof=0):.6%}")

# %% HTML 代码块 4
panel["ret_1d"] = panel.groupby("symbol")["adj_close"].pct_change(fill_method=None)
panel["vol20"] = panel.groupby("symbol")["ret_1d"].transform(
    lambda s: s.rolling(20, min_periods=20).std(ddof=1))

# %% HTML 代码块 5
import pandas as pd

turn = pd.Series([0.01] * 10 + [0.03] * 10)
turn20 = turn.rolling(20, min_periods=20).mean()
print(f"最后一个20日平均换手率：{turn20.iloc[-1]:.2%}")
# 正式长表上按股票独立计算：
# panel["turn20"] = panel.groupby("symbol")["turnover_rate"].transform(
#     lambda s: s.rolling(20, min_periods=20).mean())

# %% HTML 代码块 6
# 已确认calendar是本次样本应覆盖的交易日期；示例不能用自然日代替
symbols = panel["symbol"].drop_duplicates().sort_values()
grid = pd.MultiIndex.from_product([symbols, calendar], names=["symbol", "trade_date"])
panel = panel.set_index(["symbol", "trade_date"]).reindex(grid).reset_index()
panel = panel.sort_values(["symbol", "trade_date"]).reset_index(drop=True)

# %% HTML 代码块 7
import pandas as pd

sample = pd.DataFrame({
    "symbol": [f"SIM{i:03d}" for i in range(1, 7)],
    "trade_date": pd.Timestamp("2024-03-01"),
    "mom20": [0.10, 0.04, -0.02, 0.08, 0.01, float("inf")],
    "vol20": [0.02, 0.01, 0.03, 0.025, 0.018, 0.02],
    "turn20": [0.03, 0.02, 0.01, 0.04, 0.025, 0.03],
})                                                     # 1. 六只虚构股票
cols = ["mom20", "vol20", "turn20"]
sample[cols] = sample[cols].replace(
    [float("inf"), float("-inf")], float("nan"))          # 2. 非有限值转为不可用
sample["common_valid"] = sample[cols].notna().all(axis=1)
sample["common_valid"] &= (sample["vol20"] >= 0) & (sample["turn20"] >= 0)
sample["n_common"] = sample.groupby("trade_date")[
    "common_valid"].transform("sum")                    # 3. 同日共同有效股票数
print(sample[["symbol", "common_valid", "n_common"]])

# %% HTML 代码块 8
import pandas as pd

x = pd.Series([1.0, 2.0, 2.0, 3.0, 100.0])  # 1. 模拟因子点，不是实证收益
median = x.median()                        # 2. 中位数为2
mad = (x - median).abs().median()           # 3. 绝对偏差的中位数为1
if mad == 0:
    clipped = x.copy()                     # 4. 零MAD：保留并另记标志
else:
    clipped = x.clip(median - 3 * mad,
                     median + 3 * mad)     # 5. 低于下界/高于上界的值压到边界
print(median, mad, clipped.tolist())        # 预期：2.0 1.0 [1, 2, 2, 3, 5]

# %% HTML 代码块 9
import pandas as pd

def cross_section_z(x, min_n=5):
    x = x.replace([float("inf"), float("-inf")], float("nan"))
    valid = x.dropna()                              # 1. 有效值样本
    if len(valid) < min_n:
        return pd.Series(float("nan"), index=x.index)
    sd = valid.std(ddof=0)                          # 2. 当日总体标准差
    if valid.nunique() <= 1 or sd == 0:
        return pd.Series(float("nan"), index=x.index)
    return (x - valid.mean()) / sd                  # 3. 保留原索引与原有缺失

clipped = pd.Series([1.0, 2.0, 2.0, 3.0, 5.0])      # 4. 上一节模拟裁剪结果
z = cross_section_z(clipped)
print(z.round(6).tolist())
print(round(z.mean(), 10), round(z.std(ddof=0), 10)) # 预期：0.0、1.0

# %% HTML 代码块 10
import pandas as pd

z = pd.DataFrame({"mom20": [1.0, -1.0],
                  "vol20": [-1.0, 1.0],
                  "turn20": [0.5, -0.5]},
                 index=["SIM001", "SIM002"])        # 1. 模拟标准化结果
directions = pd.Series({"mom20": 1, "vol20": -1,
                        "turn20": -1})             # 2. 预先声明，不从未来挑选
oriented = z.mul(directions, axis="columns")         # 3. 按列名对齐方向
print(oriented)

# %% HTML 代码块 11
import pandas as pd

cross = pd.DataFrame({
    "mom20": [0.10, 0.04, -0.02, 0.08, 0.01, 0.06],
    "vol20": [0.020, 0.010, 0.030, 0.025, 0.018, 0.022],
    "turn20": [0.030, 0.020, 0.010, 0.040, 0.025, 0.028],
}, index=[f"SIM{i:03d}" for i in range(1, 7)])       # 1. 同日六只虚构股票
common = cross.dropna(how="any")                    # 2. 同一共同样本
matrix = common.corr(method="pearson", min_periods=5)
print("n_common =", len(common))                    # 3. 报告实际股票数
print(matrix.round(4))

# %% HTML 代码块 14
from factor_lab import make_teaching_data, compute_factors, preprocess_factors

raw, calendar = make_teaching_data()                         # 1. 固定模拟输入与日历
universe = sorted(raw["symbol"].unique().tolist())             # 2. 已声明的模拟股票池
factors = compute_factors(raw, calendar, universe)            # 3. 补网格并构建原始因子
processed, audit = preprocess_factors(                       # 4. 逐日共同样本预处理
    factors, min_n=5, mad_k=3.0,
    directions={"mom20": 1, "vol20": -1, "turn20": -1})
latest = processed["trade_date"].max()
cols = ["symbol", "mom20", "vol20", "turn20", "mom20_z", "vol20_z", "turn20_z"]
print(processed.loc[processed["trade_date"].eq(latest), cols].round(6))
print(audit.loc[audit["trade_date"].eq(latest)])                # 5. 查看边界与状态

# %% HTML 代码块 16
import pandas as pd

p = pd.Series([10.0 + i * 0.05 for i in range(21)]) # 1. 21个连续模拟价格
mom = p / p.shift(20) - 1                          # 2. 当前与20期前比较
valid = p.rolling(21, min_periods=21).count().eq(21)
mom = mom.where(valid)                            # 3. 完整性作为单独条件
print(round(mom.iloc[-1], 6))                      # 0.1，即10%
p.iloc[8] = float("nan")
print(p.rolling(21, min_periods=21).count().iloc[-1] == 21) # False

# %% HTML 代码块 17
import pandas as pd

r = pd.Series([-0.01, 0.0, 0.01])       # 1. 收益用小数
turn = pd.Series([0.01, 0.02, 0.03])    # 2. 换手率同样用小数
print(r.std(ddof=1))                   # 3. 0.01，即1%的日收益标准差
print(r.std(ddof=0))                   # 约0.008164966，不是同一估计口径
print(turn.mean())                     # 4. 0.02，即平均换手率2%

# %% HTML 代码块 18
import pandas as pd

x = pd.Series([1.0, 2.0, 2.0, 3.0, 100.0])
m = x.median()
mad = (x - m).abs().median()
c = x.copy() if mad == 0 else x.clip(m - 3 * mad, m + 3 * mad)
sd = c.std(ddof=0)
z = (c - c.mean()) / sd if sd > 0 else c * float("nan")
print("median, MAD:", m, mad)       # 2与1
print("clipped:", c.tolist())      # [1, 2, 2, 3, 5]
print("mean, sd:", z.mean(), z.std(ddof=0)) # 浮点容差内为0与1