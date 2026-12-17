"""Supertrend R3 (no ROI), R4 (R3 + 2xATR stop, Turtle ingredient), R5 (R4 + skip-bear regime gate, Turtle R13 ingredient). Dev 2021-2024 only."""
import pandas as pd
from supertrend_sim import run
MK = {'BTC': '2021-01-01', 'ETH': '2021-01-01', 'SOL': '2021-06-17'}; END = '2025-01-01'; TFN = {1440: '1d', 240: '4h', 60: '1h'}
V = {'R1': {}, 'R3': dict(use_roi=False), 'R4': dict(use_roi=False, atr_k=2.0), 'R5': dict(use_roi=False, atr_k=2.0, long_ok={'bull','chop'})}
rows = []; tls = []
for c, a in MK.items():
    for tf in TFN:
        for fee in (0.004, 0.008):
            for v, kw in V.items():
                s, tl = run(c, tf, a, END, fee=fee, stop_fee=max(0.008, fee), **kw)
                s.update(round=v, tfn=TFN[tf], fee=fee); rows.append(s)
                if fee == 0.004 and v != 'R1': tls.append(tl.assign(coin=c, tf=TFN[tf], round=v))
df = pd.DataFrame(rows).fillna(0)
cols = ['round','coin','tfn','fee','trades','wins','losses','breakeven','avg_days','gross','fees','net_pct','mdd_pct','ret_dd','bh_pct','exit_exit_signal','exit_trailing_stop','exit_stop_loss','exit_roi']
for x in cols:
    if x not in df: df[x] = 0
df[cols].to_csv('../cards/supertrend_R3_R5_table.csv', index=False)
pd.concat(tls).to_csv('../cards/supertrend_R3_R5_trades.csv', index=False)
pd.set_option('display.width', 250)
p = df[df.fee == 0.004].pivot_table(index=['coin','tfn'], columns='round', values='net_pct', sort=False); print('NET 0.40%\n', p.to_string())
print('DD 0.40%\n', df[df.fee == 0.004].pivot_table(index=['coin','tfn'], columns='round', values='mdd_pct', sort=False).to_string())
print('NET 0.80%\n', df[df.fee == 0.008].pivot_table(index=['coin','tfn'], columns='round', values='net_pct', sort=False).to_string())
print(df[(df.fee == 0.004)][['round','coin','tfn','trades','wins','losses','avg_days','net_pct','mdd_pct','bh_pct','exit_exit_signal','exit_trailing_stop','exit_stop_loss']].to_string())
