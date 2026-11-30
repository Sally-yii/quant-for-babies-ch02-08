"""课件 Python 片段，部分片段依赖前文变量；完整独立实验见同目录实验脚本。"""

# %% HTML 代码块 1
# panel已按symbol、trade_date排序，并对齐同一完整交易日期网格
g = panel.groupby("symbol", sort=False)
panel["label_end_date"] = g["trade_date"].shift(-20)  # 1. 未来标签何时成熟
panel["future_return_20"] = g["adj_close"].transform(
    lambda s: (s.shift(-20) / s - 1).where(
        s.rolling(21, min_periods=1).count().shift(-20).eq(21)))

# %% HTML 代码块 2
import pandas as pd
from scipy.stats import spearmanr

sample = pd.DataFrame({
    "factor": [0.12, 0.04, -0.03, 0.08, 0.01],
    "future_return": [0.05, -0.01, -0.04, 0.07, 0.02],
})
pairs = sample.replace([float("inf"), float("-inf")], float("nan")).dropna()
if len(pairs) < 5 or pairs["factor"].nunique() < 2 or pairs["future_return"].nunique() < 2:
    ic = float("nan")
else:
    result = spearmanr(pairs["factor"], pairs["future_return"])
    ic = float(result.statistic)
print(round(ic, 6))  # 模拟案例约0.8；不是显著性或投资结论

# %% HTML 代码块 3
# panel是完整实操返回的标签表；所有因子共享同日配对样本
from scipy.stats import spearmanr
import pandas as pd

score_cols = ["mom20_score", "vol20_score", "turn20_score"]
rows = []
for date, group in panel.groupby("trade_date", sort=True):
    common = group[score_cols + ["future_return_20"]].replace(
        [float("inf"), float("-inf")], float("nan")).dropna()
    for score in score_cols:
        enough = len(common) >= 5
        varied = common[score].nunique() > 1 and common["future_return_20"].nunique() > 1
        ic = float(spearmanr(common[score], common["future_return_20"]).statistic) if enough and varied else float("nan")
        rows.append({"trade_date": date, "factor": score, "n": len(common), "rank_ic": ic})
ic_table = pd.DataFrame(rows)

# %% HTML 代码块 4
import pandas as pd
import math

def per_period_icir(values):
    x = pd.Series(values, dtype="float64").replace(
        [float("inf"), float("-inf")], float("nan")).dropna()
    if len(x) < 2 or x.nunique() <= 1:
        return float("nan")
    sd = x.std(ddof=1)
    return x.mean() / sd if math.isfinite(sd) and sd > 0 else float("nan")

print(per_period_icir([-0.10, 0.02, 0.04, 0.06, 0.18]))  # 约0.4
print(per_period_icir([0.04, 0.04, 0.04]))               # 缺失：无离散程度

# %% HTML 代码块 5
import math
import pandas as pd

def ic_stats(values):
    s = pd.Series(values, dtype="float64").replace(
        [float("inf"), float("-inf")], float("nan")).dropna()  # 1. 有效日期
    n = len(s)
    mean = s.mean() if n else float("nan")
    sd = s.std(ddof=1) if n >= 2 else float("nan")             # 2. 样本标准差
    if n >= 2 and s.nunique() <= 1:
        sd = 0.0                                             # 3. 常量显式处理
    ratio = mean / sd if n >= 2 and math.isfinite(sd) and sd > 0 else float("nan")
    return {"n": n, "mean_ic": mean, "sample_sd": sd, "icir": ratio}

a = pd.Series([-0.10, 0.02, 0.04, 0.06, 0.18])                 # 4. 五个模拟IC
b = 0.04 + 0.4 * (a - 0.04)                                  # 5. 保留均值、缩小偏差
print(pd.DataFrame({"A": ic_stats(a), "B": ic_stats(b)}).T.round(6))

# %% HTML 代码块 6
from itertools import permutations
import pandas as pd

sample = pd.DataFrame({
    "symbol": list("ABCDE"),
    "factor": [0.12, 0.04, -0.03, 0.08, 0.01],
    "future_return_20": [0.05, -0.01, -0.04, 0.07, 0.02],
})                                                           # 1. 明确模拟样本
rx = sample["factor"].rank(method="average")
ry = sample["future_return_20"].rank(method="average")           # 2. 排名
observed = rx.corr(ry)                                        # 3. 观察到的秩相关
null_values = [rx.corr(pd.Series(p, index=rx.index))
               for p in permutations(ry.tolist())]           # 4. 穷举120种配对
extreme = sum(abs(value) >= abs(observed) - 1e-12
              for value in null_values)                      # 5. 数值容差只防舍入
p_exact = extreme / len(null_values)                          # 6. 双侧绝对值定义
print(round(observed, 6), extreme, len(null_values), round(p_exact, 6))
# 预期：0.8、16、120、0.133333

# %% HTML 代码块 7
import pandas as pd

sample = pd.DataFrame({
    "symbol": [f"SIM{i:03d}" for i in range(1, 11)],
    "mom20_score": [-1.2, -0.9, -0.6, -0.3, -0.1, 0.1, 0.3, 0.6, 0.9, 1.2],
    "future_return_20": [-0.04, 0.01, -0.02, 0.02, 0.00, 0.03, 0.01, 0.04, 0.03, 0.05],
})                                                     # 1. 同日10只虚构股票
q = pd.qcut(sample["mom20_score"], q=5, labels=False, duplicates="drop")
if q.nunique() != 5:
    raise ValueError("实际不足五组，应记录原因而非随意拆并列")
sample["quintile"] = q + 1                             # 2. Q1低分，Q5高分
summary = sample.groupby("quintile").agg(
    mean_forward_return_20=("future_return_20", "mean"),
    n_stocks=("symbol", "count"))                       # 3. 均值同时报告人数
print(summary)

# %% HTML 代码块 8
import pandas as pd

dates = pd.bdate_range("2024-01-02", periods=80)               # 1. 模拟网格，非A股日历
grid = pd.DataFrame({"trade_date": dates, "position": range(80)})
grid["label_end_position"] = grid["position"] + 20            # 2. 未来20期间隔终点
grid["factor_warmup_ready"] = grid["position"] >= 20          # 3. 忽略额外缺口的最好情况
splits = {"develop": (0, 40), "validation": (40, 60), "test": (60, 80)}
for name, (start, end) in splits.items():                     # 4. 半开区间[start,end)
    belongs = grid["position"].ge(start) & grid["position"].lt(end)
    mature = belongs & grid["label_end_position"].lt(end)
    xy_ready = mature & grid["factor_warmup_ready"]
    print(name, "mature label dates:", int(mature.sum()),
          "warm factor + mature label dates:", int(xy_ready.sum()))
# 预期：develop 20/0；validation 0/0；test 0/0

# %% HTML 代码块 10
from evaluation_lab import (
    build_labelled_panel, calculate_daily_ic, summarize_ic,
    quintile_analysis, split_audit,
)

panel, calendar = build_labelled_panel()             # 1. 复用第三讲，再添加未来标签
ic = calculate_daily_ic(panel)                     # 2. 同日共同配对，分别计算三因子IC
summary = summarize_ic(ic)                         # 3. 每期ICIR，不假定独立
members, group_returns, group_mean, group_audit = quintile_analysis(panel)
split_rows, split_summary = split_audit(panel, calendar)  # 4. 检查标签成熟与跨界
print(summary)
print(group_audit["status"].value_counts())          # 5. 保留未能形成五组的原因
print(split_summary)

# %% HTML 代码块 12
import pandas as pd

sample = pd.DataFrame({"symbol": list("ABCDE"),
    "factor": [0.12, 0.04, -0.03, 0.08, 0.01],
    "future_return_20": [0.05, -0.01, -0.04, 0.07, 0.02]})
sample["factor_rank"] = sample["factor"].rank(method="average")
sample["return_rank"] = sample["future_return_20"].rank(method="average")
sample["d2"] = (sample["factor_rank"] - sample["return_rank"]) ** 2
n = len(sample)
rho = 1 - 6 * sample["d2"].sum() / (n * (n * n - 1))  # 本例没有并列
print(sample[["symbol", "factor_rank", "return_rank", "d2"]])
print("sum(d2) =", sample["d2"].sum(), "Rank IC =", rho)

# %% HTML 代码块 13
import pandas as pd

x = pd.Series([1., 1., 2., 3., 4.])
y = pd.Series([5., 4., 3., 2., 1.])
rx = x.rank(method="average")                       # 1. 前两个都取1.5
ry = y.rank(method="average")
correct = rx.corr(ry)                               # 2. 平均秩的Pearson相关
n = len(x)
invalid_shortcut = 1 - 6 * ((rx - ry) ** 2).sum() / (n * (n * n - 1))
print(rx.tolist())
print("correct =", round(correct, 6))
print("not applicable shortcut =", round(invalid_shortcut, 6))

# %% HTML 代码块 14
import math
import pandas as pd

def safe_icir(values):
    s = pd.Series(values, dtype="float64").replace(
        [float("inf"), float("-inf")], float("nan")).dropna()
    if len(s) < 2 or s.nunique() <= 1:             # 1. 信息不足或常量
        return float("nan")
    sd = s.std(ddof=1)                              # 2. 样本标准差
    return s.mean() / sd if math.isfinite(sd) and sd > 0 else float("nan")

a = pd.Series([-0.10, 0.02, 0.04, 0.06, 0.18])
print(round(a.mean(), 6), round(a.std(ddof=1), 6), round(safe_icir(a), 6))
print(pd.isna(safe_icir([0.04] * 6)))                # True：保留缺失

# %% HTML 代码块 15
import pandas as pd

groups = pd.DataFrame({"group": ["Q1", "Q2", "Q3", "Q4", "Q5"],
    "mean_future_return_20": [-0.01, 0.005, 0.002, 0.015, 0.007],
    "n": [2, 1, 1, 1, 2]})
spread = groups.loc[4, "mean_future_return_20"] - groups.loc[0, "mean_future_return_20"]
print(groups)
print("monotonic:", groups["mean_future_return_20"].is_monotonic_increasing)
print("Q5 minus Q1:", f"{spread:.2%}", "total stocks:", groups["n"].sum())