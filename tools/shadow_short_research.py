"""HIVE Alpha — RESEARCH-ONLY short shadow (owner approved 2026-12-17). NOT a candidate strategy: no short strategy has passed development.
Purpose: collect forward evidence on the bear-regime breakdown short (Turtle R12 rules) while shorts are developed properly.
Rules = regime_sim.run(long_ok=none, short_ok={'bear'}): daily UTC candles; signal on the completed close; fills at the next open.
  Entry SHORT: close < min(low of prior 20 days) AND the signal day's regime is bear. Cover: close > max(high of prior 10 days) -> next open.
  Stop: entry + 2*ATR14(signal day), checked intrabar; worst fill = high of the first hourly candle crossing it; 0.80% fee. Other fills 0.40%.
  Carry: 0.03% of position value per day held (borrow/funding estimate, as in R12's carry case). 99% of a fake $1,000 per coin.
Files: alpha/paper/short_research_{state.json,trades.csv,daily.csv}. usage: python3 alpha/tools/shadow_short_research.py [--no-notify | --replay]"""
import json, sys, time, pathlib, subprocess, numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from shadow_r13 import kraken, indicators, PAIRS
A = pathlib.Path(__file__).resolve().parents[1]; P = A / 'paper'; FEE, SFEE, RATIO, K, CARRY = 0.004, 0.008, 0.99, 2.0, 0.0003

def step(st, d, i, fill_fn, log):
    r = d.iloc[i]; day = pd.to_datetime(r.ts, unit='s').date().isoformat()
    if st.get('pend_out') and st.get('pos'): log(close(st, r.o, day, 'cover_signal', FEE)); st['pend_out'] = False
    if st.get('pend_in'):
        st['pos'] = dict(entry=r.o, entry_date=day, entry_ts=int(r.ts), stop=r.o + K*st['pend_in']['atr']); st['pend_in'] = None
    if st.get('pos') and r.h >= st['pos']['stop']:
        stp = st['pos']['stop']; px = max(r.o, stp)
        if px == stp: px = fill_fn(int(r.ts), stp)
        log(close(st, px, day, 'stop_loss', SFEE, int(r.ts) + 86400))
    elif st.get('pos') and r.c > r.h10:
        st['pend_out'] = True
    if not st.get('pos') and not st.get('pend_out') and r.c < r.l20 and r.regime == 'bear' and r.v > 0:
        st['pend_in'] = dict(atr=float(r.atr), signal_date=day)
    pos = st.get('pos'); mtm = st['eq']
    if pos:
        q = st['eq']*RATIO*(1-FEE)/pos['entry']; mtm = st['eq'] + q*(pos['entry'] - r.c) - st['eq']*RATIO*FEE
    st['last_ts'] = int(r.ts)
    return dict(date=day, close=r.c, regime=r.regime, in_short=bool(pos), pending_entry=bool(st.get('pend_in')), equity_mtm=round(mtm, 2))

def close(st, px, day, reason, fx, t_out=None):
    p = st['pos']; stake = st['eq']*RATIO; q = stake*(1-FEE)/p['entry']
    days = ((t_out or pd.Timestamp(day, tz='UTC').timestamp()) - p['entry_ts'])/86400
    pnl = q*(p['entry'] - px) - stake*FEE - q*px*fx - q*p['entry']*CARRY*days
    st['eq'] += pnl; st['pos'] = None
    return dict(entry_date=p['entry_date'], exit_date=day, entry=round(p['entry'], 4), exit=round(px, 4), reason=reason,
                days=round(days, 1), net_pct=round(100*pnl/stake, 2), equity_after=round(st['eq'], 2))

def prep(d):
    d = indicators(d); d['l20'] = d.l.rolling(20).min().shift(1); d['h10'] = d.h.rolling(10).max().shift(1); return d

def hourly_fill(h):
    def f(day_ts, stp):
        x = h[(h.ts >= day_ts) & (h.ts < day_ts + 86400) & (h.h >= stp)]
        return max(stp, float(x.h.iloc[0])) if len(x) else stp
    return f

def live(notify=True):
    P.mkdir(exist_ok=True); sf = P / 'short_research_state.json'
    S = json.loads(sf.read_text()) if sf.exists() else {}; msgs, trades, daily = [], [], []
    for coin, pair in PAIRS.items():
        d = prep(kraken(pair, 1440)); h = kraken(pair, 60)
        st = S.get(coin) or dict(eq=1000.0, start=pd.to_datetime(d.ts.iloc[-1], unit='s').date().isoformat(), last_ts=int(d.ts.iloc[-2]), pos=None, pend_in=None, pend_out=False)
        last = None
        for i in [i for i in range(len(d)) if d.ts.iloc[i] > st['last_ts']]:
            last = step(st, d, i, hourly_fill(h), lambda t: trades.append(dict(coin=coin, **t))); daily.append(dict(coin=coin, **last))
        S[coin] = st; r = d.iloc[-1]; pos = st['pos']
        state = (f"SHORT since {pos['entry_date']} @ {pos['entry']:,.2f}, stop {pos['stop']:,.2f}" if pos else
                 f"SHORT at next open (signal {st['pend_in']['signal_date']})" if st.get('pend_in') else "COVER at next open" if st.get('pend_out') else "flat, waiting")
        msgs.append(f"{coin}: {state} · regime {r.regime} · 20d low {r.l20:,.2f} · equity ${(last or {}).get('equity_mtm', st['eq']):,.2f}")
    sf.write_text(json.dumps(S, indent=1, default=float))
    for name, rows in (('short_research_trades.csv', trades), ('short_research_daily.csv', daily)):
        if rows: f = P / name; pd.DataFrame(rows).to_csv(f, mode='a', header=not f.exists(), index=False)
    text = "🔬 RESEARCH-ONLY short shadow (bear breakdown, fake $1k/coin; not a candidate)\n" + "\n".join(msgs)
    if trades: text += "\nClosed: " + "; ".join(f"{t['coin']} {t['net_pct']:+.1f}% ({t['reason']})" for t in trades)
    print(text)
    if notify: subprocess.run([sys.executable, str(A / 'tools' / 'notify.py'), text], check=False)

def replay():
    from turtle_sim import bars, worst_fill; from regime_sim import run
    for coin, (a, b) in {'BTC': ('2022-01-01', '2023-01-01'), 'ETH': ('2022-01-01', '2023-01-01'), 'BTC18': ('2018-01-01', '2019-01-01')}.items():
        c = coin[:3]; d = prep(bars(c, 1440)); s0, e0 = (int(pd.Timestamp(x, tz='UTC').timestamp()) for x in (a, b))
        st = dict(eq=1000.0, pos=None, pend_in=None, pend_out=False); tl = []
        for i in range(len(d)):
            if s0 <= d.ts.iloc[i] < e0: step(st, d, i, lambda t, s, c=c: worst_fill(c, t, t+86400, s, 'short'), tl.append)
        if st['pos']: tl.append(close(st, d[d.ts < e0].c.iloc[-1], b, 'window_end', FEE, e0))
        ref, _ = run(c, a, b, long_ok=set(), short_ok={'bear'}, carry_per_day=CARRY)
        print(coin, a[:4], 'shadow', len(tl), 'trades', round(100*(st['eq']/1000-1), 1), '% | regime_sim R12 carry', ref['trades'], ref['net_pct'], '%')

if __name__ == '__main__':
    replay() if '--replay' in sys.argv else live(notify='--no-notify' not in sys.argv)
