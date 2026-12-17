"""DSX-RSI-MEAN-REVERSION (card cards/DSX-RSI-MR-rounds.md). Daily long-only mean reversion with a falling-knife veto.
Rules (frozen R0, research/queue_screen.md #2):
  veto   : no entry when ADX14 >= 28 and -DI > +DI (on the trigger day t)
  setup  : RSI6 < 30 on day t-1 AND low <= lower BB(20,2) on any of days t-3..t-1
  trigger: day t: RSI6[t] > RSI6[t-1] and close[t] > close[t-1]   -> buy at open t+1 (market)
  exits  : close >= BB mid -> sell next open (market); stop = entry - 2*ATR14(signal day), exit next open on a CLOSE below it
Indicators: Wilder RSI/ATR/ADX (TA-Lib style), BB = SMA20 +- 2*std(ddof=0). One position, 99% equity, $1,000 start, daily MTM equity.
Costs: 'real' = 0.80% every fill (all market); 'opt' = 0.40% every fill; 'maker' = taker entry/stop exits, mid exits as a sell limit at the
signal-day close for the next day (0.40% if the high reaches it, else counted as a miss and sold at the following open at 0.80%).
usage: python3 rsimr_sim.py   (all rounds; writes cards/rsimr_*.csv, .png)"""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from turtle_sim import bars, MARKETS
from regime import labels
import exit_lab
from core_satellite import portfolio
OUT = os.path.join(os.path.dirname(__file__), '..', 'cards')

def wilder(x, n): return x.ewm(alpha=1/n, adjust=False).mean()
def indicators(coin, tf=1440):
    df = bars(coin, tf).copy(); c = df.c
    d = c.diff(); up, dn = d.clip(lower=0), (-d).clip(lower=0)
    df['rsi'] = 100 - 100/(1 + wilder(up, 6)/wilder(dn, 6))
    tr = np.maximum(df.h-df.l, np.maximum((df.h-c.shift()).abs(), (df.l-c.shift()).abs()))
    df['atr'] = wilder(tr, 14)
    pdm = (df.h.diff()).where((df.h.diff() > -df.l.diff()) & (df.h.diff() > 0), 0.0)
    mdm = (-df.l.diff()).where((-df.l.diff() > df.h.diff()) & (-df.l.diff() > 0), 0.0)
    atrw = wilder(tr, 14); df['pdi'] = 100*wilder(pdm, 14)/atrw; df['mdi'] = 100*wilder(mdm, 14)/atrw
    dx = 100*(df.pdi-df.mdi).abs()/(df.pdi+df.mdi); df['adx'] = wilder(dx.fillna(0), 14)
    df['mid'] = c.rolling(20).mean(); sd = c.rolling(20).std(ddof=0); df['lo'] = df.mid - 2*sd
    touch = (df.l <= df.lo)
    setup = (df.rsi.shift(1) < 30) & (touch.shift(1) | touch.shift(2) | touch.shift(3)).fillna(False).astype(bool)
    trig = (df.rsi > df.rsi.shift(1)) & (c > c.shift(1))
    veto = (df.adx >= 28) & (df.mdi > df.pdi)
    df['sig'] = setup & trig & ~veto & (df.v > 0); df['sig_noveto'] = setup & trig & (df.v > 0); df['vetoed'] = setup & trig & veto
    return df

def run(coin, start, end, cost='real', tf=1440, stop_mode='atr', atr_k=2.0, sig='sig'):
    df = indicators(coin, tf)
    fe = 0.004 if cost == 'opt' else 0.008; fx_mid = fe
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    first = max(int(np.searchsorted(df.ts.values, s)), 70); n = int(np.searchsorted(df.ts.values, e))
    O,H,L,C,TS,ATR,MID,SIG = (df[x].values[:n] for x in ['o','h','l','c','ts','atr','mid',sig])
    LOW = df.l.values[:n]
    lab = labels(coin); sec = tf*60
    cash = 1000.0; fees = 0.0; pos = None; pend_in = False; pend_out = None; eqs = []; trades = []; misses = maker_fills = 0
    def sell(px, fx, why, i):
        nonlocal cash, fees, pos
        v = pos['qty']*px; cash += v*(1-fx); fees += v*fx
        trades.append(dict(entry_date=pd.to_datetime(pos['t'], unit='s'), exit_date=pd.to_datetime(TS[i], unit='s'), entry=pos['entry'], exit=px,
                           reason=why, net_pct=round(100*(v*(1-fx)/pos['stake']-1), 2), days=round((TS[i]-pos['t'])/86400+1, 1),
                           sig_regime=pos['reg'], low_since=pos['minlow'], exit_i=i, stop=pos['stop'], mid_at_exit=MID[i]))
        pos = None
    for i in range(first, n):
        if pend_out and pos:
            why, lim = pend_out
            if cost == 'maker' and why == 'mid':
                if H[i] >= lim and O[i] < lim: maker_fills += 1; sell(lim, 0.004, 'mid', i)
                elif O[i] >= lim: sell(O[i], 0.008, 'mid', i)          # gapped through: marketable -> taker
                else: misses += 1; pend_out = ('mid_miss', None)       # sell next open at taker
            else: sell(O[i], 0.008 if cost != 'opt' else 0.004, why if why != 'mid_miss' else 'mid', i)
        if pos is None: pend_out = None
        if pend_in:
            stake = cash*0.99; q = stake*(1-fe)/O[i]; cash -= stake; fees += stake*fe
            stop = O[i]-atr_k*ATR[i-1] if stop_mode == 'atr' else min(LOW[i-4:i])   # 'swing' = lowest low of the 4 days up to the signal day
            pos = dict(qty=q, entry=O[i], t=TS[i], stake=stake, stop=stop, reg=lab.get(TS[i-1]//86400*86400, 'chop'), minlow=L[i]); pend_in = False
        if pos:
            pos['minlow'] = min(pos['minlow'], L[i])
            if pend_out is None:
                if C[i] < pos['stop']: pend_out = ('stop_close', None)
                elif C[i] >= MID[i]: pend_out = ('mid', C[i])
        elif SIG[i] and i < n-1: pend_in = True
        eqs.append((TS[i], cash + (pos['qty']*C[i] if pos else 0)))
    if pos: sell(C[n-1], fe, 'window_end', n-1)
    E = pd.Series([x[1] for x in eqs], index=[x[0] for x in eqs]); E.iloc[-1] = cash
    return E, pd.DataFrame(trades), dict(fees=round(fees), misses=misses, maker_fills=maker_fills), df

def daily(E): r = E.pct_change(); r.iloc[0] = E.iloc[0]/1000-1; return r
def bh_series(coin, idx):
    d = bars(coin, 1440).set_index('ts').loc[idx]; pc = d.c.shift(); bh = d.c/pc-1; bh.iloc[0] = d.c.iloc[0]/d.o.iloc[0]-1; return bh
def reg_prev(coin, idx): return pd.Series(idx - 86400, index=idx).map(labels(coin)).fillna('chop').replace('warmup', 'chop')
def comp(x): return round(100*(np.prod(1+x)-1), 1)
def stats(r, rg, yr):
    eq = (1+r).cumprod(); net = round(100*(eq.iloc[-1]-1), 1); dd = round(100*(1-eq/eq.cummax()).max(), 1)
    o = dict(net=net, mtm_dd=dd, ret_dd=round(net/dd, 2) if dd else None)
    for g in ['bull', 'chop', 'bear']: o[g] = comp(r[rg == g])
    for y in [2018, 2022, 2024]: o[str(y)] = comp(r[yr == y]) if (yr == y).any() else None
    return o

def r1_r2():
    rows, allt, r2 = [], [], []
    for m, (c, a, b) in MARKETS.items():
        for cost in ['real', 'opt', 'maker']:
            E, t, x, df = run(c, a, b, cost)
            r = daily(E); rg = reg_prev(c, E.index).values; yr = pd.to_datetime(E.index, unit='s').year
            w = int((t.net_pct > 0).sum()) if len(t) else 0
            row = dict(market=m, ver='R1', cost=cost, trades=len(t), wins=w, losses=len(t)-w, stopouts=int((t.reason=='stop_close').sum()) if len(t) else 0,
                       avg_days=round(t.days.mean(), 1) if len(t) else 0, fees=x['fees'], maker_misses=x['misses'], maker_fills=x['maker_fills'], **stats(r, rg, yr))
            if len(t):  # leave-best-out (deciding trade)
                best = t.net_pct.max(); row['net_wo_best'] = round(100*(np.prod(1+t.net_pct/100*0.99)/(1+best/100*0.99)-1), 1)
                gross = (1+t.net_pct/100).prod()
            rows.append(row)
            if cost == 'real':
                bh = bh_series(c, E.index); rows.append(dict(market=m, ver='B&H', cost='-', **stats(bh, rg, yr)))
                exit_lab.run(c, a, b, fee=0.008, sfee=0.008); R = daily(exit_lab.LAST_E).reindex(E.index).fillna(0)
                rows.append(dict(market=m, ver='R13 (0.80%)', cost='real', **stats(R, rg, yr)))
                t['market'] = m
                # R2: did stop-outs later close >= BB mid within 20 days?
                C, MID = df.c.values, df.mid.values
                t['later_mid20'] = [bool((C[k+1:k+21] >= MID[k+1:k+21]).any()) if rr == 'stop_close' else None for k, rr in zip(t.exit_i, t.reason)]
                inm = r != 0
                r2.append(dict(market=m, corr_all=round(np.corrcoef(r, R)[0, 1], 2), corr_both_in=round(np.corrcoef(r[inm & (R != 0)], R[inm & (R != 0)])[0, 1], 2) if (inm & (R != 0)).sum() > 5 else None,
                               days_in_mkt=round(100*inm.mean()), r13_days_in=round(100*(R != 0).mean()), overlap_days=int((inm & (R != 0)).sum()),
                               chop_days=int((rg == 'chop').sum()), vetoed_signals=int(df.vetoed.values[(df.ts >= E.index[0]) & (df.ts <= E.index[-1])].sum()),
                               loss_sum_stops=round(t[t.reason=='stop_close'].net_pct.sum(), 1), loss_sum_all=round(t[t.net_pct < 0].net_pct.sum(), 1),
                               losers=int((t.net_pct < 0).sum()), stop_losers=int(((t.net_pct < 0) & (t.reason=='stop_close')).sum()),
                               stops_later_mid=int(t.later_mid20.fillna(False).astype(bool).sum())))
                allt.append(t)
    return pd.DataFrame(rows), pd.concat(allt), pd.DataFrame(r2)

def r3():
    rows = []
    for m, (c, a, b) in MARKETS.items():
        E, t, x, _ = run(c, a, b, 'real'); exit_lab.run(c, a, b, fee=0.008, sfee=0.008); E13 = exit_lab.LAST_E
        idx = E.index.intersection(E13.index)
        S = pd.DataFrame({'r13': daily(E13).reindex(idx).fillna(0), 'mr': daily(E).reindex(idx).fillna(0), 'bh': bh_series(c, idx)}, index=idx)
        rg = reg_prev(c, idx).values; yr = pd.to_datetime(idx, unit='s').year
        for name, w in {'R13 alone': {'r13': 1}, 'RSI-MR alone': {'mr': 1}, 'P50 R13+RSI-MR': {'r13': .5, 'mr': .5}, 'B&H': {'bh': 1}, 'C50 B&H+R13': {'bh': .5, 'r13': .5}}.items():
            P = portfolio(S, w); rows.append(dict(market=m, mix=name, **stats(daily(P), rg, yr)))
    D = pd.DataFrame(rows)
    def passes(mix):
        k = 0; det = []
        for m in MARKETS:
            a = D[(D.market==m)&(D.mix=='R13 alone')].iloc[0]; b = D[(D.market==m)&(D.mix==mix)].iloc[0]
            ok = (b.ret_dd > a.ret_dd) and (b.chop > a.chop) and (b.bull >= a.bull - 0.25*abs(a.bull)); k += ok
            det.append(f"{m}:{'P' if ok else 'F'}(rd {b.ret_dd}>{a.ret_dd}? side {b.chop}>{a.chop}? bull {b.bull}>={round(a.bull-0.25*abs(a.bull),1)}?)")
        return k, det
    return D, {mx: passes(mx) for mx in ['RSI-MR alone', 'P50 R13+RSI-MR', 'B&H', 'C50 B&H+R13']}

if __name__ == '__main__':
    pd.set_option('display.width', 300); pd.set_option('display.max_columns', 40)
    T, TR, R2 = r1_r2()
    T.to_csv(f'{OUT}/rsimr_R1_table.csv', index=False); TR.drop(columns=['exit_i']).to_csv(f'{OUT}/rsimr_R1_trades.csv', index=False); R2.to_csv(f'{OUT}/rsimr_R2_explain.csv', index=False)
    print(T.to_string()); print(R2.to_string())
    print(TR.groupby(['market', 'sig_regime']).net_pct.agg(['count', lambda s: (s > 0).sum(), 'mean', 'sum']).round(2).to_string())
    print(TR.groupby(['market', 'reason']).net_pct.agg(['count', 'mean', 'sum']).round(2).to_string())
    D, P = r3(); D.to_csv(f'{OUT}/rsimr_R3_table.csv', index=False); print(D.to_string())
    for k, v in P.items(): print(k, v[0], '/4', v[1])

def r4_and_4h():
    """R4 (conditional, triggered by R2): stop at the prior swing low (lowest low of signal day and 3 days before) vs 2xATR. Plus pre-stated 4h check of R1."""
    rows = []
    for m, (c, a, b) in MARKETS.items():
        for ver, kw in {'R1 2xATR': {}, 'R4 swing-low stop': dict(stop_mode='swing'), 'R1 4h check': dict(tf=240)}.items():
            for cost in ['real', 'opt']:
                E, t, x, _ = run(c, a, b, cost, **kw)
                if kw.get('tf') == 240: E = E[(E.index % 86400) == 72000]   # daily MTM at the 20:00 bar close
                E = E.groupby(E.index//86400*86400).last() if kw.get('tf') == 240 else E
                r = daily(E); rg = reg_prev(c, E.index).values; yr = pd.to_datetime(E.index, unit='s').year
                w = int((t.net_pct > 0).sum()) if len(t) else 0
                rows.append(dict(market=m, ver=ver, cost=cost, trades=len(t), wins=w, losses=len(t)-w, stopouts=int((t.reason=='stop_close').sum()),
                                 avg_stop_loss=round(t[t.reason=='stop_close'].net_pct.mean(), 1) if (t.reason=='stop_close').any() else None,
                                 fees=x['fees'], **stats(r, rg, yr)))
    return pd.DataFrame(rows)

def chart():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    T1 = pd.read_csv(f'{OUT}/rsimr_R1_table.csv'); T4 = pd.read_csv(f'{OUT}/rsimr_R4_4h_table.csv'); T3 = pd.read_csv(f'{OUT}/rsimr_R3_table.csv')
    fig, ax = plt.subplots(1, 4, figsize=(20, 5.5))
    for k, m in enumerate(MARKETS):
        bh = T3[(T3.market==m)&(T3.mix=='B&H')].iloc[0]; r13 = T3[(T3.market==m)&(T3.mix=='R13 alone')].iloc[0]
        r1 = T1[(T1.market==m)&(T1.ver=='R1')&(T1.cost=='real')].iloc[0]; r4 = T4[(T4.market==m)&(T4.ver=='R4 swing-low stop')&(T4.cost=='real')].iloc[0]
        p = T3[(T3.market==m)&(T3.mix=='P50 R13+RSI-MR')].iloc[0]
        bars_ = [('B&H', bh.net, f'DD {bh.mtm_dd:.0f}%', '#9a9a9a'), ('R13 ref', r13.net, f'DD {r13.mtm_dd:.0f}%', '#9a9a9a'),
                 ('R1 RSI-MR', r1.net, f'{int(r1.wins)}W/{int(r1.losses)}L {r1.avg_days}d 1d\nDD {r1.mtm_dd:.0f}%', '#d0d0d0'),
                 ('R4 swing stop', r4.net, f'{int(r4.wins)}W/{int(r4.losses)}L 1d\nDD {r4.mtm_dd:.0f}%', '#d0d0d0'),
                 ('R3 50/50 R13+MR', p.net, f'DD {p.mtm_dd:.0f}%', '#d0d0d0')]
        a = ax[k]; a.bar(range(5), [b[1] for b in bars_], color=[b[3] for b in bars_])
        for j, b in enumerate(bars_): a.text(j, b[1], f'{b[1]:+.0f}%\n{b[2]}', ha='center', va='bottom' if b[1] >= 0 else 'top', fontsize=8)
        a.set_xticks(range(5)); a.set_xticklabels([b[0] for b in bars_], rotation=20, fontsize=8); a.axhline(0, color='k', lw=.5)
        a.set_title(f'{m} {MARKETS[m][1][:4]}-{int(MARKETS[m][2][:4])-1} · 0.80%/side', fontsize=10); a.set_yscale('symlog', linthresh=100)
    fig.suptitle('DSX-RSI-MEAN-REVERSION (daily) — net % after realistic costs; no version kept (all gray)'); fig.tight_layout(); fig.savefig(f'{OUT}/rsimr_rounds.png', dpi=110)

if __name__ == '__main__':
    D4 = r4_and_4h(); D4.to_csv(f'{OUT}/rsimr_R4_4h_table.csv', index=False); print(D4.to_string()); chart()
