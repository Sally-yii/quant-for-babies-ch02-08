from IPython.display import display

# %% Original cell 3
# ========== 环境准备：导入库 + 回撤 / 仓位工具函数 ==========
import warnings                                   # 导入警告控制模块
warnings.filterwarnings('ignore')              # 隐藏次要警告，输出更干净

import statistics as stats                      # 标准库：均值、中位数等
import numpy as np                              # 数值计算
import pandas as pd                             # 表格数据处理
import matplotlib.pyplot as plt                 # 绘图
import akshare as ak                            # 国内金融数据接口（本章拉美股）

plt.rcParams['font.sans-serif'] = [              # 跨平台中文字体回退
    'PingFang SC', 'Microsoft YaHei', 'SimHei',
    'Noto Sans CJK SC', 'WenQuanYi Micro Hei', 'DejaVu Sans',
]
plt.rcParams['axes.unicode_minus'] = False      # 坐标轴负号正常显示

TRADING_DAYS = 252                              # 美股常用年化交易日数


def fetch_us_close(symbol: str, years: float = 3.0) -> pd.Series:
    """联网拉取美股前复权收盘价（AkShare → 新浪财经）。"""
    start = (
        pd.Timestamp.today()
        - pd.DateOffset(years=years, days=30)   # 多留缓冲，避免边界缺数据
    ).strftime('%Y-%m-%d')
    df = ak.stock_us_daily(symbol=symbol, adjust='qfq')  # 发起 HTTP 请求
    if df is None or df.empty:                   # 网络异常时主动报错
        raise RuntimeError(f'{symbol} 未返回数据，请检查网络或 akshare 版本')
    df['date'] = pd.to_datetime(df['date'])      # 字符串 → 日期
    close = (
        df.set_index('date')                     # 日期作索引
          .sort_index()                          # 时间升序
          ['close']                              # 只保留收盘价
          .loc[lambda s: s.index >= start]       # 截取样本区间
          .rename(symbol)                        # Series 命名 = 代码
    )
    return close


def buy_hold_equity(daily_returns: pd.Series) -> pd.Series:
    """买入持有：日收益连乘 → 净值曲线（起点 ≈ 1）。"""
    return (1 + daily_returns).cumprod()


def compute_drawdown(equity: pd.Series) -> pd.Series:
    """回撤序列 = 当前净值 / 历史最高净值 − 1（≤ 0）。"""
    running_peak = equity.cummax()               # 截至当日的历史最高净值
    return equity / running_peak - 1             # 相对高点的跌幅


def max_drawdown(equity: pd.Series) -> float:
    """最大回撤 = 回撤序列中的最小值（最深的那次坑）。"""
    return compute_drawdown(equity).min()


print('环境就绪 ✓')                               # 提示：环境加载完成

# %% Original cell 6
# ========== 下载 AAPL → 买入持有净值 → 最大回撤 ==========
TICKER       = 'AAPL'                            # 演示标的
PERIOD_YEARS = 3                                 # 回溯约 3 年

print(f'akshare 版本: {ak.__version__}')
print('接口: ak.stock_us_daily(symbol, adjust="qfq")  # 新浪财经 · 前复权')

prices  = fetch_us_close(TICKER, PERIOD_YEARS)   # 收盘价序列（DatetimeIndex）
returns = prices.pct_change().dropna()           # 简单日收益率 r_t = P_t/P_{t-1} − 1
equity  = buy_hold_equity(returns)               # 买入持有净值曲线

drawdown = compute_drawdown(equity)              # 逐日回撤序列（≤ 0）
max_dd   = max_drawdown(equity)                  # 整段样本最深回撤
worst_dt = drawdown.idxmin()                     # 回撤最深的那一天

print(f'\n样本区间：{prices.index[0].date()} → {prices.index[-1].date()}，共 {len(returns)} 个交易日')
print(f'{TICKER} 买入持有 · 最大回撤: {max_dd:.2%}')
print(f'回撤最深日期: {worst_dt.date()}')
print(f'末收（AkShare）: {prices.iloc[-1]:.2f}')


# %% Original cell 8
# ========== 净值 + 水下曲线（Underwater Plot）==========
running_peak = equity.cummax()                    # 历史最高净值（用于上图虚线）

PALETTE = dict(equity='#007AFF', underwater='#E82127')  # 统一配色

fig, (ax1, ax2) = plt.subplots(
    2, 1,                                       # 上下两个子图
    figsize=(12, 7),
    sharex=True,                                # 共用横轴（日期）
    gridspec_kw={'height_ratios': [2, 1]},      # 上图占 2/3 高度
)
fig.patch.set_facecolor('#FAFAFA')             # 画布浅灰底

ax1.set_facecolor('#FFFFFF')
ax1.plot(equity.index, equity, color=PALETTE['equity'], linewidth=1.6, label='买入持有净值')
ax1.plot(running_peak.index, running_peak, color='gray', linestyle='--', alpha=0.55, label='历史最高')
ax1.set_title(f'{TICKER} 买入持有净值 & 回撤（水下曲线 · AkShare）', fontsize=14)
ax1.set_ylabel('净值（起点=1）')
ax1.legend(loc='upper left')
ax1.grid(True, linestyle='--', alpha=0.35)

ax2.set_facecolor('#FFFFFF')
ax2.fill_between(drawdown.index, drawdown, 0, color=PALETTE['underwater'], alpha=0.45)
ax2.axhline(max_dd, color='#333333', linestyle=':', linewidth=1.2, label=f'最大回撤 {max_dd:.1%}')
ax2.set_ylabel('回撤')
ax2.set_xlabel('日期')
ax2.legend(loc='lower left')
ax2.grid(True, linestyle='--', alpha=0.35)

plt.tight_layout()                              # 自动调整边距
plt.show()                                      # 在 Notebook 中显示


# %% Original cell 10
# ========== 双均线策略：满仓 vs 半仓 ==========
MA_SHORT, MA_LONG = 5, 20                        # 短/长均线窗口（交易日）
HALF_SIZE         = 0.5                          # 半仓 = 50% 资金参与

df = pd.DataFrame({'Close': prices, 'Return': returns}).dropna()  # 对齐价格与收益
df['MA_S'] = df['Close'].rolling(MA_SHORT).mean()   # 短期均线
df['MA_L'] = df['Close'].rolling(MA_LONG).mean()    # 长期均线
df['Signal'] = (df['MA_S'] > df['MA_L']).astype(float)  # 1=多头, 0=空仓
df['StratRet'] = df['Signal'].shift(1) * df['Return']     # 次日按昨日信号交易（无未来函数）
df = df.dropna()                                 # 去掉 MA 暖机期的 NaN

df['Equity_100'] = buy_hold_equity(df['StratRet'])              # 满仓净值
df['Equity_50']  = buy_hold_equity(df['StratRet'] * HALF_SIZE) # 半仓：收益按仓位缩放
df['Equity_BH']  = buy_hold_equity(df['Return'])               # 买入持有对照

scenarios = [                                    # 统一遍历，避免重复代码
    ('双均线 · 满仓', 'Equity_100'),
    ('双均线 · 半仓', 'Equity_50'),
    ('买入持有',      'Equity_BH'),
]

print('最大回撤对比：')
for label, col in scenarios:
    dd = max_drawdown(df[col])                   # 复用上文工具函数
    print(f'  {label:12s}: {dd:.2%}')


# %% Original cell 12
# ========== 三条净值曲线：仓位如何改变命运 ==========
STYLE = {                                        # 线型 / 颜色 / 粗细
    'Equity_100': dict(color='#007AFF', lw=1.6, ls='-',  label='双均线 · 满仓'),
    'Equity_50':  dict(color='#34C759', lw=1.6, ls='-',  label='双均线 · 半仓'),
    'Equity_BH':  dict(color='#8E8E93', lw=1.3, ls='--', label='买入持有'),
}

fig, ax = plt.subplots(figsize=(12, 5))
fig.patch.set_facecolor('#FAFAFA')
ax.set_facecolor('#FFFFFF')

for col, kw in STYLE.items():                    # 同一循环画三条曲线
    ax.plot(df.index, df[col], **kw)

ax.set_title(f'{TICKER} 双均线（{MA_SHORT}/{MA_LONG}）· 仓位对比 · AkShare 行情', fontsize=14)
ax.set_ylabel('净值')
ax.set_xlabel('日期')
ax.legend(loc='upper left', framealpha=0.92)
ax.grid(True, linestyle='--', alpha=0.35)

plt.tight_layout()
plt.show()
