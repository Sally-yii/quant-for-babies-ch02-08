"""Render formula explanations as Markdown cells before original code."""

RULES={
(2,9):[
('r = (p_today', 'r = (P_today - P_yesterday) / P_yesterday。', '分母用昨天价格：100 涨到 110，r=0.10，也就是 10%。')],
(2,11):[
("df['日收益率'] =", 'r_t = P_t / P_(t-1) - 1，P_t 是第 t 天收盘价。', 'pct_change() 对整列逐日计算；首行没有昨天价格，所以是 NaN。')],
(2,13):[
("print(f'日收益率标准差:", 's = sqrt(sum((r_i - mean_r)**2) / (n-1))。', 'n 是收益样本数；pandas.std() 默认用样本标准差，数值越大表示收益更分散。')],
(2,14):[
('cum_return =', '累计收益 R_T = product(1+r_t) - 1。', '逐日收益要连乘：先涨 10% 再跌 10%，1.1*0.9-1=-1%，并非 0%。')],
(2,16):[
('vol = pd.Series', '每只股票分别计算 s = std(日收益率)。', '比较相对涨跌的波动，而不是直接比较不同价格水平的标准差。')],
(3,5):[
('ret_up =', 'r_t ~ Normal(mu, sigma**2)。', 'normal(mu, sigma, n) 的第二个参数是标准差 sigma；这里只模拟收益率。'),
('price = 100 *', 'P_t = P_0 * product(1+r_i)，这里 P_0=100。', 'cumprod() 累乘每天的增长因子，得到一条模拟价格路径。')],
(3,7):[
("demo['MA20'] =", 'MA_k(t) = (P_t + P_(t-1) + ... + P_(t-k+1)) / k。', 'rolling(20).mean() 用最近20个价格；前19行没有完整窗口。')],
(3,9):[
("df['MA5'] =", 'MA_k(t) = 最近 k 个收盘价之和 / k。', '这里 k 分别取5和20；短均线反应更快，长均线通常更平滑。')],
(3,11):[
("df['MA5'] =", 'MA5 = 最近5个收盘价的平均；MA20 = 最近20个收盘价的平均。', '与上面的美股分支公式相同，这里输入的是 A 股行情。')],
(3,14):[
("df['cross'] =", 'cross_t = sign(MA5_t-MA20_t) - sign(MA5_(t-1)-MA20_(t-1))。', '由负转正对应上穿，由正转负对应下穿；恰好相等时还会出现经过0的变化。')],
(3,17):[
("df['signal'] =", 'signal_t = 1(MA5_t > MA20_t)。', '1(condition) 是指示函数：条件成立取1，否则取0；它表示当日形成的持有信号。')],
(4,6):[
("df['MA5'] =", 'MA_k(t) = 最近 k 个收盘价之和 / k。', 'MA5 和 MA20 的比较生成当日信号，窗口未满时均线为 NaN。'),
("df['position'] =", 'position_t = signal_(t-1)。', 'shift(1) 将信号后移一行，避免用当天收盘后的信息获取当天全天收益。'),
("df['position_change'] =", '仓位变化 delta_t = position_t - position_(t-1)。', '从0到1为买入，从1到0为卖出，差值为0表示不调整。')],
(4,9):[
("df['ret'] =", 'r_t = P_t / P_(t-1) - 1。', '第一行填0是初始化约定，不代表额外观测到一个零收益交易日。'),
("df['strategy_ret'] =", 'r_strategy,t = position_t * r_t。', '仓位为0时不承担股票涨跌，为1时承担全部；原例不计成本和现金利息。'),
("df['nav_strategy'] =", 'NAV_T = product(1+r_strategy,t)，初始资金归一化为1。', '持有和大盘净值也用同样的连乘方式；累计收益为末净值减1。')],
(4,14):[
('pnl =', '单笔收益 = 卖出价 / 买入价 - 1。', '这里按调仓日收盘价统计单笔收益，成交边界与逐日净值记账并不完全一致。'),
('win_rate =', '胜率 = 盈利的完整交易回合数 / 全部完整交易回合数。', '尚未平仓的交易不计入；胜率只看次数，不反映每次盈亏的大小。')],
(4,16):[
('drawdown =', 'DD_t = NAV_t / max(NAV_0,...,NAV_t) - 1；MDD = min(DD_t)。', '净值由峰值1跌到0.8时回撤为-20%；最大回撤取整段最深的跌幅。')],
(5,14):[
("df['return'] =", 'r_t = P_t / P_(t-1) - 1；累计收益 = product(1+r_t)-1。', '同一套日收益既用于统计分布，也用于连乘累计收益。')],
(5,18):[
('vol_a =', '日波动率 s = sqrt(sum((r_i - mean_r)**2)/(n-1))。', 'std() 衡量日收益围绕均值的分散程度；上涨和下跌都会增加波动。')],
(5,22):[
('avol =', 'sigma_annual = sigma_daily * sqrt(N)，这里 N=252。', '这是日收益近似不相关时的年化换算；年化波动并不是日波动乘252。'),
('aret =', 'R_annual,approx = (1+mean(r_daily))**252 - 1。', '这是日均值的复利外推，不等于该段历史实际的复合年增长率 CAGR。')],
(5,26):[
('daily_mu =', 'mu_daily = (1+R_target)**(1/N)-1。', '将目标增长率换算为模拟用的日均值；某一条随机路径不保证实现目标收益。'),
('sigma_a =', 'sigma_daily = sigma_annual / sqrt(N)。', '将设定的年化波动换算成随机收益的日标准差。'),
('nav_a =', 'NAV_t = product(1+r_i)。', 'A、B 使用不同波动的随机收益，因此中途回撤和最终净值都可能不同。'),
('return float((nav / peak', 'MDD = min_t(NAV_t / 历史最高净值_t - 1)。', '这是整个区间最深的累计回落，不是最大单日跌幅。')],
(5,30):[
('return {', '收益近似值=(1+mean(r))**252-1；年化波动=std(r)*sqrt(252)。', '散点图把每个标的的这两个统计量分别放到纵轴与横轴。')],
(6,3):[
('return (1 + mean_daily)', 'R_ann,approx = (1+mean_daily)**252 - 1。', 'mean_daily 是日收益算术均值；历史 CAGR 应由整段连乘收益和样本长度换算。'),
('return daily_std *', 'sigma_ann = std(r_daily)*sqrt(252)。', 'std() 默认按 n-1 计算样本标准差；平方根年化依赖日收益近似不相关等条件。'),
('return excess / ann_vol', 'Sharpe_approx = (R_ann - R_f) / sigma_ann。', 'R_f 是年无风险利率；本函数沿用原章近似算法，分母是年化波动。'),
('beta_numpy =', 'beta = Cov(r_stock, r_market) / Var(r_market)。', 'cov[0,1] 是股与市场的协方差，cov[1,1] 是市场方差；beta 衡量线性敏感度。')],
(6,11):[
("print(f'标准差:", '总体标准差 = sqrt(sum((r_i-mean_r)**2)/n)。', 'pstdev() 的分母是 n，与 pandas.std() 默认采用的 n-1 略有区别。')],
(7,3):[
('return (1 + daily_returns)', 'NAV_t = product(1+r_i)，初始资金归一化为1。', 'cumprod() 将每天的涨跌逐日复合成净值。'),
('return equity / running_peak', 'DD_t = NAV_t / running_peak_t - 1。', 'running_peak_t 是截至当天的最高净值；DD<=0，越负表示离峰值越远。'),
('return compute_drawdown(equity).min()', 'MDD = min(DD_t)。', '取回撤序列的最小值；例如 -0.25 表示曾从此前高点回落25%。')],
(7,10):[
("df['MA_S'] =", 'MA_k(t) = 最近 k 个收盘价之和 / k。', 'MA_SHORT、MA_LONG 分别控制短均线和长均线的窗口。'),
("df['StratRet'] =", 'r_strategy,t = signal_(t-1) * r_t。', '先把信号滞后一日，再乘当天股票收益；未持有时股票收益贡献为0。'),
("df['Equity_50']", 'r_half,t = 0.5*r_strategy,t；NAV_half = product(1+r_half,t)。', '半仓先缩放每日收益再连乘，因此累计收益和回撤通常不恰好减半。')],
(8,3):[
('return daily_std *', 'sigma_ann = std(r_daily)*sqrt(252)。', '将同一组交易日上的日收益波动换算成年化波动。'),
('return subset.mean(axis=1)', 'r_portfolio,t = sum(w_i*r_i,t)；等权时 w_i=1/m。', 'axis=1 对同一天的 m 个标的求平均；每日保持同权重相当于每日再平衡。'),
('return growth.cumprod()', 'NAV_t = product(1+r_portfolio,i)。', '先得到组合每日收益，再连乘成净值；不能直接把成分股累计收益逐日相加。')],
(8,8):[
('corr =', 'rho(i,j) = Cov(r_i,r_j) / (std(r_i)*std(r_j))。', '相关系数位于[-1,1]；正值倾向同向变化，负值倾向反向变化，0表示无线性相关。')],
(8,14):[
("comparison['等权组合']", 'sigma_portfolio**2 = w.T @ CovMatrix @ w。', 'CovMatrix 是成分股日收益协方差矩阵；同样本、非负权重下，组合波动不超过单票波动的加权平均。')],
}

def strip_formula_notes(source):
    return ''.join(line for line in source.splitlines(keepends=True) if not line.lstrip().startswith(('# [公式] ','# [解释] ')))

def annotate(chapter,cell,source):
    """Compatibility helper: executable code receives no inserted explanations."""
    return strip_formula_notes(source)


RETURN = r'r_t=\frac{P_t-P_{t-1}}{P_{t-1}}=\frac{P_t}{P_{t-1}}-1'
STD = r's=\sqrt{\frac{\sum_{i=1}^{n}(r_i-\bar r)^2}{n-1}}'
COMPOUND = r'R_T=\prod_{t=1}^{T}(1+r_t)-1'
MA = r'\operatorname{MA}_k(t)=\frac{1}{k}\sum_{j=0}^{k-1}P_{t-j}'
NAV = r'\operatorname{NAV}_t=\prod_{i=1}^{t}(1+r_i)'
DRAWDOWN = r'\operatorname{DD}_t=\frac{\operatorname{NAV}_t}{\max_{0\leq s\leq t}\operatorname{NAV}_s}-1,\qquad \operatorname{MDD}=\min_t\operatorname{DD}_t'
VOL_ANNUAL = r'\sigma_{\mathrm{ann}}=s_{\mathrm{daily}}\sqrt{252}'
RETURN_ANNUAL = r'R_{\mathrm{ann,approx}}=(1+\bar r_{\mathrm{daily}})^{252}-1'

# Each tuple is: concept title, mathematical expression, variable meanings.
MATH = {
(2,9): [('简单收益率', RETURN, r'$P_t$ 为今天价格，$P_{t-1}$ 为昨天价格。')],
(2,11): [('逐日收益率', RETURN, r'$r_t$ 是第 $t$ 个交易日相对上一交易日的价格收益。')],
(2,13): [('日收益的样本标准差', STD, r'$n$ 为有效收益样本数，$\bar r$ 为样本均值。')],
(2,14): [('累计收益与复利', COMPOUND, r'$T$ 为持有期长度，$1+r_t$ 是当天的增长因子。')],
(2,16): [('跨股票比较波动', STD, '对每只股票的日收益序列分别计算标准差。')],
(3,5): [('模拟日收益', r'r_t\sim\mathcal N(\mu,\sigma^2)', r'$\mu$ 是设定的均值，$\sigma$ 是标准差。'),
         ('从收益生成价格', r'P_t=P_0\prod_{i=1}^{t}(1+r_i)', r'$P_0=100$ 为初始模拟价格。')],
(3,7): [('移动平均线', MA, r'$k$ 是回看窗口；这里取 $k=20$。')],
(3,9): [('短均线与长均线', MA, r'分别令 $k=5$ 和 $k=20$，得到 MA5 与 MA20。')],
(3,11): [('A 股分支的均线', MA, '公式相同，仅行情输入改为 A 股。')],
(3,14): [('均线交叉', r'\Delta_t=\operatorname{sign}(\operatorname{MA5}_t-\operatorname{MA20}_t)-\operatorname{sign}(\operatorname{MA5}_{t-1}-\operatorname{MA20}_{t-1})', r'$\operatorname{sign}$ 将正数、零、负数分别映射到 $1,0,-1$。')],
(3,17): [('持有信号', r'\operatorname{signal}_t=\mathbf 1(\operatorname{MA5}_t>\operatorname{MA20}_t)', r'$\mathbf 1(\cdot)$ 是指示函数，条件成立取 1，否则取 0。')],
(4,6): [('均线形成信号', MA, r'$P$ 为收盘价，$k$ 为 5 或 20。'),
         ('信号与实际持仓的时间对齐', r'w_t=\operatorname{signal}_{t-1}', r'$w_t$ 是用于承担第 $t$ 日收益的仓位。'),
         ('仓位变化', r'\Delta w_t=w_t-w_{t-1}', '正变化表示加仓，负变化表示减仓。')],
(4,9): [('股票日收益', RETURN, r'$P_t$ 为当日收盘价。'),
         ('策略日收益', r'r^{\mathrm{strategy}}_t=w_t r_t', r'$w_t\in\{0,1\}$ 表示空仓或满仓。'),
         ('策略净值', r'\operatorname{NAV}_T=\prod_{t=1}^{T}(1+r^{\mathrm{strategy}}_t)', '初始净值归一化为 1；累计收益等于末净值减 1。')],
(4,14): [('单笔交易收益', r'r_{\mathrm{trade}}=\frac{P_{\mathrm{sell}}}{P_{\mathrm{buy}}}-1', '分子为卖出价，分母为买入价。'),
          ('交易胜率', r'\operatorname{WinRate}=\frac{N_{\mathrm{profitable\ closed\ trades}}}{N_{\mathrm{closed\ trades}}}', '只统计已经完成买入和卖出的交易回合。')],
(4,16): [('回撤与最大回撤', DRAWDOWN, '历史最高净值是截至当天的峰值；回撤以非正数表示。')],
(5,14): [('日收益与累计收益', RETURN+r',\qquad '+COMPOUND, '日收益衡量相邻价格变化；累计收益复合整段涨跌。')],
(5,18): [('波动率', STD, r'$s$ 衡量收益的离散程度，样本方差分母为 $n-1$。')],
(5,22): [('波动率年化', VOL_ANNUAL, '252 是本教程采用的一年交易日数。'),
          ('日均收益的年化近似', RETURN_ANNUAL, r'$\bar r_{\mathrm{daily}}$ 是日收益的算术均值。')],
(5,26): [('目标增长率换算', r'\mu_{\mathrm{daily}}=(1+R_{\mathrm{target}})^{1/N}-1', r'$N$ 为年交易日数，$R_{\mathrm{target}}$ 为设定的年增长率。'),
          ('年波动换算为日波动', r'\sigma_{\mathrm{daily}}=\frac{\sigma_{\mathrm{ann}}}{\sqrt N}', r'$\sigma_{\mathrm{ann}}$ 为模拟设定的年化波动。'),
          ('随机路径的净值', NAV, r'$r_i$ 为第 $i$ 天模拟得到的收益。'),
          ('路径风险：最大回撤', DRAWDOWN, '逐时比较净值与历史峰值，取最深的回落。')],
(5,30): [('风险收益散点图', RETURN_ANNUAL+r',\qquad '+VOL_ANNUAL, '横轴使用年化波动，纵轴使用原章的年化收益近似值。')],
(6,3): [('近似年化收益', RETURN_ANNUAL, r'$\bar r_{\mathrm{daily}}$ 是日收益的算术均值。'),
         ('年化波动', VOL_ANNUAL, r'$s_{\mathrm{daily}}$ 为日收益样本标准差。'),
         ('原章 Sharpe 近似', r'\operatorname{Sharpe}_{\mathrm{approx}}=\frac{R_{\mathrm{ann,approx}}-R_f}{\sigma_{\mathrm{ann}}}', r'$R_f$ 是年无风险利率，分母为年化波动。'),
         ('Beta：相对市场的敏感度', r'\beta=\frac{\operatorname{Cov}(r_{\mathrm{stock}},r_{\mathrm{market}})}{\operatorname{Var}(r_{\mathrm{market}})}', '先将股票与市场收益按同一日期对齐，再计算协方差与方差。')],
(6,11): [('总体标准差与样本标准差', r'\sigma_{\mathrm{population}}=\sqrt{\frac{\sum_{i=1}^{n}(r_i-\bar r)^2}{n}}', r'总体标准差用 $n$ 作分母；样本标准差用 $n-1$。')],
(7,3): [('每日收益复合为净值', NAV, '初始资金归一化为 1。'),
         ('逐日回撤', r'\operatorname{DD}_t=\frac{\operatorname{NAV}_t}{\operatorname{Peak}_t}-1', r'$\operatorname{Peak}_t$ 为截至当日的最高净值。'),
         ('最大回撤', r'\operatorname{MDD}=\min_t\operatorname{DD}_t', '例如 -0.25 表示相对先前峰值曾回落 25%。')],
(7,10): [('均线窗口', MA, r'$k$ 对应短、长均线各自的窗口长度。'),
          ('滞后信号计算策略收益', r'r^{\mathrm{strategy}}_t=\operatorname{signal}_{t-1}r_t', '当天收益使用前一交易日形成的信号。'),
          ('半仓的收益与净值', r'r^{\mathrm{half}}_t=0.5r^{\mathrm{strategy}}_t,\qquad \operatorname{NAV}^{\mathrm{half}}_T=\prod_{t=1}^{T}(1+r^{\mathrm{half}}_t)', '先缩放日收益，再复合净值。')],
(8,3): [('收益波动年化', VOL_ANNUAL, r'$s_{\mathrm{daily}}$ 在共同日期样本上计算。'),
         ('等权组合日收益', r'r_{p,t}=\sum_{i=1}^{m}w_i r_{i,t},\qquad w_i=\frac1m', r'$m$ 为组合标的数；$w_i$ 为标的权重。'),
         ('组合净值', r'\operatorname{NAV}_{p,T}=\prod_{t=1}^{T}(1+r_{p,t})', '先计算组合每天的收益，再逐日复合。')],
(8,8): [('Pearson 相关系数', r'\rho_{ij}=\frac{\operatorname{Cov}(r_i,r_j)}{\sigma_i\sigma_j}', r'$\sigma_i,\sigma_j$ 为两列收益的标准差；分母非零时 $\rho\in[-1,1]$。')],
(8,14): [('组合波动与协方差', r'\sigma_p^2=\mathbf w^{\mathsf T}\Sigma\mathbf w', r'$\mathbf w$ 为权重向量，$\Sigma$ 为同一日期样本的收益协方差矩阵。')],
}


def markdown_notes(chapter, cell):
    rules = RULES.get((chapter, cell), [])
    if not rules:
        return ''
    explanations = MATH[(chapter, cell)]
    assert len(rules) == len(explanations), (chapter, cell)
    sections = ['#### 公式与知识点']
    for (_, _, explanation), (title, formula, variables) in zip(rules, explanations):
        sections.append(f'**{title}**\n\n$$\n{formula}\n$$\n\n{variables}\n\n{explanation}')
    return '\n\n'.join(sections)


EXTRA_NOTES = {
(1,0): r'''#### 公式与知识点：价格收益与复利

$$
r_t=\frac{P_t}{P_{t-1}}-1,\qquad R_T=\prod_{t=1}^{T}(1+r_t)-1
$$

$P_t$ 是本期价格，$r_t$ 是本期收益。跨期收益需要连乘：100→105→102.9，累计收益为 2.9%；先涨 20% 再跌 20%，累计为 -4%。''',
(1,1): r'''#### 知识点：相对收益与 Alpha

$$
R_{\mathrm{relative}}=R_{\mathrm{strategy}}-R_{\mathrm{benchmark}}
$$

12% 减去 16% 得到 -4 个百分点。这是简单收益差；控制市场风险后的回归截距 Alpha 是另一个概念。''',
(1,2): r'''#### 公式与知识点：因子与未来收益

$$
\operatorname{RankCorr}(X,Y)=\operatorname{Corr}(\operatorname{rank}(X),\operatorname{rank}(Y))
$$

$X$ 是当时可见的动量，$Y$ 是事后才能计算的未来收益。代码对课堂五只模拟股票计算秩相关；这一小样本不能证明真实预测能力。''',
(1,3): r'''#### 公式与知识点：Top N 等权

$$
w_i=\frac1N,\qquad \sum_{i=1}^{N}w_i=1
$$

先按得分从高到低选出 E、A、C，再给每只股票 1/3 的目标权重。目标权重尚未包含真实成交、费用与现金约束。''',
(1,4): r'''#### 公式与知识点：净值与回撤

$$
\operatorname{NAV}_t=\operatorname{NAV}_{t-1}(1+r_t),\qquad
\operatorname{DD}_t=\frac{\operatorname{NAV}_t}{\max_{s\le t}\operatorname{NAV}_s}-1
$$

本例显式加入初始净值 1。回撤比较当前净值与此前峰值，而非与前一天比较；最负的回撤就是最大回撤。''',
(2,5): r'''#### 知识点：字段与单位

成交量来源单位是“手”，本段乘以 100 转成“股”。价格、成交量、成交额应各自保留明确单位；证券代码用字符串，避免丢失前导零。''',
(2,9): r'''#### 知识点：按股票分组

`groupby("symbol")` 将每只股票的时间序列隔开；均值、累计量与后续 `shift` 都在各自股票内部计算，避免把另一只股票的最后一行当成前一天。''',
(2,10): r'''#### 公式与知识点：相邻有效观测收益

$$
r_{\mathrm{observed},t}=\frac{P_t}{P_{\mathrm{previous\ observation}}}-1
$$

`shift(1)` 取得同一只股票的上一条有效观测。存在缺口时，两条观测可能不相邻交易日，因此这里称为“观测间收益”，不直接称作日收益。''',
(2,11): r'''#### 公式与知识点：历史窗口与滞后

$$
\operatorname{MA}_k(t)=\frac1k\sum_{j=0}^{k-1}P_{t-j},\qquad
\operatorname{MOM}_{20}(t)=\frac{P_t}{P_{t-20}}-1
$$

本段窗口按有效观测行计数。MA5 的前 4 行、MA20 的前 19 行不足窗口；20 间隔动量需要 21 个价格。收盘后计算出的 MA5 再后移一行，留给下一条观测使用。''',
(2,19): r'''#### 知识点：SQL 窗口与时间顺序

`LAG(close) OVER (PARTITION BY symbol ORDER BY trade_date)` 对应 pandas 的组内 `shift(1)`。先计算上一条价格，再在外层筛日期，才能保留区间首行的历史参照。''',
(3,'core'): r'''#### 公式与知识点：因子计算与横截面预处理

$$
\operatorname{MOM}_{20,t}=\frac{P_t}{P_{t-20}}-1,\quad
\operatorname{VOL}_{20,t}=\operatorname{std}_{ddof=1}(r_{t-19},\ldots,r_t),\quad
\operatorname{TURN}_{20,t}=\frac1{20}\sum_{j=0}^{19}\operatorname{turnover}_{t-j}
$$

动量用价格端点，日收益波动用样本标准差，换手率用窗口均值。本实验还要求连续有效价格，缺失不填零。

$$
\operatorname{MAD}=\operatorname{median}(|x_i-m|),\quad
x_i^{\mathrm{clip}}=\operatorname{clip}(x_i,m-3\operatorname{MAD},m+3\operatorname{MAD}),\quad
z_i=\frac{x_i^{\mathrm{clip}}-\mu_{\mathrm{clip}}}{\sigma_{\mathrm{clip}}}
$$

$m$ 是同一天股票截面的中位数；Z-score 的标准差采用 `ddof=0`。方向预先固定为动量正向、波动和换手负向，不使用未来标签调整方向。''',
(4,'core'): r'''#### 公式与知识点：未来标签、Rank IC 与 ICIR

$$
y_{i,t}=\frac{P_{i,t+20}}{P_{i,t}}-1,\qquad
\operatorname{IC}_t=\operatorname{Corr}(\operatorname{rank}(x_{i,t}),\operatorname{rank}(y_{i,t}))
$$

$x_{i,t}$ 是当时已知的因子得分，$y_{i,t}$ 是事后评价标签。每个日期先对齐共同有效股票，再计算平均秩；因子或标签为常量时，IC 不可定义。

$$
\operatorname{ICIR}=\frac{\overline{\operatorname{IC}}}{s_{\operatorname{IC}}}
$$

分母使用样本标准差，本实验不年化。20 期未来收益标签相互重叠，不能将各日期当作独立样本。五分组收益是组内、跨日期的平均未来收益，不是可执行策略净值。''',
(5,'core'): r'''#### 公式与知识点：因子得分、账户权益和成本

$$
\operatorname{score}_{i,t}=\frac{z^{\mathrm{MOM}}_{i,t}-z^{\mathrm{VOL}}_{i,t}-z^{\mathrm{TURN}}_{i,t}}3,\qquad
w_i^{\mathrm{target}}=\frac13
$$

三个因子共同有效后排序，选 Top3。月末收盘形成信号，下一模拟交易日开盘尝试成交；整手、余额和交易阻断可能使实际权重偏离目标。

$$
E_t=C_t+\sum_i q_{i,t}P_{i,t},\qquad
r_t=\frac{E_t}{E_{t-1}}-1,\qquad
\operatorname{NAV}_t=\frac{E_t}{E_0}
$$

$C_t$ 是现金，$q_{i,t}$ 是持股数量，$E_t$ 是账户总权益。佣金与卖出附加费用从现金扣除；滑点通过成交价进入账本，不重复扣款。回撤从包含初始净值 1 的序列计算。''',
}


def extra_markdown_notes(lecture, block):
    return EXTRA_NOTES.get((lecture, block), '')
