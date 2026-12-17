"""HIVE Alpha — PAPER/shadow of the GATED CORE (G100) and the G50 mix (50% gated core + 50% Turtle R13), live Kraken prices, fake money, no keys.
Spec (pre-stated 2026-12-17, per REVIEW-G50 conditions):
- G100 sleeve per coin, fake $1,000: holds the coin when the PREVIOUS completed day's regime (SMA200 rule) is not bear; otherwise cash.
  Switches at the next daily open (00:00 UTC = the label day's close instant; idealised, so slippage open-vs-prior-close is LOGGED). 0.40% per switch.
- G50: quarterly-rebalanced 50/50 mix of the G100 sleeve's and the R13 PAPER sleeve's daily mark-to-market returns (alpha/paper/r13_daily.csv), started
  2026-12-16. Same approximation as the backtest: cash rebalanced into R13 mid-trade earns R13's return with no extra fee (documented, small).
  Both sleeves hold the same coin, so combined exposure can be 0-100% of the mix.
- Mechanics test only: no performance claims; G100 runs beside G50 so the filter's share of any result is visible.
Files: alpha/paper/gated_state.json, gated_daily.csv, g50_daily.csv. usage: python3 alpha/tools/shadow_gated.py [--no-notify | --replay]"""
import json, sys, pathlib, subprocess, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shadow_r13 import kraken, indicators, PAIRS
A = pathlib.Path(__file__).resolve().parents[1]; P = A / 'paper'; FEE = 0.004

def step(st, d, i, log=None):
    r = d.iloc[i]; prev = d.iloc[i-1]; want = prev.regime != 'bear'; day = pd.to_datetime(r.ts, unit='s').date().isoformat()
    slip = 0.0
    if want != st['hold']:
        slip = round(100*(r.o/prev.c - 1), 4)
        if want: st['qty'] = st['cash']*(1-FEE)/r.o; st['cash'] = 0.0
        else: st['cash'] = st['qty']*r.o*(1-FEE); st['qty'] = 0.0
        st['hold'] = want
        if log: log(dict(date=day, action='BUY' if want else 'SELL', price=r.o, open_vs_prev_close_pct=slip))
    eq = st['cash'] + st['qty']*r.c; st['last_ts'] = int(r.ts)
    return dict(date=day, close=r.c, regime_prev=prev.regime, holding=bool(st['hold']), equity=round(eq, 2), switch_slip_pct=slip)

def g50(coin):
    """Quarterly-rebalanced 50/50 of the two PAPER sleeves' daily returns."""
    try:
        r13 = pd.read_csv(P/'r13_daily.csv'); gd = pd.read_csv(P/'gated_daily.csv')
    except FileNotFoundError: return None
    a = r13[r13.coin == coin].drop_duplicates('date', keep='last').set_index('date').equity_mtm
    b = gd[gd.coin == coin].drop_duplicates('date', keep='last').set_index('date').equity
    j = pd.concat([a, b], axis=1, keys=['r13', 'gate']).dropna()
    if len(j) == 0: return None
    ra = j.r13.pct_change().fillna(j.r13.iloc[0]/1000-1); rb = j.gate.pct_change().fillna(j.gate.iloc[0]/1000-1)
    v = {'r13': 500.0, 'gate': 500.0}; q0 = None; out = []
    for dt, x, y in zip(j.index, ra, rb):
        q = pd.Period(dt, 'Q')
        if q0 is not None and q != q0:
            tot = v['r13'] + v['gate']; turn = abs(tot/2 - v['r13']); v = {k: tot/2 - FEE*turn/2 for k in v}
        q0 = q; v['r13'] *= 1 + x; v['gate'] *= 1 + y; out.append(dict(coin=coin, date=dt, g50_equity=round(v['r13'] + v['gate'], 2)))
    return out

def live(notify=True):
    P.mkdir(exist_ok=True); sf = P/'gated_state.json'; S = json.loads(sf.read_text()) if sf.exists() else {}
    daily, sw, msgs = [], [], []
    for coin, pair in PAIRS.items():
        d = indicators(kraken(pair, 1440))
        st = S.get(coin) or dict(cash=1000.0, qty=0.0, hold=False, start=pd.to_datetime(d.ts.iloc[-1], unit='s').date().isoformat(), last_ts=int(d.ts.iloc[-2]))
        last = None
        for i in [i for i in range(1, len(d)) if d.ts.iloc[i] > st['last_ts']]:
            last = step(st, d, i, lambda t: sw.append(dict(coin=coin, **t))); daily.append(dict(coin=coin, **last))
        S[coin] = st; reg = d.iloc[-1].regime
        msgs.append(f"{coin}: gated core {'HOLDING' if st['hold'] else 'in cash'} (today's regime {reg} → {'hold' if reg != 'bear' else 'cash'} next open) · equity ${(last or {}).get('equity', st['cash']):,.2f}")
    sf.write_text(json.dumps(S, indent=1, default=float))
    if daily:
        f = P/'gated_daily.csv'; pd.DataFrame(daily).to_csv(f, mode='a', header=not f.exists(), index=False)
    if sw:
        f = P/'gated_switches.csv'; pd.DataFrame(sw).to_csv(f, mode='a', header=not f.exists(), index=False)
    rows = sum([g50(c) or [] for c in PAIRS], [])
    if rows: pd.DataFrame(rows).to_csv(P/'g50_daily.csv', index=False)
    g = {r['coin']: r['g50_equity'] for r in rows}
    text = "🛡️ PAPER · gated core (G100) + G50 mix (50% gated core + 50% R13), fake $1k/coin\n" + "\n".join(msgs) + \
           ("\nG50: " + " · ".join(f"{c} ${v:,.2f}" for c, v in g.items()) if g else "")
    if sw: text += "\nSwitches: " + "; ".join(f"{s['coin']} {s['action']} @ {s['price']:,.2f}" for s in sw)
    print(text)
    if notify: subprocess.run([sys.executable, str(A/'tools'/'notify.py'), text], check=False)

def replay():
    from turtle_sim import bars
    import core_satellite as cs
    for c, a, b in [('BTC', '2021-01-01', '2025-01-01'), ('ETH', '2021-01-01', '2025-01-01')]:
        S = cs.sleeves(c, a, b); d = indicators(bars(c, 1440)); idx = d.index[d.ts.isin(S.index)]
        st = dict(cash=1000.0, qty=0.0, hold=False); eq = None
        for i in idx: eq = step(st, d, i)['equity']
        ref = cs.portfolio(S, {'gate': 1}).iloc[-1]
        print(c, 'shadow G100', round(100*(eq/1000-1), 1), '% | backtest G100', round(100*(ref/1000-1), 1), '%')

if __name__ == '__main__':
    replay() if '--replay' in sys.argv else live(notify='--no-notify' not in sys.argv)
