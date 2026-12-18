"""Supertrend FT-03 R1 baseline grid + R2 explain tables (development 2021-2024 only)."""
import numpy as np, pandas as pd
from supertrend_sim import run
MK = {'BTC': '2021-01-01', 'ETH': '2021-01-01', 'SOL': '2021-06-17'}; END = '2025-01-01'
TFN = {1440: '1d', 240: '4h', 60: '1h'}
rows = []; tls = []
for c, a in MK.items():
    for tf in TFN:
        for fee in [0.004, 0.008]:
            s, tl = run(c, tf, a, END, fee=fee, stop_fee=max(0.008, fee))
            s.update(round='R1', fee=fee, tfn=TFN[tf]); rows.append(s)
            if fee == 0.004: tls.append(tl.assign(coin=c, tf=TFN[tf]))
df = pd.DataFrame(rows).fillna(0)
cols = ['round','coin','tfn','fee','trades','wins','losses','breakeven','avg_days','gross','fees','net_pct','mdd_pct','ret_dd','bh_pct','bh_dd',
        'exit_roi','exit_exit_signal','exit_trailing_stop','exit_stop_loss','exit_window_end']
for x in cols:
    if x not in df: df[x] = 0
df[cols].to_csv('../cards/supertrend_R1_table.csv', index=False)
T = pd.concat(tls); T.to_csv('../cards/supertrend_R1_trades.csv', index=False)
pd.set_option('display.width', 250); print(df[cols].to_string())
# ---- R2 explain
T['yr'] = pd.to_datetime(T.entry_time).dt.year
T['kind'] = np.where(T.net_pct >= 0.1, 'win', np.where(T.net_pct.abs() < 0.1, 'breakeven', 'loss'))
print('\nR2a by exit reason'); r2a = T.groupby(['coin','tf','reason']).net_pct.agg(['count','mean','sum']).round(2); print(r2a.to_string())
print('\nR2b by regime at signal'); r2b = T.groupby(['tf','regime']).net_pct.agg(['count','mean','sum']).round(2); print(r2b.to_string())
print('\nR2c by year'); r2c = T.groupby(['tf','yr']).net_pct.agg(['count','mean','sum']).round(2); print(r2c.to_string())
print('\nR2d win/loss size'); r2d = T.groupby(['tf','kind']).net_pct.agg(['count','mean']).round(2); print(r2d.to_string())
# MISSES: big up-moves (from Turtle R7 list) - share of move days with a Supertrend position, and captured %
mv = pd.read_csv('../cards/turtle_R7_missed_moves.csv'); out = []
for _, m in mv.iterrows():
    s0, p0 = pd.Timestamp(m.start), pd.Timestamp(m.peak) + pd.Timedelta(days=1)
    for tf in ['1d','4h','1h']:
        t = T[(T.coin == m.mkt) & (T.tf == tf) & (T.exit_time > s0) & (T.entry_time < p0)]
        held = float(((t.exit_time.clip(upper=p0) - t.entry_time.clip(lower=s0)).dt.total_seconds()/86400).clip(lower=0).sum())
        cap = np.prod(1 + t.net_pct/100) - 1 if len(t) else 0.0
        out.append(dict(mkt=m.mkt, start=m.start, peak=m.peak, move_pct=m.move_pct, days=m.days, tf=tf, trades=len(t),
                        held_share=round(held/max(m.days,1),2), st_compound_pct=round(100*cap,1), turtle_captured_pct=m.captured_pct))
mm = pd.DataFrame(out); mm.to_csv('../cards/supertrend_R2_moves.csv', index=False)
print('\nR2e big up-moves: Supertrend compounded return inside the move vs move size')
print(mm.groupby('tf')[['held_share','st_compound_pct','move_pct']].median().to_string())
print(mm[mm.tf=='1d'].to_string())
# ROI cap: how far did price run in the 10 days after each ROI exit (1d trades)
from turtle_sim import bars
res = []
for c in MK:
    d = bars(c, 1440); ts = pd.to_datetime(d.ts, unit='s')
    for _, t in T[(T.coin == c) & (T.tf == '1d') & (T.reason == 'roi')].iterrows():
        j = int(np.searchsorted(ts.values, t.exit_time.to_datetime64()))
        if j < len(d): res.append(100*(d.h.values[j:j+10].max()/t.exit - 1))
print('\nR2f 1d ROI exits: median max run-up in next 10 days %.1f%%, share > +10%%: %.0f%%' % (np.median(res), 100*np.mean(np.array(res) > 10)))
# contexts: ROI cap — how far did price run after ROI exits (next 10 days max high vs exit)
