"""HIVE Alpha — DSX-BOLLINGER-SQUEEZE (card #4) daily simulator. Frozen rule (R0, cards/DSX-BB-SQUEEZE-rounds.md):
 signal day t (all known at t's close):
   squeeze : BBW(t-1) < 25th pct of BBW over the 60 days before it (t-61..t-2); BB(20,2) on close, population std; BBW=(U-L)/mid
   trigger : %B(t) >= 0.80 and close(t) > VWAP20(t) = sum(close*vol,20)/sum(vol,20) incl. t
   filters : vol(t) >= 1.5 x mean(vol t-5..t-1); 18 <= ADX14(t) <= 30 and ADX14(t) > ADX14(t-1) (Wilder)
 fill next open (taker). Long only, one position, 99% equity, $1,000.
 exits: initial stop = entry - 2xATR14(t), intrabar, 1m worst-case fill at 0.80% (turtle_sim.worst_fill);
        2R target = entry + 2x(entry-stop), resting limit: fills at max(open, target), 0.40% if at target, taker fee if gap above;
        ATR trail = highest high since entry - 2xATR14(today), on a CLOSE below it -> exit next open (taker). Not ratcheted (source literal).
        same bar stop+target -> stop first (conservative).
 options: tp (2R target on/off), adx (filter on/off), gate (skip signals whose signal-day regime is bear; regime.py).
 Accounting cash-based; daily mark-to-market equity; market-type split by PREVIOUS day's regime label (RUNBOOK standard).
usage: python3 bbsq_sim.py  (prints signal counts)"""
import numpy as np, pandas as pd
from turtle_sim import bars, worst_fill, MARKETS
from regime import labels

def indicators(coin):
    df = bars(coin, 1440).copy()
    c, h, l, v = df.c, df.h, df.l, df.v
    mid = c.rolling(20).mean(); sd = c.rolling(20).std(ddof=0)
    up, lo = mid + 2*sd, mid - 2*sd
    df['bbw'] = (up - lo) / mid
    df['pctb'] = (c - lo) / (up - lo)
    prev = df.bbw.shift(1)
    q = df.bbw.shift(2).rolling(60).quantile(0.25)
    df['sqz'] = prev < q
    df['vwap20'] = (c*v).rolling(20).sum() / v.rolling(20).sum()
    df['volok'] = v >= 1.5 * v.shift(1).rolling(5).mean()
    tr = np.maximum(h - l, np.maximum((h - c.shift()).abs(), (l - c.shift()).abs()))
    df['atr'] = tr.rolling(14).mean()                      # same ATR as turtle_sim (SMA of TR)
    upm, dnm = h.diff(), -l.diff()
    pdm = np.where((upm > dnm) & (upm > 0), upm, 0.0); ndm = np.where((dnm > upm) & (dnm > 0), dnm, 0.0)
    a = 1/14
    atrw = tr.ewm(alpha=a, adjust=False).mean()
    pdi = 100*pd.Series(pdm).ewm(alpha=a, adjust=False).mean().values/atrw
    ndi = 100*pd.Series(ndm).ewm(alpha=a, adjust=False).mean().values/atrw
    dx = 100*(pdi - ndi).abs()/(pdi + ndi)
    df['adx'] = dx.ewm(alpha=a, adjust=False).mean()
    df['adxok'] = (df.adx >= 18) & (df.adx <= 30) & (df.adx > df.adx.shift())
    df['base'] = df.sqz & (df.pctb >= 0.80) & (c > df.vwap20) & df.volok & (v > 0)
    df['reg'] = pd.Series((df.ts.values//86400)*86400).map(labels(coin)).fillna('chop').replace('warmup','chop').values
    return df

_ind = {}
def ind(coin):
    if coin not in _ind: _ind[coin] = indicators(coin)
    return _ind[coin]

def run(coin, start, end, tp=True, adx=True, gate=False, fee=0.008, sfee=0.008, tpfee=0.004, atr_k=2.0, warmup=90):
    df = ind(coin)
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    first = max(int(np.searchsorted(df.ts.values, s)), warmup); n = int(np.searchsorted(df.ts.values, e))
    O,H,L,C,TS,ATR = (df[x].values[:n] for x in ['o','h','l','c','ts','atr']); REG = df.reg.values[:n]
    sig = df.base.values[:n] & (df.adxok.values[:n] if adx else True)
    if gate: sig = sig & (REG != 'bear')
    cash = 1000.0; fees = 0.0; pos = None; pend_in = pend_out = False; eq = []; trades = []
    def sell(px, fx, why, t):
        nonlocal cash, fees, pos
        cash += pos['q']*px*(1-fx); fees += pos['q']*px*fx
        trades.append(dict(signal_date=pd.to_datetime(pos['ts_sig'],unit='s').date(), regime=pos['reg'],
                           entry_date=pd.to_datetime(pos['t'],unit='s').date(), exit_date=pd.to_datetime(t,unit='s').date(),
                           entry=pos['entry'], exit=round(px,4), reason=why, R_atr=round(pos['R']/pos['entry']*100,2),
                           mfe_pct=round(100*(pos['hh']/pos['entry']-1),1),
                           net_pct=round(100*(pos['q']*px*(1-fx)/pos['stake']-1),2), days=round((t-pos['t'])/86400,1)))
        pos = None
    for i in range(first, n):
        if pend_out and pos: sell(O[i], fee, 'atr_trail', TS[i])
        pend_out = False
        if pend_in:
            stake = cash*0.99; q = stake*(1-fee)/O[i]; cash -= stake; fees += stake*fee
            st = O[i] - atr_k*ATR[i-1]; R = O[i] - st
            pos = dict(q=q, entry=O[i], t=TS[i], stake=stake, stop=st, R=R, tgt=O[i] + 2*R, hh=H[i], reg=REG[i-1], ts_sig=TS[i-1])
            pend_in = False
        if pos:
            pos['hh'] = max(pos['hh'], H[i])
            if L[i] <= pos['stop']:
                st = pos['stop']; px = min(O[i], st)
                if px == st: px = worst_fill(coin, TS[i], TS[i]+86400, st, 'long')
                sell(px, sfee, 'stop_loss', TS[i]+86400)
            elif tp and H[i] >= pos['tgt']:
                px = max(O[i], pos['tgt']); sell(px, tpfee if px == pos['tgt'] else fee, 'target_2R', TS[i]+86400)
            elif C[i] < pos['hh'] - atr_k*ATR[i]:
                pend_out = True
        if not pos and not pend_out and sig[i] and i < n-1: pend_in = True
        eq.append((pd.to_datetime(TS[i],unit='s').normalize(), cash + (pos['q']*C[i] if pos else 0.0), pos is not None or pend_out))
    if pos: sell(C[n-1], fee, 'window_end', TS[n-1]+86400)
    E = pd.DataFrame(eq, columns=['date','eq','inmkt']).set_index('date')
    E.iloc[-1, 0] = cash
    return summarize(coin, trades, fees, E), pd.DataFrame(trades), E

def summarize(coin, trades, fees, E):
    tl = pd.DataFrame(trades); n = len(tl)
    eqv = E['eq'].values; mdd = (1 - eqv/np.maximum.accumulate(eqv)).max()
    net = 100*(eqv[-1]/1000 - 1)
    w = int((tl.net_pct > 0).sum()) if n else 0
    s = dict(trades=n, W=w, L=n-w, stops=int((tl.reason=='stop_loss').sum()) if n else 0,
             tgt=int((tl.reason=='target_2R').sum()) if n else 0, trail=int((tl.reason=='atr_trail').sum()) if n else 0,
             fees=round(fees,1), net_pct=round(net,1), mtm_dd=round(100*mdd,1), ret_dd=round(net/(100*mdd),2) if mdd else None,
             avg_days=round(tl.days.mean(),1) if n else 0,
             avg_win=round(tl.net_pct[tl.net_pct>0].mean(),1) if w else 0, avg_loss=round(tl.net_pct[tl.net_pct<=0].mean(),1) if n-w else 0,
             best=round(tl.net_pct.max(),1) if n else 0)
    return s

def split(coin, E):
    """market-type split: strategy daily return vs buy & hold, bucketed by previous day's regime (RUNBOOK standard)."""
    d = bars(coin, 1440).copy(); d['date'] = pd.to_datetime(d.ts, unit='s').dt.normalize(); d = d.set_index('date')
    lab = pd.Series(labels(coin)); lab.index = pd.to_datetime(lab.index, unit='s')
    r = E['eq'].pct_change().fillna(E['eq'].iloc[0]/1000 - 1)
    bh = (d.c/d.c.shift() - 1).reindex(E.index)
    reg = lab.reindex(E.index - pd.Timedelta(days=1)).fillna('chop').replace('warmup','chop').values
    D = pd.DataFrame({'s': r.values, 'b': bh.values, 'reg': reg, 'y': E.index.year}, index=E.index)
    comp = lambda x: round(100*(np.prod(1+x)-1), 1)
    out = {g: (comp(D.s[D.reg==g]), comp(D.b[D.reg==g]), int((D.reg==g).sum())) for g in ['bull','chop','bear']}
    for y in [2018, 2022, 2024]:
        if (D.y==y).any(): out[str(y)] = (comp(D.s[D.y==y]), comp(D.b[D.y==y]), int((D.y==y).sum()))
    return out

if __name__ == '__main__':
    for m,(c,a,b) in MARKETS.items():
        df = ind(c); x = df[(df.ts >= pd.Timestamp(a,tz='UTC').timestamp()) & (df.ts < pd.Timestamp(b,tz='UTC').timestamp())]
        yrs = len(x)/365.25
        print(m, 'squeeze days', int(x.sqz.sum()), '| base signals', int(x.base.sum()), '| +ADX', int((x.base & x.adxok).sum()),
              f'| per yr {(x.base & x.adxok).sum()/yrs:.1f}', '| regime of ADX signals', x[x.base & x.adxok].reg.value_counts().to_dict())
