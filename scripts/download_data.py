"""Download documented Eastmoney daily bars for the chapter reproduction."""
from pathlib import Path
from datetime import datetime, timezone
import concurrent.futures, json, hashlib, time
import pandas as pd
import requests

ROOT=Path(__file__).resolve().parents[1]
END='20261108'
BEGIN='20211001'
URL='https://push2his.eastmoney.com/api/qt/stock/kline/get'
MARKETS={'AAPL':105,'TSLA':105,'NVDA':105,'MSFT':105,'META':105,'COIN':105,'AMD':105,'NFLX':105,'GOOGL':105,'AMZN':105,'JPM':106,'KO':106,'SPY':107,'XLE':107,'600519':1}

def validate(df):
    assert not df.empty and df.index.is_monotonic_increasing and df.index.is_unique
    assert not df.isna().any().any()
    assert (df[['Open','High','Low','Close']]>0).all().all()
    assert (df.Volume>=0).all()
    assert (df.High>=df[['Open','Low','Close']].max(axis=1)).all()
    assert (df.Low<=df[['Open','High','Close']].min(axis=1)).all()
    return df

def parse(payload,symbol):
    data=payload.get('data')
    if payload.get('rc')!=0 or not data or data.get('code')!=symbol or not data.get('klines'):
        raise ValueError(f'No valid data: {symbol}')
    rows=[line.split(',') for line in data['klines']]
    df=pd.DataFrame(rows,columns=['Date','Open','Close','High','Low','Volume','Turnover','Amplitude','PctChange','Change','TurnoverRate'])
    df.Date=pd.to_datetime(df.Date)
    return validate(df.set_index('Date')[['Open','High','Low','Close','Volume']].apply(pd.to_numeric))

def fetch(symbol):
    params={'secid':f'{MARKETS[symbol]}.{symbol}','klt':'101','fqt':'1','beg':BEGIN,'end':END,'lmt':'2000','fields1':'f1,f2,f3,f4,f5,f6','fields2':'f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61'}
    for attempt in range(4):
        try:
            response=requests.get(URL,params=params,timeout=25)
            response.raise_for_status()
            payload=response.json()
            df=parse(payload,symbol)
            raw=response.content
            (ROOT/'data/raw'/f'{symbol}.json').write_bytes(raw)
            target=ROOT/'data'/f'{symbol}.csv'
            df.to_csv(target,index_label='Date')
            result={'symbol':symbol,'provider':'Eastmoney','adjustment':'qfq (fqt=1); not asserted identical to Yahoo or Sina','url':response.url,'downloaded_at_utc':datetime.now(timezone.utc).isoformat(),'first_date':str(df.index[0].date()),'last_date':str(df.index[-1].date()),'rows':len(df),'raw_sha256':hashlib.sha256(raw).hexdigest(),'csv_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'volume_note':'provider field f56; unit conventions may differ by market'}
            print(symbol,len(df),result['first_date'],result['last_date'],flush=True)
            return result
        except (requests.RequestException,ValueError,AssertionError):
            if attempt==3:raise
            time.sleep(1)

if __name__=='__main__':
    (ROOT/'data/raw').mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        results=list(pool.map(fetch,MARKETS))
    (ROOT/'data/provenance.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
