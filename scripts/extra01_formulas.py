import numpy as np
import pandas as pd
from IPython.display import display
prices = pd.Series([100., 105., 102.9], name='price')
returns = prices.pct_change()
display(pd.DataFrame({'price': prices, 'return': returns}))
print('累计收益:', (1 + returns.dropna()).prod() - 1)
assert np.isclose((1 + returns.dropna()).prod() - 1, .029)
print('+20% 后 -20%:', 1.2 * .8 - 1)
assert np.isclose(1.2 * .8 - 1, -.04)

strategy_return, benchmark_return = .12, .16
print('简单相对收益（百分点）:', (strategy_return - benchmark_return) * 100)
assert np.isclose(strategy_return - benchmark_return, -.04)

factor = pd.DataFrame({'symbol': list('ABCDE'),
    'momentum20': [.15,.10,.04,-.03,-.08], 'future20': [.08,.05,.01,-.02,-.06]})
display(factor)
print('模拟横截面秩相关:', factor.momentum20.rank().corr(factor.future20.rank()))
assert np.isclose(factor.momentum20.rank().corr(factor.future20.rank()), 1.)

scores = pd.Series({'E':1.6,'A':1.2,'C':.9,'I':.7,'G':.4,'D':.1,'J':0.,'F':-.2,'B':-.5,'H':-.9})
selected = scores.nlargest(3)
portfolio = pd.DataFrame({'score': selected, 'weight': 1 / len(selected)})
display(portfolio)
assert portfolio.index.tolist() == ['E','A','C']
assert np.isclose(portfolio.weight.sum(), 1.)

nav = pd.concat([pd.Series([1.]), (1 + returns.dropna()).cumprod()], ignore_index=True)
drawdown = nav / nav.cummax() - 1
display(pd.DataFrame({'nav': nav, 'drawdown': drawdown}))
assert np.isclose(nav.iloc[-1], 1.029)
assert np.isclose(drawdown.min(), -.02)