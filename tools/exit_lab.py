"""Exit Lab (research/exit_lab.md): R13 entries with alternative exits. Cash-based accounting (identical to regime_sim for full exits),
mark-to-market daily equity, market-type split. usage: python3 exit_lab.py"""
import numpy as np, pandas as pd
from turtle_sim import bars, worst_fill, MARKETS
from regime import labels
FEE, SFEE = 0.004, 0.008
def run(coin, start, end, atr_k=2.0, tp=None, tp_share=1.0, be_atr=None, trail_k=None, long_ok=('bull','chop'), fee=FEE, sfee=SFEE):
    df = bars(coin, 1440).copy()
    tr = np.maximum(df.h-df.l, np.maximum((df.h-df.c.shift()).abs(), (df.l-df.c.shift()).abs())); df['atr'] = tr.rolling(14).mean()
    df['h20'] = df.h.rolling(20).max().shift(1); df['l10'] = df.l.rolling(10).min().shift(1)
    reg = pd.Series((df.ts.values//86400)*86400).map(labels(coin)).fillna('chop').replace('warmup','chop').values
    s, e = int(pd.Timestamp(start, tz='UTC').timestamp()), int(pd.Timestamp(end, tz='UTC').timestamp())
    first = max(int(np.searchsorted(df.ts.values, s)), 70); n = int(np.searchsorted(df.ts.values, e))
    O,H,L,C,V,TS,ATR = (df[x].values[:n] for x in ['o','h','l','c','v','ts','atr']); H20, L10 = df.h20.values[:n], df.l10.values[:n]
    ent = (C > H20) & (V > 0) & np.isin(reg[:n], list(long_ok))
    cash = 1000.0; fees = 0.0; pos = None; pend_in = pend_out = False; eqs = []; trades = []; stops = tps = 0
    def sell(frac_of_qty, px, fx, why):
        nonlocal cash, fees, pos
        q = pos['qty']*frac_of_qty; cash += q*px*(1-fx); fees += q*px*fx; pos['qty'] -= q; pos['proceeds'] += q*px*(1-fx)
        if pos['qty'] <= 1e-12 or frac_of_qty >= 0.999:
            trades.append(dict(entry_date=pd.to_datetime(pos['t'],unit='s').date(), exit_date=pd.to_datetime(TS[i],unit='s').date(), reason=why,
                               net_pct=round(100*(pos['proceeds']/pos['stake']-1),2))); pos = None
    for i in range(first, n):
        if pend_out and pos: sell(1.0, O[i], fee, 'exit_signal')
        pend_out = False
        if pend_in:
            stake = cash*0.99; q = stake*(1-fee)/O[i]; cash -= stake; fees += stake*fee
            pos = dict(qty=q, entry=O[i], t=TS[i], stake=stake, proceeds=0.0, stop=O[i]-atr_k*ATR[i-1], hic=O[i], tp_done=False); pend_in = False
        if pos:
            if L[i] <= pos['stop']:
                st = pos['stop']; px = min(O[i], st)
                if px == st: px = worst_fill(coin, TS[i], TS[i]+86400, st, 'long')
                stops += 1; sell(1.0, px, sfee, 'stop_loss')
            elif tp and not pos['tp_done'] and H[i] >= pos['entry']*(1+tp):
                px = max(O[i], pos['entry']*(1+tp)); tps += 1
                if tp_share >= 0.999: sell(1.0, px, fee, 'take_profit')
                else: sell(tp_share, px, fee, 'partial_tp'); pos['tp_done'] = True; pos['stop'] = max(pos['stop'], pos['entry'])
        if pos:
            pos['hic'] = max(pos['hic'], C[i])
            if be_atr and C[i] >= pos['entry'] + be_atr*ATR[i]: pos['stop'] = max(pos['stop'], pos['entry'])
            if trail_k: pos['stop'] = max(pos['stop'], pos['hic'] - trail_k*ATR[i])
            if C[i] < L10[i]: pend_out = True
        elif ent[i] and i < n-1: pend_in = True
        eqs.append((TS[i], cash + (pos['qty']*C[i] if pos else 0)))
    if pos: i = n-1; sell(1.0, C[-1], fee, 'window_end')
    E = pd.Series([x[1] for x in eqs], index=[x[0] for x in eqs]); E.iloc[-1] = cash
    global LAST_E; LAST_E = E
    r = E.pct_change().fillna(E.iloc[0]/1000-1); rg = pd.Series(E.index - 86400).map(labels(coin)).fillna('chop').replace('warmup','chop').values
    split = {g: round(100*(np.prod(1+r[rg == g])-1)) for g in ['bull','chop','bear']}
    tl = pd.DataFrame(trades); w = int((tl.net_pct > 0).sum()) if len(tl) else 0
    mdd = round(100*(1-E/E.cummax()).max(), 1); net = round(100*(cash/1000-1), 1)
    return dict(trades=len(tl), wins=w, losses=len(tl)-w, stops=stops, tps=tps, fees=round(fees), net_pct=net, mtm_dd=mdd,
                ret_dd=round(net/mdd, 2) if mdd else None, bull=split['bull'], side=split['chop'], bear=split['bear']), tl
V = {'R13 base': {}, 'X1a TP +10%': dict(tp=0.10), 'X1b TP +20%': dict(tp=0.20), 'X1c TP +30%': dict(tp=0.30),
     'X2 half at +15%': dict(tp=0.15, tp_share=0.5), 'X3a stop 1.0xATR': dict(atr_k=1.0), 'X3b stop 1.5xATR': dict(atr_k=1.5),
     'X4 breakeven': dict(be_atr=1.0), 'X5 trail 3xATR': dict(trail_k=3.0)}
if __name__ == '__main__':
    rows = []
    for m in ['BTC21','ETH21','SOL21','BTC14']:
        c, a, b = MARKETS[m]
        for v, kw in V.items():
            s, _ = run(c, a, b, **kw); rows.append(dict(market=m, ver=v, **s))
    d = pd.DataFrame(rows); d.to_csv('../cards/exit_lab_table.csv', index=False); pd.set_option('display.width', 250); print(d.to_string())
    base = d[d.ver=='R13 base'].set_index('market').ret_dd
    wins = d[d.ver!='R13 base'].assign(better=lambda x: x.ret_dd > x.market.map(base)).groupby('ver').better.sum()
    print('\nmarkets (of 4) where ret/DD beats R13:'); print(wins.to_string())
