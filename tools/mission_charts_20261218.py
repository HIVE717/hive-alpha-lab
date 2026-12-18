"""Charts for cards LONG-1 and SHORT-B (RUNBOOK chart standard). usage: python3 mission_charts_20261218.py"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from round_chart import chart, COL
C = os.path.join(os.path.dirname(__file__), '..', 'cards')
T = pd.read_csv(f'{C}/long1_table.csv'); EW = pd.read_csv(f'{C}/long1_ew.csv'); TL = pd.read_csv(f'{C}/long1_trades.csv')
NAME = {'BH': 'Buy & hold', 'R13': 'R13 (PAPER)', 'G100': 'G100 gated core', 'G50': 'G50 (baseline sleeve)', 'LONG1': 'LONG-1 bull capture'}
ST = {'BH': 'bh', 'R13': 'original', 'G100': 'original', 'G50': 'kept', 'LONG1': 'dropped'}
for coin in ['BTC', 'ETH', 'SOL']:
    x = T[(T.cost == 0.008) & (T.coin == coin)].set_index('sleeve'); rows = []
    for k in ['BH', 'R13', 'G100', 'G50', 'LONG1']:
        r = x.loc[k]; rows.append(dict(label=f"{NAME[k]} · DD {r.mtm_dd:.0f}%", net_pct=r.net, status=ST[k], tf='1d',
                                       wins=r.get('wins', np.nan), losses=r.get('losses', np.nan), avg_days=r.get('avg_days', np.nan)))
    chart(f'LONG-1 · {coin} {x.window.iloc[0]} · 0.80% per side (development)', rows, f'{C}/long1_{coin}.png',
          note='Status colours: B&H gray; G50 = baseline sleeve (blue); LONG-1 FAILED (light gray). DD = mark-to-market max drawdown. W/L only for LONG-1.')
e = EW[(EW.cost == 0.008) & (EW.universe == 'BTC+ETH+SOL 2021-24')].set_index('portfolio')
t = TL[(TL.cost == 0.008) & (pd.to_datetime(TL.entry_date) >= '2021-06-17')]
rows = []
for k in ['BH', 'R13', 'G100', 'G50', 'LONG1']:
    r = e.loc['EW-'+k]; lab = f"EW-{NAME[k].split(' (')[0]} · ret/DD {r.ret_dd:.2f} · DD {r.mtm_dd:.0f}%"
    rows.append(dict(label=lab, net_pct=r.net, status=ST[k], tf='1d', wins=int((t.net_pct > 0).sum()) if k == 'LONG1' else np.nan,
                     losses=int((t.net_pct <= 0).sum()) if k == 'LONG1' else np.nan, avg_days=t.days.mean() if k == 'LONG1' else np.nan))
chart('LONG-1 · equal-weight BTC+ETH+SOL 2021-08-26..2024 · 0.80%/side', rows, f'{C}/long1_EW.png',
      note='Pass rule 1: EW-LONG-1 ret/DD must beat EW-G50 (5.45). It does not (4.05) -> FAIL. Breadth 2/10 (needed 6/10) -> FAIL.')
# SHORT-B: one chart per bear cell + combined owner figure
S = pd.read_csv(f'{C}/shortb_cells.csv')
VER = [('B&H (long)', 'Buy & hold (long)', 'bh'), ('R12 bear breakdown short (carry)', 'R12 short (old, closed-trade DD)', 'original'),
       ('SHORT-B 1x', 'SHORT-B 1x', 'dropped'), ('SHORT-B 2x', 'SHORT-B 2x guardrail model', 'dropped')]
for cell, g in S.groupby('cell', sort=False):
    g = g.set_index('version'); rows = []
    for v, lab, st in VER:
        r = g.loc[v]; rows.append(dict(label=f'{lab} · DD {r.mtm_dd:.0f}%', net_pct=r.net, status=st, tf='1d', wins=r.wins, losses=r.losses, avg_days=r.avg_days))
    chart(f'SHORT-B · {cell} · 0.80%/side + 0.03%/day carry (research only)', rows, f"{C}/shortb_{cell.replace(' ', '_')}.png",
          note='SHORT-B FAILED its pre-registered rules (b) full-window SOL, (d) breadth 1/10, (e) ex-best 3/6. Research only, never PAPER/LIVE.')
# combined owner figure (Telegram)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 6.2), dpi=130, gridspec_kw=dict(width_ratios=[1, 1.5]))
ks = ['BH', 'G50', 'G100', 'R13', 'LONG1']; cols = ['#8C8C8C', '#1F5FBF', '#5B8FD9', '#D3D3D3', '#E07A5F']
v = [e.loc['EW-'+k].net for k in ks]; a1.bar(range(5), v, color=cols)
for i, k in enumerate(ks):
    r = e.loc['EW-'+k]; a1.text(i, r.net + 4, f"{r.net:+.0f}%\nDD {r.mtm_dd:.0f}%\nret/DD {r.ret_dd:.2f}", ha='center', va='bottom', fontsize=8.5)
a1.set_xticks(range(5)); a1.set_xticklabels(['EW B&H', 'EW-G50\n(baseline)', 'EW-G100', 'EW-R13', 'EW-LONG-1'], fontsize=9); a1.set_ylim(0, max(v)*1.45)
a1.set_title('LONG-1 bull capture: FAIL\nBTC+ETH+SOL 2021-08-26..2024, 0.80%/side', loc='left', fontsize=11, fontweight='bold')
cells = list(dict.fromkeys(S.cell)); w = 0.26
for j, (vv, lab, colr) in enumerate([('B&H (long)', 'Buy & hold (long)', '#8C8C8C'), ('R12 bear breakdown short (carry)', 'R12 short (old)', '#D3D3D3'), ('SHORT-B 1x', 'SHORT-B 1x', '#E07A5F')]):
    y = [S[(S.cell == c) & (S.version == vv)].net.iloc[0] for c in cells]; a2.bar(np.arange(6) + (j-1)*w, y, w, color=colr, label=lab)
    for i, yy in enumerate(y): a2.text(i + (j-1)*w, yy + (2 if yy >= 0 else -2), f'{yy:+.0f}', ha='center', va='bottom' if yy >= 0 else 'top', fontsize=7.5)
a2.axhline(0, color='#999', lw=1); a2.set_xticks(range(6)); a2.set_xticklabels(cells, fontsize=9); a2.legend(frameon=False, fontsize=8.5, loc='upper right')
a2.set_ylim(-110, 110)
a2.set_title('SHORT-B bear-regime short: FAIL (research only)\nnet % per bear stretch, 0.80%/side + carry, 1x', loc='left', fontsize=11, fontweight='bold')
for a in (a1, a2):
    for s in ['top', 'right']: a.spines[s].set_visible(False)
    a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda q, _: f'{q:,.0f}%'))
fig.text(0.01, 0.01, 'Development data only (BTC 2014-24, ETH 2017-24, SOL 2021-24). 2025/2026 untouched. SHORT-B 2x guardrail model: SOL 2022 lost its margin (-98%) on one 1-minute wick in the FTX week (+81% without it).', fontsize=8, color='#666')
fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(f'{C}/mission_20261218_summary.png', facecolor='white')
print('ok')
