from IPython.display import display

# %% Original cell 4
# ========== 环境准备 ==========
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf

plt.rcParams['font.sans-serif'] = [              # 跨平台中文字体回退
    'PingFang SC', 'Microsoft YaHei', 'SimHei',
    'Noto Sans CJK SC', 'WenQuanYi Micro Hei', 'DejaVu Sans',
]
plt.rcParams['axes.unicode_minus'] = False

TRADING_DAYS = 252   # 美股一年大约 252 个交易日


def get_close(data, ticker=None):
    """兼容 yfinance 单标的 / 多标的返回格式"""
    close = data['Close']
    if isinstance(close, pd.DataFrame):
        return close[ticker] if ticker else close.squeeze()
    return close

print('环境就绪 ✓')

# %% Original cell 7
# ========== 5.1 两种路径，同一终点 ==========
days = ['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5']
x = np.arange(len(days))
stock_a = [100, 105, 110, 115, 120]
stock_b = [100, 80, 130, 70, 120]

path_table = pd.DataFrame({'股票A': stock_a, '股票B': stock_b}, index=days)
print('价格路径对照：')
display(path_table)

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(x, stock_a, 'o-', color='#007AFF', linewidth=2.5, markersize=9, label='股票 A · 平稳上涨')
ax.plot(x, stock_b, 's-', color='#E82127', linewidth=2.5, markersize=9, label='股票 B · 大起大落')
ax.axhline(120, color='gray', linestyle='--', alpha=0.5, label='终点都是 120')
ax.set_xticks(x)
ax.set_xticklabels(days)
ax.set_ylabel('价格')
ax.set_title('收益相同，路径不同：你更愿意持有哪一只？', fontsize=14)
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

ret_a = stock_a[-1] / stock_a[0] - 1
ret_b = stock_b[-1] / stock_b[0] - 1
print(f'股票 A 总涨幅: {ret_a:.0%}')
print(f'股票 B 总涨幅: {ret_b:.0%}')

# %% Original cell 11
# ========== 5.2 电梯 vs 过山车 ==========
fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)

axes[0].plot(x, stock_a, 'o-', color='#007AFF', linewidth=2.5, markersize=8)
axes[0].set_title('股票 A · 像坐电梯\n上涨平稳', fontsize=12)
axes[0].set_xticks(x)
axes[0].set_xticklabels(days, fontsize=9)
axes[0].grid(True, alpha=0.3)

axes[1].plot(x, stock_b, 's-', color='#E82127', linewidth=2.5, markersize=8)
peak = np.maximum.accumulate(stock_b)
axes[1].fill_between(x, stock_b, peak, alpha=0.35, color='#E82127', label='从高点回落')
axes[1].set_title('股票 B · 像坐过山车\n大起大落', fontsize=12)
axes[1].set_xticks(x)
axes[1].set_xticklabels(days, fontsize=9)
axes[1].legend(fontsize=9)
axes[1].grid(True, alpha=0.3)

for ax in axes:
    ax.set_ylabel('价格')

fig.suptitle('市场中的「不稳定程度」不同', fontsize=14, y=1.02)
plt.tight_layout()
plt.show()

# %% Original cell 14
# ========== 5.3 收益率曲线 + 直方图 ==========
TICKER = 'AAPL'
raw = yf.download(TICKER, period='1y', progress=False)
df = pd.DataFrame({'Close': get_close(raw, TICKER)})
df['return'] = df['Close'].pct_change()
df = df.dropna().copy()

df['cum_return'] = (1 + df['return']).cumprod() - 1

fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))

axes[0].plot(df.index, df['cum_return'] * 100, color='#007AFF', linewidth=1.5)
axes[0].axhline(0, color='gray', linestyle='--', linewidth=0.8)
axes[0].set_title(f'{TICKER} · 累计收益率曲线', fontsize=13)
axes[0].set_ylabel('累计收益率 (%)')
axes[0].grid(True, alpha=0.3)

axes[1].hist(df['return'] * 100, bins=30, color='#007AFF', alpha=0.75, edgecolor='white')
axes[1].axvline(0, color='black', linestyle='--', linewidth=0.8)
axes[1].set_title(f'{TICKER} · 日收益率直方图', fontsize=13)
axes[1].set_xlabel('日收益率 (%)')
axes[1].set_ylabel('天数')

fig.suptitle('用收益率观察波动：直方图越「散」，日常越颠', fontsize=14, y=1.02)
plt.tight_layout()
plt.show()

print(f'样本: {len(df)} 个交易日')
print(f'累计收益: {df["cum_return"].iloc[-1]:.2%}')

# %% Original cell 18
# ========== 5.4 标准差 ≈ 波动率 ==========
def step_returns(prices):
    return pd.Series(prices).pct_change().dropna()

r_a = step_returns(stock_a)
r_b = step_returns(stock_b)
vol_a = float(r_a.std())
vol_b = float(r_b.std())

print('── 玩具案例（5.1）──')
print(f'股票 A 日波动率(标准差): {vol_a:.2%}')
print(f'股票 B 日波动率(标准差): {vol_b:.2%}')
print(f'B 约为 A 的 {vol_b / vol_a:.0f} 倍\n')

daily_vol = float(df['return'].std())
print('── AAPL 真实数据 ──')
print(f'日波动率(标准差): {daily_vol:.4%}')
print(f'粗略直觉: 典型单日涨跌幅度大约在 ±{daily_vol:.2%} 附近')

# %% Original cell 22
# ========== 5.5 三票波动率 PK ==========
TICKERS = ['AAPL', 'TSLA', 'NVDA']
NAMES = {'AAPL': '苹果', 'TSLA': '特斯拉', 'NVDA': '英伟达'}
COLORS = ['#007AFF', '#E82127', '#76B900']

multi_raw = yf.download(TICKERS, period='2y', progress=False)
multi_close = multi_raw['Close']
multi_rets = multi_close.pct_change().dropna()

records = []
ann_vols = []
for t in TICKERS:
    r = multi_rets[t]
    dvol = float(r.std())
    avol = dvol * np.sqrt(TRADING_DAYS)
    aret = float((1 + r.mean()) ** TRADING_DAYS - 1)
    ann_vols.append(avol)
    records.append({
        '名称': NAMES[t],
        '日波动率': f'{dvol:.2%}',
        '年化波动率': f'{avol:.2%}',
        '年化收益(约)': f'{aret:.2%}',
    })

vol_table = pd.DataFrame(records, index=TICKERS)
print('波动率对比表：')
display(vol_table)

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar([NAMES[t] for t in TICKERS], [v * 100 for v in ann_vols],
              color=COLORS, edgecolor='white', linewidth=1.2)
ax.set_ylabel('年化波动率 (%)')
ax.set_title('谁最稳？谁最刺激？· 年化波动率柱状图', fontsize=14)
ax.grid(True, axis='y', alpha=0.3)
for bar, v in zip(bars, ann_vols):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
            f'{v:.1%}', ha='center', fontsize=11)
plt.tight_layout()
plt.show()

rank = sorted(zip(TICKERS, ann_vols), key=lambda x: x[1])
print(f"最稳: {NAMES[rank[0][0]]} ({rank[0][1]:.1%})")
print(f"最刺激: {NAMES[rank[-1][0]]} ({rank[-1][1]:.1%})")

# %% Original cell 26
# ========== 5.6 同收益、不同波动：净值路径模拟 ==========
rng = np.random.default_rng(42)
n = TRADING_DAYS
target_annual = 0.20
daily_mu = (1 + target_annual) ** (1 / n) - 1   # 换算成「日均」目标收益

vol_a, vol_b = 0.10, 0.60
sigma_a = vol_a / np.sqrt(n)
sigma_b = vol_b / np.sqrt(n)

rets_a = rng.normal(daily_mu, sigma_a, n)
rets_b = rng.normal(daily_mu, sigma_b, n)

nav_a = np.cumprod(1 + rets_a)
nav_b = np.cumprod(1 + rets_b)

def max_drawdown(nav):
    peak = np.maximum.accumulate(nav)
    return float((nav / peak - 1).min())

fig, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=True,
                         gridspec_kw={'height_ratios': [2, 1]})

axes[0].plot(nav_a, color='#007AFF', linewidth=1.5, label=f'投资者 A · 波动率 {vol_a:.0%}')
axes[0].plot(nav_b, color='#E82127', linewidth=1.5, label=f'投资者 B · 波动率 {vol_b:.0%}')
axes[0].axhline(1.20, color='gray', linestyle='--', alpha=0.6, label='目标 +20% 参考线')
axes[0].set_ylabel('净值（起点=1）')
axes[0].set_title('同样追求 ~20% 收益：持有过程天差地别', fontsize=14)
axes[0].legend()
axes[0].grid(True, alpha=0.3)

dd_a = nav_a / np.maximum.accumulate(nav_a) - 1
dd_b = nav_b / np.maximum.accumulate(nav_b) - 1
axes[1].fill_between(range(n), dd_a, 0, alpha=0.4, color='#007AFF', label='A 回撤')
axes[1].fill_between(range(n), dd_b, 0, alpha=0.4, color='#E82127', label='B 回撤')
axes[1].set_ylabel('回撤')
axes[1].set_xlabel('交易日')
axes[1].legend(fontsize=9)
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

print(f"投资者 A  最终净值: {nav_a[-1]:.2f}  |  最大回撤: {max_drawdown(nav_a):.1%}")
print(f"投资者 B  最终净值: {nav_b[-1]:.2f}  |  最大回撤: {max_drawdown(nav_b):.1%}")
print('\n👉 想一想：B 的中途回撤，你会不会在某个低点「受不了」而卖出？')

# %% Original cell 30
# ========== 5.7 小实验：10 个点风险-收益散点 ==========
EXP_TICKERS = ['KO', 'JPM', 'AAPL', 'MSFT', 'META', 'NVDA', 'TSLA', 'COIN']
EXP_NAMES = {
    'KO': '可口可乐', 'JPM': '摩根大通', 'AAPL': '苹果', 'MSFT': '微软',
    'META': 'Meta', 'NVDA': '英伟达', 'TSLA': '特斯拉', 'COIN': 'Coinbase',
}
EXP_COLORS = ['#8B4513', '#003366', '#007AFF', '#00A4EF', '#0668E1', '#76B900', '#E82127', '#1652F0']

def annual_stats(series):
    s = series.dropna()
    return {
        'ret': float((1 + s.mean()) ** TRADING_DAYS - 1),
        'vol': float(s.std() * np.sqrt(TRADING_DAYS)),
    }

exp_raw = yf.download(EXP_TICKERS, period='2y', progress=False)['Close']
exp_rets = exp_raw.pct_change().dropna()

fig, ax = plt.subplots(figsize=(10, 7))

for t, c in zip(EXP_TICKERS, EXP_COLORS):
    st = annual_stats(exp_rets[t])
    ax.scatter(st['vol'], st['ret'], s=130, color=c, edgecolors='white', linewidth=1.2, zorder=3)
    ax.annotate(EXP_NAMES[t], (st['vol'], st['ret']),
                xytext=(6, 5), textcoords='offset points', fontsize=9)

ax.scatter(0.50, 0.40, s=200, facecolors='none', edgecolors='#333', linewidths=2,
           linestyle='--', label='选项 A · 40% / 50%', zorder=2)
ax.scatter(0.10, 0.20, s=200, facecolors='none', edgecolors='#333', linewidths=2,
           linestyle='--', label='选项 B · 20% / 10%', zorder=2)

ax.set_xlabel('年化波动率 →  风险 / 持有体验')
ax.set_ylabel('年化收益率 →  预期回报')
ax.set_title('5 年不能卖：10 个点，你会选哪个？', fontsize=14)
ax.legend(loc='upper left', fontsize=8, ncol=2)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

print('── 10 个点一览（近 2 年历史）──')
rows = []
for t in EXP_TICKERS:
    st = annual_stats(exp_rets[t])
    rows.append({'名称': EXP_NAMES[t], '年化收益': f"{st['ret']:.1%}", '年化波动': f"{st['vol']:.1%}"})
rows.append({'名称': '选项 A（虚构）', '年化收益': '40.0%', '年化波动': '50.0%'})
rows.append({'名称': '选项 B（虚构）', '年化收益': '20.0%', '年化波动': '10.0%'})
display(pd.DataFrame(rows))

# %% Original cell 32
# ========== 写下你的选择 ==========
my_choice = 'B'   # 改成 'A' 或 'B'
my_reason = '在这里写 1～2 句话：例如「5 年不能卖，我受不了 A 的回撤，宁可少赚」'

print(f'我的选择: {my_choice}')
print(f'理由: {my_reason}')

# %% Original cell 34
# ========== 5.8 挑战 Starter 代码 ==========
# ── Lv.1：换一只股票 ──
lv1_ticker = 'AMD'
lv1_raw = yf.download(lv1_ticker, period='1y', progress=False)
lv1_ret = get_close(lv1_raw, lv1_ticker).pct_change().dropna()
lv1_ann_vol = float(lv1_ret.std() * np.sqrt(TRADING_DAYS))
print(f'[Lv.1] {lv1_ticker} 年化波动率: {lv1_ann_vol:.2%}')

# ── Lv.2：加入 MSFT ──
lv2_tickers = ['AAPL', 'TSLA', 'NVDA', 'MSFT']
lv2_raw = yf.download(lv2_tickers, period='1y', progress=False)['Close']
lv2_rets = lv2_raw.pct_change().dropna()
lv2_vols = lv2_rets.std() * np.sqrt(TRADING_DAYS)
print('\n[Lv.2] 含 MSFT 的年化波动率：')
print(lv2_vols.sort_values(ascending=False).map(lambda x: f'{float(x):.2%}'))

# ── Lv.3：收益率分布图（以 MSFT 为例）──
fig, ax = plt.subplots(figsize=(7, 4))
ax.hist(lv2_rets['MSFT'] * 100, bins=30, color='#00A4EF', alpha=0.75, edgecolor='white')
ax.axvline(0, color='black', linestyle='--', linewidth=0.8)
ax.set_title('[Lv.3] MSFT 日收益率分布', fontsize=13)
ax.set_xlabel('日收益率 (%)')
ax.set_ylabel('天数')
plt.tight_layout()
plt.show()

# ── Lv.4：近 1 年波动率最高的股票 ──
candidates = ['AAPL', 'TSLA', 'NVDA', 'MSFT', 'AMD', 'META', 'NFLX', 'COIN']
cand_raw = yf.download(candidates, period='1y', progress=False)['Close']
cand_vols = cand_raw.pct_change().dropna().std() * np.sqrt(TRADING_DAYS)
cand_vols = cand_vols.sort_values(ascending=False)
print('\n[Lv.4] 近 1 年年化波动率排名：')
for t, v in cand_vols.items():
    print(f'  {t}: {float(v):.2%}')
print(f'\n🏆 波动率最高: {cand_vols.index[0]} ({float(cand_vols.iloc[0]):.2%})')