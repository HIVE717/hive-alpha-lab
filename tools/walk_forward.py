"""Walk-forward yearly folds (research/walk_forward.md, Study A). Frozen sleeves R13, G100, G50 vs B&H; one continuous run per coin,
sliced into calendar-year folds. usage: python3 walk_forward.py   -> ../cards/walk_forward_folds.csv, walk_forward_summary.csv"""
import numpy as np, pandas as pd
import exit_lab
from turtle_sim import bars
from regime import labels
WIN = {'BTC': ('2014-01-01', '2025-01-01'), 'ETH': ('2017-01-01', '2025-01-01'), 'SOL': ('2021-06-17', '2025-01-01')}

def sleeves(coin, a, b, fee):
    exit_lab.run(coin, a, b, fee=fee, sfee=0.008); E = exit_lab.LAST_E
    r13 = E.pct_change(); r13.iloc[0] = E.iloc[0]/1000 - 1
    d = bars(coin, 1440).set_index('ts').loc[E.index]
    pc = d.c.shift(); bh = d.c/pc - 1; bh.iloc[0] = d.c.iloc[0]/d.o.iloc[0] - 1
    lab = pd.Series(labels(coin)); prev = pd.Series(E.index - 86400, index=E.index).map(lab).fillna('chop').replace('warmup', 'chop')
    hold = (prev != 'bear').astype(float); h0 = hold.shift().fillna(0.0)
    gate = h0*(d.o/pc - 1).fillna(0) + hold*(d.c/d.o - 1) - fee*(hold - h0).abs()
    return pd.DataFrame({'R13': r13, 'BH': bh, 'G100': gate}, index=E.index)

def g50(S, fee):
    w = {'G100': .5, 'R13': .5}; v = {k: 500.0 for k in w}; out = []; qp = None
    for ts, row in S.iterrows():
        q = pd.to_datetime(ts, unit='s').to_period('Q')
        if qp is not None and q != qp:
            tot = sum(v.values()); turn = sum(abs(w[k]*tot - v[k]) for k in w)/2; v = {k: w[k]*tot*(1 - fee*turn/tot) for k in w}
        qp = q; v = {k: v[k]*(1 + row[k]) for k in w}; out.append(sum(v.values()))
    P = pd.Series(out, index=S.index); r = P.pct_change(); r.iloc[0] = P.iloc[0]/1000 - 1; return r

def comp(x): return 100*(np.prod(1 + x) - 1)
def dd(x): e = (1 + x).cumprod(); e = pd.concat([pd.Series([1.0]), e.reset_index(drop=True)]); return 100*(1 - e/e.cummax()).max()

if __name__ == '__main__':
    folds, summ = [], []
    for fee in [0.008, 0.004]:
        for coin, (a, b) in WIN.items():
            S = sleeves(coin, a, b, fee); S['G50'] = g50(S, fee).values
            yr = pd.to_datetime(S.index, unit='s').year
            for y in sorted(set(yr)):
                x = S[yr == y]
                row = dict(cost=fee, coin=coin, year=y, days=len(x))
                for k in ['BH', 'R13', 'G100', 'G50']: row[k] = round(comp(x[k]), 1); row[k+'_dd'] = round(dd(x[k]), 1)
                folds.append(row)
            F = pd.DataFrame([f for f in folds if f['cost'] == fee and f['coin'] == coin])
            Fs = F[F.days >= 180]   # full-ish folds for the verdict (SOL 2021 part-year excluded)
            for k in ['R13', 'G100', 'G50']:
                up = Fs[Fs.BH > 0]; cap = (up[k]/up.BH).median() if len(up) else np.nan
                wb, ws = Fs.BH.min(), Fs[k].min()
                a_ok = ws >= 0.5*wb if wb < 0 else True; b_ok = Fs[k].median() >= 0; c_ok = cap >= 0.5
                summ.append(dict(cost=fee, coin=coin, sleeve=k, folds=len(Fs), pos=int((Fs[k] > 0).sum()), beat_bh=int((Fs[k] > Fs.BH).sum()),
                    median=round(Fs[k].median(), 1), worst=round(ws, 1), bh_median=round(Fs.BH.median(), 1), bh_worst=round(wb, 1),
                    med_excess=round((Fs[k]-Fs.BH).median(), 1), bull_capture=round(cap, 2), worst_dd=Fs[k+'_dd'].max(), bh_worst_dd=Fs.BH_dd.max(),
                    a_bear=a_ok, b_median=b_ok, c_bull=c_ok, fold_robust=bool(a_ok and b_ok and c_ok)))
    pd.DataFrame(folds).to_csv('../cards/walk_forward_folds.csv', index=False)
    D = pd.DataFrame(summ); D.to_csv('../cards/walk_forward_summary.csv', index=False)
    pd.set_option('display.width', 300); print(pd.DataFrame(folds).to_string()); print(D.to_string())
