"""课件 Python 片段，部分片段依赖前文变量；完整独立实验见同目录实验脚本。"""

# %% HTML 代码块 1
import pandas as pd

# 同一模拟截面的教学输入；此处只演示Z-score与固定方向合成
sample = pd.DataFrame({
    "symbol": ["A", "B", "C", "D"],
    "mom20": [0.12, 0.04, -0.06, -0.10],
    "vol20": [0.02, 0.01, 0.06, 0.04],
    "turn20": [0.01, 0.02, 0.04, 0.03],
})
for name in ["mom20", "vol20", "turn20"]:
    s = sample[name]
    sample[name + "_z"] = (s - s.mean()) / s.std(ddof=0)
sample["score"] = (sample["mom20_z"] - sample["vol20_z"] - sample["turn20_z"]) / 3
print(sample[["symbol", "score"]].round(6))
# 仅为合成公式独立例子；完整实验还沿用第三讲MAD与有效样本检查

# %% HTML 代码块 2
import pandas as pd

scores = pd.DataFrame({"symbol": list("ABCDEFGHIJ"),
                       "score": [0.8, -0.1, 0.6, 0.4, 0.2, 0.9, -0.5, 0.1, 0.3, 0.6]})
ranked = scores.dropna(subset=["score"]).sort_values(
    ["score", "symbol"], ascending=[False, True], kind="stable")
chosen = ranked.head(3).copy()
chosen["target_weight"] = 1 / len(chosen)
print(chosen)
# 预先约定同分按symbol升序；选F、A、C，每只目标权重1/3

# %% HTML 代码块 3
initial_a, initial_b = 50.0, 50.0
value_a = initial_a * 1.10
value_b = initial_b * 1.00
equity = value_a + value_b
print(round(value_a / equity, 6), round(value_b / equity, 6))
# 0.52381、0.47619；没有再平衡就不是每天50%/50%

# %% HTML 代码块 4
import pandas as pd

# 纯手算模拟：期间开始前已经持有50%/50%，期间没有再交易
weights = pd.Series({"A": 0.5, "B": 0.5})
asset_returns = pd.Series({"A": 0.02, "B": -0.01})
gross = (weights * asset_returns).sum()
cost_fraction = 0.002  # 假设总成本占同一初始权益0.20%
net = gross - cost_fraction
print(f"gross={gross:.2%}, net={net:.2%}")
# gross=0.50%, net=0.30%

# %% HTML 代码块 5
import pandas as pd

net_returns = pd.Series([0.10, -0.10], dtype="float64")
nav = (1 + net_returns).cumprod()
peak = nav.cummax().clip(lower=1.0)  # 初始净值1也是候选高点
drawdown = nav / peak - 1
print(nav.round(6).tolist())        # [1.1, 0.99]
print(round(float(drawdown.min()), 6))  # -0.1
loss_first = pd.Series([0.9])
print((loss_first / loss_first.cummax().clip(lower=1.0) - 1).iloc[0])
# 首期直接跌到0.9，应记-10%回撤，不能被当成新起点而记0

# %% HTML 代码块 6
import math
import pandas as pd

def describe_daily_returns(values, rf_daily=0.0):
    r = pd.Series(values, dtype="float64")
    if r.empty or r.isna().any() or not r.map(math.isfinite).all() or (r <= -1).any():
        raise ValueError("需完整、有限且大于-100%的日收益")
    excess = r - rf_daily
    sd = r.std(ddof=1) if len(r) >= 2 else float("nan")
    excess_sd = excess.std(ddof=1) if len(r) >= 2 and excess.nunique() > 1 else float("nan")
    sharpe = math.sqrt(252) * excess.mean() / excess_sd if math.isfinite(excess_sd) and excess_sd > 0 else float("nan")
    terminal = float((1 + r).prod())
    return {"total_return": terminal - 1, "annual_return": terminal ** (252 / len(r)) - 1,
            "annual_vol": math.sqrt(252) * sd, "sharpe": sharpe}

print(describe_daily_returns([0.01, -0.005, 0.002, 0.0]))
print(describe_daily_returns([0.0, 0.0])["sharpe"])  # 常量序列：缺失，不是无限优秀

# %% HTML 代码块 7
shares_a, cash = 100, 1000.0
yesterday_close_a, today_open_a = 10.0, 11.0
yesterday_equity = cash + shares_a * yesterday_close_a
before_trade_equity = cash + shares_a * today_open_a
overnight_pnl = before_trade_equity - yesterday_equity
print(yesterday_equity, before_trade_equity, overnight_pnl)
# 2000、2100、100；这是旧持仓跨过隔夜的损益

# %% HTML 代码块 9
from backtest_lab import (
    build_inputs, make_schedule, build_signals, simulate, load_factor_module,
)

processed, market, calendar, provenance = build_inputs()  # 1. 因子与执行报价分开
factor_module, _ = load_factor_module()
universe = factor_module.UNIVERSE
schedule = make_schedule(calendar)                      # 2. 月末信号与次开盘
scores, targets = build_signals(processed, schedule, universe)
result = simulate(market, targets, calendar, universe, strategy="multi", scenario="base")
print(result["daily"][["trade_date", "nav", "cash"]].tail())
print(result["orders"]["status"].value_counts())         # 3. 同时查看未成交
print(result["metrics"])

# %% HTML 代码块 11
import math

weights = [0.5, 0.5]                                  # 1. 期间开始前生效
returns = [0.02, -0.01]
gross = sum(w * r for w, r in zip(weights, returns))   # 2. 加权毛收益
cost_ratio = 0.002                                    # 3. 已按期初资产折算
net = gross - cost_ratio
end_value = 1_000_000 * (1 + net)                      # 4. 期末资产
assert math.isclose(net, 0.003, abs_tol=1e-12)
print(f"毛收益 {gross:.2%}，净收益 {net:.2%}，资产 {end_value:.0f}元")

# %% HTML 代码块 12
import pandas as pd

nav = pd.Series([1.00, 1.10, 0.99], dtype="float64")   # 1. 保留初始时点
peak = nav.cummax()                                   # 2. 当时以前的最高值
drawdown = nav / peak - 1                             # 3. 各时点回撤
total_return = nav.iloc[-1] / nav.iloc[0] - 1
print(f"累计收益 {total_return:.2%}，最大回撤 {drawdown.min():.2%}")

first_loss = pd.Series([1.00, 0.90, 0.99])             # 4. 首期就下跌
assert abs((first_loss / first_loss.cummax() - 1).min() + 0.10) < 1e-12
# 预期：累计收益 -1.00%，最大回撤 -10.00%