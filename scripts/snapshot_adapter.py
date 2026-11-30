"""Explicit data adapters. Original analytical cells remain unchanged.

Both yfinance and AkShare entry points are redirected to declared Eastmoney
snapshots. This is a data-source adaptation, not evidence those APIs worked.
"""
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
ASOF=pd.Timestamp('2026-11-08')
CALLS=[]

def read(symbol,start=None,end=None):
    symbol=str(symbol).replace('sh','').replace('sz','')
    path=ROOT/'data'/f'{symbol}.csv'
    df=pd.read_csv(path,index_col='Date',parse_dates=True)
    if start is not None:df=df.loc[df.index>=pd.Timestamp(start)]
    if end is not None:df=df.loc[df.index<=pd.Timestamp(end)]
    if df.empty:raise ValueError(f'Empty snapshot after date filter: {symbol}, {start}, {end}')
    CALLS.append({'symbol':symbol,'source':'Eastmoney qfq snapshot','rows':len(df),'start':str(df.index[0].date()),'end':str(df.index[-1].date())})
    return df.copy()

def download(tickers,period='1y',progress=False,multi_level_index=True,**kwargs):
    symbols=tickers.replace(',',' ').split() if isinstance(tickers,str) else list(tickers)
    periods={'6mo':pd.DateOffset(months=6),'1y':pd.DateOffset(years=1),'2y':pd.DateOffset(years=2),'3y':pd.DateOffset(years=3),'5y':pd.DateOffset(years=5)}
    if period not in periods:raise ValueError(f'Unsupported pinned snapshot period: {period}')
    start=kwargs.get('start',ASOF-periods[period])
    end=kwargs.get('end',ASOF)
    tables={symbol:read(symbol,start,end) for symbol in symbols}
    if len(symbols)==1 and not multi_level_index:
        return tables[symbols[0]]
    result=pd.concat(tables,axis=1).swaplevel(axis=1).sort_index(axis=1)
    result.columns.names=['Price','Ticker']
    return result

def stock_us_daily(symbol,adjust='qfq',**kwargs):
    if adjust!='qfq':raise ValueError('Included snapshots are qfq only')
    df=read(symbol).reset_index().rename(columns=str.lower)
    return df

def stock_zh_a_daily(symbol,start_date=None,end_date=None,adjust='qfq',**kwargs):
    df=read(symbol,start_date,end_date).reset_index().rename(columns=str.lower)
    return df

def stock_zh_a_hist(symbol,start_date=None,end_date=None,**kwargs):
    return stock_zh_a_daily(symbol,start_date,end_date).rename(columns={'date':'日期','open':'开盘','high':'最高','low':'最低','close':'收盘','volume':'成交量'})

def install():
    import yfinance as yf
    import akshare as ak
    yf.download=download
    ak.stock_us_daily=stock_us_daily
    ak.stock_zh_a_hist_tx=stock_zh_a_daily
    ak.stock_zh_a_daily=stock_zh_a_daily
    ak.stock_zh_a_hist=stock_zh_a_hist
