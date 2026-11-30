"""Numerical exercise answers and audit examples on pinned real snapshots."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from snapshot_adapter import read, ASOF

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/exercises'
OUT.mkdir(exist_ok=True)
plt.rcParams['font.sans-serif']=['SimHei']
plt.rcParams['axes.unicode_minus']=False

def close(symbol,years=3):
    return read(symbol,ASOF-pd.DateOffset(years=years))['Close']
def equity(r):return (1+r).cumprod()
def dd(nav):return nav/nav.cummax()-1
def vol(r):return r.std()*np.sqrt(252)
def stats(r):
    nav=equity(r)
    return {'total_return':nav.iloc[-1]-1,'cagr':nav.iloc[-1]**(252/len(r))-1,'annual_volatility':vol(r),'max_drawdown_without_initial_1':dd(nav).min()}
def ma_backtest(symbol,years=3,short=5,long=20,size=1):
    s=close(symbol,years)
    frame=pd.DataFrame({'close':s,'return':s.pct_change().fillna(0)})
    frame['short']=s.rolling(short).mean()
    frame['long']=s.rolling(long).mean()
    frame['signal']=(frame.short>frame.long).astype(int)
    frame['position']=frame.signal.shift(1).fillna(0)*size
    frame['strategy_return']=frame.position*frame['return']
    return frame

# Chapter 2: replace one comparison stock with KO; export the histogram.
r2=pd.DataFrame({s:close(s,1).pct_change() for s in ['AAPL','NVDA','KO']}).dropna()
r2.std().sort_values().to_csv(OUT/'ch02_new_company_volatility.csv')
fig,axes=plt.subplots(1,3,figsize=(12,3.6))
for ax,s in zip(axes,r2):
    ax.hist(r2[s],bins=30);ax.set_title(s);ax.set_xlabel('日收益率')
fig.tight_layout();fig.savefig(OUT/'ch02_histograms.png',dpi=130)
plt.close(fig)

# Chapter 3: TSLA; compare trading frequency for MA5/20 and MA10/30.
rows=[]
for short,long in [(5,20),(10,30)]:
    f=ma_backtest('TSLA',2,short,long)
    rows.append({'short':short,'long':long,'position_changes':int(f.position.diff().abs().fillna(0).sum())})
f.to_csv(OUT/'ch03_TSLA_MA10_30.csv')
pd.DataFrame(rows).to_csv(OUT/'ch03_signal_frequency.csv',index=False)
fig,ax=plt.subplots(figsize=(12,4))
f[['close','short','long']].plot(ax=ax)
change=f.signal.diff().fillna(0)
ax.scatter(f.index[change>0],f.close[change>0],marker='^',color='green',label='信号买点')
ax.scatter(f.index[change<0],f.close[change<0],marker='v',color='red',label='信号卖点')
ax.set_title('TSLA：MA10/MA30 信号（实际仓位滞后一日）');ax.legend()
fig.tight_layout();fig.savefig(OUT/'ch03_TSLA_signals.png',dpi=130);plt.close(fig)

# Chapter 4: NVDA strategy versus SPY and different sample windows.
rows=[]
for years in [1,2,5]:
    f=ma_backtest('NVDA',years)
    rows.append({'years':years,'method':'MA5/20',**stats(f.strategy_return)})
    rows.append({'years':years,'method':'NVDA buyhold',**stats(f['return'])})
    rows.append({'years':years,'method':'SPY',**stats(close('SPY',years).pct_change().fillna(0))})
pd.DataFrame(rows).to_csv(OUT/'ch04_NVDA_sample_windows.csv',index=False)

# Chapter 6: rank the original approximate Sharpe and compare it with a common
# arithmetic excess-return definition and realized CAGR.
symbols=['AAPL','MSFT','GOOGL','AMZN','META','NVDA','TSLA','AMD','JPM','SPY']
prices=pd.DataFrame({s:read(s,ASOF-pd.DateOffset(years=3,days=30)).Close for s in symbols}).dropna()
returns=prices.pct_change().dropna()
rf=.04
rf_day=(1+rf)**(1/252)-1
table=pd.DataFrame({s:{'mean_compounded_annual_return':(1+returns[s].mean())**252-1,'realized_cagr':equity(returns[s]).iloc[-1]**(252/len(returns))-1,'annual_volatility':vol(returns[s]),'original_approx_sharpe':((1+returns[s].mean())**252-1-rf)/vol(returns[s]),'arithmetic_excess_sharpe':(returns[s].mean()-rf_day)/returns[s].std()*np.sqrt(252),'beta':returns[s].cov(returns.SPY)/returns.SPY.var()} for s in symbols}).T
table.sort_values('original_approx_sharpe',ascending=False).to_csv(OUT/'ch06_sharpe_beta_comparison.csv')
table.sort_values('original_approx_sharpe',ascending=False).head(3).to_csv(OUT/'ch06_top3.csv')
table.loc[['JPM','NVDA'],['beta']].to_csv(OUT/'ch06_JPM_NVDA_beta.csv')

# Chapter 7: MA10/30 at 100%, 30%; recovery within sixty later sessions.
rows=[]
for size in [1.,.3]:
    f=ma_backtest('AAPL',3,10,30,size)
    rows.append({'position_size':size,**stats(f.strategy_return)})
pd.DataFrame(rows).to_csv(OUT/'ch07_MA10_30_positions.csv',index=False)
nav=equity(close('AAPL',3).pct_change().dropna())
draw=dd(nav);worst=draw.idxmin();target=nav.cummax().loc[worst]
later=nav.loc[nav.index>worst].iloc[:60]
recovered=later[later>=target]
pd.DataFrame([{'worst_date':str(worst.date()),'max_drawdown':draw.min(),'target_previous_peak':target,'later_sessions_available':len(later),'recovered_within_60_observed_sessions':bool(len(recovered)),'first_recovery_date':str(recovered.index[0].date()) if len(recovered) else None}]).to_csv(OUT/'ch07_recovery.csv',index=False)

# Chapter 8: alternative assets, one/five year correlations and weighting.
for years in [1,5]:
    alternative=pd.DataFrame({s:close(s,years) for s in ['TSLA','NVDA','KO','SPY']}).dropna().pct_change().dropna()
    alternative.corr().to_csv(OUT/f'ch08_alternative_correlation_{years}y.csv')
base=['AAPL','MSFT','JPM','XLE']
prices=pd.DataFrame({s:read(s,ASOF-pd.DateOffset(years=3,days=30)).Close for s in base+['SPY']}).dropna()
r=prices[base].pct_change().dropna()
port=r.mean(axis=1)
variants={'four_equal_daily_rebalanced':port,'two_tech_50_50':.5*r.AAPL+.5*r.MSFT,'three_equal':r[['AAPL','JPM','XLE']].mean(axis=1)}
pd.DataFrame({k:stats(v) for k,v in variants.items()}).T.to_csv(OUT/'ch08_weights.csv')
r.AAPL.rolling(60).corr(r.MSFT).to_csv(OUT/'ch08_rolling_correlation.csv')
w=np.array([.5,.5])
cov=r[['AAPL','MSFT']].cov().to_numpy()
formula_vol=float(np.sqrt(w@cov@w)*np.sqrt(252))
observed_vol=float(vol(.5*r.AAPL+.5*r.MSFT))
assert np.isclose(formula_vol,observed_vol)
avg_single=float(r.std().mean()*np.sqrt(252))
assert vol(port)<=avg_single+1e-12
pd.DataFrame([{'formula_two_asset_volatility':formula_vol,'observed_two_asset_volatility':observed_vol,'four_asset_portfolio_volatility':vol(port),'average_single_asset_volatility':avg_single,'diversification_bound_holds':True}]).to_csv(OUT/'ch08_covariance_check.csv',index=False)
normalized=prices[base]/prices[base].iloc[0]
fixed_initial_weight_nav=normalized.mean(axis=1)
rebalance_nav=equity(prices[base].pct_change().fillna(0).mean(axis=1))
pd.DataFrame({'daily_rebalanced':rebalance_nav,'initial_equal_buyhold':fixed_initial_weight_nav,'SPY':prices.SPY/prices.SPY.iloc[0]}).to_csv(OUT/'ch08_rebalance_vs_buyhold.csv')

# Audit example: include initial capital before calculating drawdown.
without_initial=pd.Series([.90,.95])
with_initial=pd.Series([1.,.90,.95])
pd.DataFrame([{'original_without_initial':dd(without_initial).min(),'including_initial_capital':dd(with_initial).min()}]).to_csv(OUT/'audit_initial_drawdown.csv',index=False)
print('Exercise answers and numerical audit examples saved:',OUT)
