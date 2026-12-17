"""FTX-AWESOMEMACD chart (chart standard): net % at REALISTIC 0.80%, B&H then R1, R3, R4, per market, one row per timeframe."""
import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, os
OUT = os.path.dirname(os.path.abspath(__file__))
T = pd.concat([pd.read_csv(f'{OUT}/amacd_R1_R3_table.csv'), pd.read_csv(f'{OUT}/amacd_R4_table.csv')])
MK = ['BTC21', 'ETH21', 'SOL21', 'BTC14']; TF = ['1h', '4h', '1d']
fig, ax = plt.subplots(3, 4, figsize=(20, 13))
for i, tf in enumerate(TF):
    for j, m in enumerate(MK):
        a = ax[i, j]; x = T[(T.market == m) & (T.tf == tf)].set_index('round')
        vals = [x.bh.iloc[0]] + [x.loc[r, 'net_pct'] for r in ['R1', 'R3', 'R4']]
        labs = [f"B&H\n{x.bh.iloc[0]:+.0f}%\nDD {x.bh_dd.iloc[0]:.0f}%"] + \
               [f"{r}\n{x.loc[r,'net_pct']:+.0f}%\n{int(x.loc[r,'wins'])}W/{int(x.loc[r,'losses'])}L {x.loc[r,'avg_days']:.0f}d\nDD {x.loc[r,'mtm_dd']:.0f}%" for r in ['R1', 'R3', 'R4']]
        col = ['#888888', '#cccccc', '#cccccc', '#cccccc']
        a.bar(range(4), vals, color=col, edgecolor='#444'); a.set_xticks(range(4)); a.set_xticklabels(labs, fontsize=8)
        a.axhline(0, color='k', lw=.6); a.set_title(f'{m} {tf} — net % at 0.80%', fontsize=10)
fig.suptitle('FTX-AWESOMEMACD — development only (2021-24; BTC 2014-20), realistic 0.80%/side. Gray = B&H; light = tested versions (none adopted). DD = mark-to-market', fontsize=12)
fig.tight_layout(rect=[0, 0, 1, .96]); fig.savefig(f'{OUT}/amacd_rounds.png', dpi=90); print('ok')
