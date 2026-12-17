"""R13 follow-ups (research/r13_followups.md): Study A = F6 ATR-rising gate on chop-labelled signal days only; Study B = stop width 1.25/1.5/1.75/2.0 xATR.
Engine = chop_filter.run (exit_lab copy + entry mask). Development data only. usage: python3 r13_followups.py [count]"""
import os, sys, numpy as np, pandas as pd
from turtle_sim import bars, MARKETS
from regime import labels
import chop_filter as cf, exit_lab
OUT = os.path.join(os.path.dirname(__file__), '..', 'cards')
MK = ['BTC21', 'ETH21', 'SOL21', 'BTC14']
COSTS = {'0.40%': (0.004, 0.008), '0.80%': (0.008, 0.008)}

def regs(df, coin):
    return pd.Series((df.ts.values//86400)*86400).map(labels(coin)).fillna('chop').replace('warmup', 'chop').values

def bh(coin, start, end, fee):
    df = bars(coin, 1440); s, e = (int(pd.Timestamp(x, tz='UTC').timestamp()) for x in (start, end))
    first = max(int(np.searchsorted(df.ts.values, s)), 70); n = int(np.searchsorted(df.ts.values, e))
    C, TS = df.c.values, df.ts.values
    E = pd.Series(1000*(1-fee)*C[first:n]/C[first-1], index=TS[first:n]); E.iloc[-1] *= (1-fee)
    r = E.pct_change().fillna(E.iloc[0]/1000-1); rg = pd.Series(E.index-86400).map(labels(coin)).fillna('chop').replace('warmup', 'chop').values
    sp = {g: round(100*(np.prod(1+r[rg == g])-1)) for g in ['bull', 'chop', 'bear']}
    mdd = round(100*(1-E/E.cummax()).max(), 1); net = round(100*(E.iloc[-1]/1000-1), 1)
    yr = {y: round(100*(np.prod(1+x)-1)) for y, x in r.groupby(pd.to_datetime(r.index, unit='s').year)}
    return dict(trades=1, wins=int(net > 0), losses=int(net <= 0), stops=0, fees=None, net_pct=net, mtm_dd=mdd, ret_dd=round(net/mdd, 2),
                bull=sp['bull'], side=sp['chop'], bear=sp['bear'], avg_days=None, y2022=yr.get(2022), y2024=yr.get(2024))

def count():
    """L-033 detectability: R13 base events per market (signal-day regime of each entry)."""
    rows = []
    for m in MK:
        c, a, b = MARKETS[m]; df = cf.indicators(c); rg = regs(df, c)
        s, tl = cf.run(c, a, b, np.ones(len(df), bool))
        d = pd.Series(df.ts.values, index=pd.to_datetime(df.ts.values, unit='s').date)
        idx = {dt: i for i, dt in enumerate(pd.to_datetime(df.ts.values, unit='s').date)}
        sig = [idx[pd.Timestamp(t).date()] - 1 for t in tl.entry_date]  # entry = next open after signal day
        tl = tl.assign(sig_reg=[rg[i] for i in sig], atr_up=[bool(df.atr.values[i] > df.atr.values[i-10]) for i in sig])
        ch = tl[tl.sig_reg == 'chop']
        rows.append(dict(market=m, trades=len(tl), stopouts=int((tl.reason == 'stop_loss').sum()), losers=int((tl.net_pct <= 0).sum()),
                         loser_pp=round(tl[tl.net_pct <= 0].net_pct.sum(), 1), chop_entries=len(ch), chop_stopouts=int((ch.reason == 'stop_loss').sum()),
                         chop_losers=int((ch.net_pct <= 0).sum()), chop_winners=int((ch.net_pct > 0).sum()), chop_atr_flat=int((~ch.atr_up).sum()),
                         chop_atr_flat_losers=int(((~ch.atr_up) & (ch.net_pct <= 0)).sum()), chop_atr_flat_winners=int(((~ch.atr_up) & (ch.net_pct > 0)).sum()),
                         chop_atr_flat_winner_pp=round(ch[(~ch.atr_up) & (ch.net_pct > 0)].net_pct.sum(), 1),
                         stops_within_1p5_of_2atr='see study B'))
    d = pd.DataFrame(rows); d.to_csv(f'{OUT}/r13_followups_event_counts.csv', index=False); print(d.to_string()); return d

def main():
    rows = []; trades = []
    for m in MK:
        c, a, b = MARKETS[m]; df = cf.indicators(c); rg = regs(df, c)
        atr_up = (df.atr > df.atr.shift(10)).values; ones = np.ones(len(df), bool)
        ref, _ = exit_lab.run(c, a, b)
        V = {('A', 'R13 base'): (ones, 2.0), ('A', 'F6-all (chop lab)'): (atr_up, 2.0), ('A', 'F6-chop-only'): ((rg != 'chop') | atr_up, 2.0),
             ('B', 'stop 1.25xATR'): (ones, 1.25), ('B', 'stop 1.5xATR'): (ones, 1.5), ('B', 'stop 1.75xATR'): (ones, 1.75), ('B', 'R13 base'): (ones, 2.0)}
        base_tl = None
        for cost, (f, sf) in COSTS.items():
            rows.append(dict(study='AB', market=m, ver='Buy & hold', cost=cost, **bh(c, a, b, f)))
            for (st, v), (x, k) in V.items():
                s, tl = cf.run(c, a, b, x, atr_k=k, fee=f, sfee=sf)
                if v == 'R13 base' and cost == '0.40%':
                    assert (s['net_pct'], s['mtm_dd'], s['trades']) == (ref['net_pct'], ref['mtm_dd'], ref['trades']), ('base mismatch', m, s, ref)
                    base_tl = tl
                rm = cf.removed(base_tl, tl) if (cost == '0.40%' and st == 'A') else {}
                rows.append(dict(study=st, market=m, ver=v, cost=cost, **s, **rm))
                if cost == '0.40%': trades.append(tl.assign(market=m, ver=v, study=st))
    d = pd.DataFrame(rows); d.to_csv(f'{OUT}/r13_followups_table.csv', index=False)
    pd.concat(trades).to_csv(f'{OUT}/r13_followups_trades.csv', index=False)
    pd.set_option('display.width', 320); pd.set_option('display.max_columns', 40)
    print(d.drop(columns=[x for x in ['study'] if x in d]).to_string())
    return d


def charts():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    d = pd.read_csv(f'{OUT}/r13_followups_table.csv'); d = d[d.cost == '0.40%']
    for st, vers in {'A': ['Buy & hold', 'R13 base', 'F6-all (chop lab)', 'F6-chop-only'],
                     'B': ['Buy & hold', 'R13 base', 'stop 1.25xATR', 'stop 1.5xATR', 'stop 1.75xATR']}.items():
        fig, ax = plt.subplots(2, 4, figsize=(22, 10))
        for j, m in enumerate(MK):
            x = d[(d.market == m) & (d.study.isin([st, 'AB']))].drop_duplicates('ver').set_index('ver').loc[vers]
            col = ['#9e9e9e', '#1f77b4'] + ['#c7c7c7']*(len(vers)-2)
            a = ax[0, j]; a.bar(range(len(vers)), x.net_pct, color=col); a.set_xticks(range(len(vers))); a.set_xticklabels(vers, rotation=20, fontsize=8)
            for k, (v, r) in enumerate(x.iterrows()):
                lab = f"{r.net_pct:+.0f}%\nW/L {int(r.wins)}/{int(r.losses)}\n{'' if pd.isna(r.avg_days) else f'{r.avg_days:.0f}d '}1d\nDD {r.mtm_dd:.0f}%"
                a.text(k, r.net_pct, lab, ha='center', va='bottom', fontsize=7)
            a.set_title(f'{m} net after 0.40% costs (daily)'); a.margins(y=0.35)
            b = ax[1, j]; w = 0.8/len(vers)
            for k, v in enumerate(vers):
                b.bar(np.arange(3)+k*w, x.loc[v, ['bull', 'side', 'bear']].astype(float), w, label=v, color=col[k] if k < 2 else plt.cm.Greys(0.3+0.2*k))
            b.set_xticks(np.arange(3)+0.4-w/2); b.set_xticklabels(['bull days', 'sideways days', 'bear days']); b.axhline(0, color='k', lw=0.5)
            b.set_yscale('symlog'); b.set_title(f'{m} return by market type (%)', fontsize=9)
            if j == 0: b.legend(fontsize=7)
        fig.suptitle(f'R13 follow-up Study {st} — development only (no 2025/2026). Gray = B&H, blue = R13 (frozen), light = tested variants (none adopted)')
        fig.tight_layout(); fig.savefig(f'{OUT}/r13_followups_study{st}.png', dpi=90); plt.close(fig)
    print('charts ok')

if __name__ == '__main__':
    {"count": count, "charts": charts}.get((sys.argv[1:] or ["main"])[0], main)()  # main writes table; then run charts
