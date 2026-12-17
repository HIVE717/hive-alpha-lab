"""HIVE Alpha — round comparison chart in the RUNBOOK chart standard (one PNG per market).
Bars in order: Buy & hold, R1 original, then rounds in round order. Each bar labelled: net %, W/L, avg days held, timeframe.
Colors: Buy & hold gray; kept/leader blue (leader darker); original and dropped light gray.
usage: python3 round_chart.py spec.csv OUT_DIR
  spec.csv columns: chart,title,order,label,net_pct,wins,losses,avg_days,tf,status,note
  status in {bh, original, kept, leader, dropped}; one PNG per distinct 'chart' value (OUT_DIR/<chart>.png).
Import: from round_chart import chart; chart(title, rows, out_png, note='')"""
import sys, os, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt

COL = {'bh': '#8C8C8C', 'original': '#D3D3D3', 'dropped': '#D3D3D3', 'kept': '#5B8FD9', 'leader': '#1F5FBF'}
INK, MUTED, GRID = '#222222', '#666666', '#E6E6E6'

def fmt(v):
    return f'{v:+,.0f}%' if abs(v) >= 10 else f'{v:+.1f}%'

def chart(title, rows, out, note=''):
    rows = list(rows); n = len(rows)
    fig, ax = plt.subplots(figsize=(10, 0.55*n + 1.9), dpi=150)
    y = list(range(n))[::-1]
    vals = [r['net_pct'] for r in rows]
    ax.barh(y, vals, color=[COL.get(r['status'], '#D3D3D3') for r in rows], height=0.62, edgecolor='white', linewidth=2, zorder=2)
    lo, hi = min(0, min(vals)), max(0, max(vals)); span = (hi - lo) or 1
    ax.set_xlim(lo - 0.04*span, hi + 0.62*span)
    for yi, r in zip(y, rows):
        wl = '' if r['status'] == 'bh' or pd.isna(r.get('wins')) else f"  ·  {int(r['wins'])}W/{int(r['losses'])}L"
        dd = '' if pd.isna(r.get('avg_days')) or r['status'] == 'bh' else f"  ·  {r['avg_days']:.1f}d avg"
        txt = f"{fmt(r['net_pct'])}{wl}{dd}  ·  {r['tf']}"
        x = max(r['net_pct'], 0)   # labels always sit right of the bar end (or of zero for losses) so they never hit the row names
        ax.text(x + 0.012*span, yi, txt, va='center', ha='left', fontsize=8.5, color=INK, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels([r['label'] for r in rows], fontsize=9, color=INK)
    ax.axvline(0, color='#999999', lw=1, zorder=4)
    ax.grid(axis='x', color=GRID, zorder=0); ax.set_axisbelow(True)
    for s in ['top', 'right', 'left']: ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color('#BBBBBB'); ax.tick_params(axis='x', colors=MUTED, labelsize=8); ax.tick_params(axis='y', length=0)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:,.0f}%'))
    ax.set_xlabel('Net return after costs', color=MUTED, fontsize=9)
    ax.set_title(title, loc='left', fontsize=12, color=INK, fontweight='bold', pad=26)
    leg = [plt.Rectangle((0,0),1,1,color=COL[k]) for k in ['bh','original','kept','leader']]
    ax.legend(leg, ['Buy & hold', 'Original / dropped', 'Kept', 'Leader'], loc='lower left', fontsize=8, frameon=False, ncol=4,
              bbox_to_anchor=(0, 1.0), borderaxespad=0.2, handlelength=1.2)
    if note: fig.text(0.01, 0.01, note, fontsize=7.5, color=MUTED, ha='left', va='bottom', wrap=True)
    fig.tight_layout(rect=(0, 0.06 if note else 0, 1, 1))
    fig.savefig(out, facecolor='white'); plt.close(fig)
    return out

if __name__ == '__main__':
    spec = pd.read_csv(sys.argv[1]); outd = sys.argv[2] if len(sys.argv) > 2 else '.'
    for name, g in spec.groupby('chart', sort=False):
        g = g.sort_values('order')
        print(chart(g.title.iloc[0], g.to_dict('records'), os.path.join(outd, f'{name}.png'), g.note.dropna().iloc[0] if g.note.notna().any() else ''))
