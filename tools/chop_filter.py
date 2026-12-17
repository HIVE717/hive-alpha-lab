"""Chop Filter Lab (research/chop_filter.md): frozen R13 with ONE extra entry filter each. Engine = copy of exit_lab.run (R13 exits, realistic stops,
cash accounting, daily mark-to-market) + an extra boolean entry mask. Development data only (2021-24 BTC/ETH/SOL, BTC 2014-20). usage: python3 chop_filter.py"""
import os, numpy as np, pandas as pd
from turtle_sim import bars, worst_fill, MARKETS
from regime import labels
OUT = os.path.join(os.path.dirname(__file__), '..', 'cards')

def indicators(coin):
    df = bars(coin, 1440).copy()
    pc = df.c.shift()
    tr = np.maximum(df.h-df.l, np.maximum((df.h-pc).abs(), (df.l-pc).abs())); df['atr'] = tr.rolling(14).mean()
    df['h20'] = df.h.rolling(20).max().shift(1); df['l10'] = df.l.rolling(10).min().shift(1); df['h55'] = df.h.rolling(55).max().shift(1)
    # Wilder ADX(14)
    up, dn = df.h.diff(), -df.l.diff()
    pdm = np.where((up > dn) & (up > 0), up, 0.0); ndm = np.where((dn > up) & (dn > 0), dn, 0.0)
    a = 1/14; trw = tr.ewm(alpha=a, adjust=False).mean()
    pdi = 100*pd.Series(pdm).ewm(alpha=a, adjust=False).mean()/trw; ndi = 100*pd.Series(ndm).ewm(alpha=a, adjust=False).mean()/trw
    dx = 100*(pdi-ndi).abs()/(pdi+ndi); df['adx'] = dx.ewm(alpha=a, adjust=False).mean()
    df['er'] = (df.c - df.c.shift(20)).abs() / df.c.diff().abs().rolling(20).sum()
    return df

def masks(df):
    C, H20, ATR = df.c, df.h20, df.atr
    return {'R13 base': np.ones(len(df), bool),
            'F1 ADX14>=20': (df.adx >= 20).values,
            'F2 ER20>=0.30': (df.er >= 0.30).values,
            'F3 close>=H20+0.5ATR': (C >= H20 + 0.5*ATR).values,
            'F4 2 closes above H20': ((C > H20) & (C.shift() > H20.shift())).values,
            'F5 55-day high': (C > df.h55).values,
            'F6 ATR rising (10d)': (ATR > ATR.shift(10)).values}

def run(coin, start, end, extra, atr_k=2.0, long_ok=('bull','chop'), fee=0.004, sfee=0.008):
    df = indicators(coin)
    reg = pd.Series((df.ts.values//86400)*86400).map(labels(coin)).fillna('chop').replace('warmup','chop').values
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    first = max(int(np.searchsorted(df.ts.values, s)), 70); n = int(np.searchsorted(df.ts.values, e))
    O,H,L,C,V,TS,ATR = (df[x].values[:n] for x in ['o','h','l','c','v','ts','atr']); H20, L10 = df.h20.values[:n], df.l10.values[:n]
    ent = (C > H20) & (V > 0) & np.isin(reg[:n], list(long_ok)) & extra[:n]
    cash = 1000.0; fees = 0.0; pos = None; pend_in = pend_out = False; eqs = []; trades = []; stops = 0
    def sell(px, fx, why, i):
        nonlocal cash, fees, pos
        q = pos['qty']; cash += q*px*(1-fx); fees += q*px*fx
        trades.append(dict(entry_date=pd.to_datetime(pos['t'],unit='s').date(), exit_date=pd.to_datetime(TS[i],unit='s').date(), reason=why,
                           entry=pos['entry'], exit=px, days=(TS[i]-pos['t'])/86400, net_pct=round(100*(q*px*(1-fx)/pos['stake']-1),2))); pos = None
    for i in range(first, n):
        if pend_out and pos: sell(O[i], fee, 'exit_signal', i)
        pend_out = False
        if pend_in:
            stake = cash*0.99; q = stake*(1-fee)/O[i]; cash -= stake; fees += stake*fee
            pos = dict(qty=q, entry=O[i], t=TS[i], stake=stake, stop=O[i]-atr_k*ATR[i-1]); pend_in = False
        if pos and L[i] <= pos['stop']:
            st = pos['stop']; px = min(O[i], st)
            if px == st: px = worst_fill(coin, TS[i], TS[i]+86400, st, 'long')
            stops += 1; sell(px, sfee, 'stop_loss', i)
        if pos:
            if C[i] < L10[i]: pend_out = True
        elif ent[i] and i < n-1: pend_in = True
        eqs.append((TS[i], cash + (pos['qty']*C[i] if pos else 0)))
    if pos: sell(C[n-1], fee, 'window_end', n-1)
    E = pd.Series([x[1] for x in eqs], index=[x[0] for x in eqs]); E.iloc[-1] = cash
    r = E.pct_change().fillna(E.iloc[0]/1000-1); rg = pd.Series(E.index - 86400).map(labels(coin)).fillna('chop').replace('warmup','chop').values
    split = {g: round(100*(np.prod(1+r[rg == g])-1)) for g in ['bull','chop','bear']}
    tl = pd.DataFrame(trades); w = int((tl.net_pct > 0).sum()) if len(tl) else 0
    mdd = round(100*(1-E/E.cummax()).max(), 1); net = round(100*(cash/1000-1), 1)
    yr = {y: round(100*(np.prod(1+x)-1)) for y, x in r.groupby(pd.to_datetime(r.index, unit='s').year)}
    return dict(trades=len(tl), wins=w, losses=len(tl)-w, stops=stops, fees=round(fees), net_pct=net, mtm_dd=mdd,
                ret_dd=round(net/mdd, 2) if mdd else None, bull=split['bull'], side=split['chop'], bear=split['bear'],
                avg_days=round(tl.days.mean(), 1) if len(tl) else 0, y2022=yr.get(2022), y2024=yr.get(2024)), tl

def removed(base, tl):
    """R13 trades with no filter trade entering inside their holding window [entry, exit]."""
    ent = pd.to_datetime(tl.entry_date) if len(tl) else pd.Series([], dtype='datetime64[ns]')
    out = []
    for _, t in base.iterrows():
        a, b = pd.Timestamp(t.entry_date), pd.Timestamp(t.exit_date)
        if not ((ent >= a) & (ent <= b)).any(): out.append(t)
    d = pd.DataFrame(out)
    if not len(d): return dict(rm=0, rm_stops=0, rm_losers=0, rm_winners=0, rm_loser_pp=0.0, rm_winner_pp=0.0)
    return dict(rm=len(d), rm_stops=int((d.reason == 'stop_loss').sum()), rm_losers=int((d.net_pct <= 0).sum()), rm_winners=int((d.net_pct > 0).sum()),
                rm_loser_pp=round(d[d.net_pct <= 0].net_pct.sum(), 1), rm_winner_pp=round(d[d.net_pct > 0].net_pct.sum(), 1))

if __name__ == '__main__':
    import exit_lab
    rows, trades = [], []
    for m in ['BTC21','ETH21','SOL21','BTC14']:
        c, a, b = MARKETS[m]; mk = masks(indicators(c))
        ref, _ = exit_lab.run(c, a, b)
        base = None
        for v, x in mk.items():
            for cost, (f, sf) in {'0.40%': (0.004, 0.008), '0.80%': (0.008, 0.008)}.items():
                s, tl = run(c, a, b, x, fee=f, sfee=sf)
                if v == 'R13 base' and cost == '0.40%':
                    assert (s['net_pct'], s['mtm_dd'], s['trades']) == (ref['net_pct'], ref['mtm_dd'], ref['trades']), ('base mismatch', m, s, ref)
                    base = tl
                rm = removed(base, tl) if cost == '0.40%' else {}
                rows.append(dict(market=m, ver=v, cost=cost, **s, **rm))
                if cost == '0.40%': trades.append(tl.assign(market=m, ver=v))
    d = pd.DataFrame(rows); d.to_csv(f'{OUT}/chop_filter_table.csv', index=False)
    pd.concat(trades).to_csv('/tmp/chop_filter_trades.csv', index=False)
    pd.set_option('display.width', 300); pd.set_option('display.max_columns', 40); print(d.to_string())
