"""HIVE Alpha — PAPER/shadow run of the frozen Turtle R13 on LIVE Kraken prices (no keys, no orders, fake $1,000 per coin).
Frozen rules (cards/DSX-TURTLE-DONCHIAN-rounds.md, hashes cards/turtle_R13_FREEZE_hashes.txt), identical to regime_sim.run(long_ok={'bull','chop'}):
  daily UTC candles; signal on the completed close; fills at the next day's open.
  Entry: close > max(high of prior 20 days) and the SIGNAL day's regime is not bear (bull: close>SMA200 & SMA200>SMA200[-20]; bear: mirror; else chop).
  Exit: close < min(low of prior 10 days) -> next open. Stop: entry - 2*ATR14(signal day), checked intrabar.
  Stop fill: worst case = low of the first HOURLY candle that crosses the stop (backtest used 1-minute; hourly is more conservative), fee 0.80%.
  Other fills 0.40%. 99% of equity. Missed days are caught up on the next run (daily data covers 720 days, hourly 30 days).
Files: alpha/paper/r13_state.json, r13_trades.csv, r13_daily.csv.
usage: python3 alpha/tools/shadow_r13.py [--no-notify]      (run from HIVE-Alpha-Data)
       python3 alpha/tools/shadow_r13.py --replay           (self-check on archive data vs the 2026 holdout)"""
import json, sys, time, urllib.request, pathlib, subprocess, numpy as np, pandas as pd
A = pathlib.Path(__file__).resolve().parents[1]; P = A / 'paper'
PAIRS = {'BTC': 'XBTUSD', 'ETH': 'ETHUSD', 'SOL': 'SOLUSD'}; FEE, SFEE, RATIO, K = 0.004, 0.008, 0.99, 2.0

def kraken(pair, interval):
    for t in range(3):
        try:
            j = json.load(urllib.request.urlopen(f'https://api.kraken.com/0/public/OHLC?pair={pair}&interval={interval}', timeout=30))
            if j['error']: raise RuntimeError(j['error'])
            rows = list(j['result'].values())[0]
            df = pd.DataFrame(rows, columns=['ts','o','h','l','c','vw','v','n']).astype({'ts': int})
            for x in 'ohlcv': df[x] = df[x].astype(float)
            return df[df.ts + interval*60 <= time.time()].reset_index(drop=True)   # completed candles only
        except Exception as e:
            err = e; time.sleep(5)
    raise err

def indicators(d):
    d = d.copy()
    tr = np.maximum(d.h - d.l, np.maximum((d.h - d.c.shift()).abs(), (d.l - d.c.shift()).abs()))
    d['atr'] = tr.rolling(14).mean(); d['h20'] = d.h.rolling(20).max().shift(1); d['l10'] = d.l.rolling(10).min().shift(1)
    sma = d.c.rolling(200).mean(); prev = sma.shift(20)
    d['regime'] = np.where(prev.isna(), 'chop', np.where((d.c > sma) & (sma > prev), 'bull', np.where((d.c < sma) & (sma < prev), 'bear', 'chop')))
    return d

def step(st, d, i, fill_fn, log):
    """Process completed day i (same order as regime_sim): pending exit/entry at the open, stop intrabar, then signals at the close."""
    r = d.iloc[i]; day = pd.to_datetime(r.ts, unit='s').date().isoformat()
    if st.get('pend_out') and st.get('pos'):
        log(close(st, r.o, day, 'exit_signal', FEE)); st['pend_out'] = False
    if st.get('pend_in'):
        st['pos'] = dict(entry=r.o, entry_date=day, stop=r.o - K*st['pend_in']['atr'], regime=st['pend_in']['regime']); st['pend_in'] = None
    if st.get('pos') and r.l <= st['pos']['stop']:
        stp = st['pos']['stop']; px = min(r.o, stp)
        if px == stp: px = fill_fn(int(r.ts), stp)
        log(close(st, px, day, 'stop_loss', SFEE))
    elif st.get('pos') and r.c < r.l10:
        st['pend_out'] = True
    if not st.get('pos') and not st.get('pend_out') and r.c > r.h20 and r.regime != 'bear' and r.v > 0:
        st['pend_in'] = dict(atr=float(r.atr), regime=str(r.regime), signal_date=day)
    pos = st.get('pos'); q = (st['eq']*RATIO*(1-FEE)/pos['entry']) if pos else 0
    mtm = st['eq'] + (q*r.c - st['eq']*RATIO if pos else 0)
    st['last_ts'] = int(r.ts)
    return dict(date=day, close=r.c, regime=r.regime, in_position=bool(pos), pending_entry=bool(st.get('pend_in')), equity_mtm=round(mtm, 2))

def close(st, px, day, reason, fx):
    p = st['pos']; stake = st['eq']*RATIO; q = stake*(1-FEE)/p['entry']
    pnl = q*(px - p['entry']) - stake*FEE - q*px*fx; st['eq'] += pnl; st['pos'] = None
    return dict(entry_date=p['entry_date'], exit_date=day, entry=round(p['entry'], 4), exit=round(px, 4), reason=reason,
                regime_at_signal=p['regime'], net_pct=round(100*pnl/stake, 2), equity_after=round(st['eq'], 2))

def hourly_fill(h):
    def f(day_ts, stp):
        x = h[(h.ts >= day_ts) & (h.ts < day_ts + 86400) & (h.l <= stp)]
        return min(stp, float(x.l.iloc[0])) if len(x) else stp
    return f

def live(notify=True):
    P.mkdir(exist_ok=True); sf = P / 'r13_state.json'
    S = json.loads(sf.read_text()) if sf.exists() else {}
    msgs, trades, daily = [], [], []
    for coin, pair in PAIRS.items():
        d = indicators(kraken(pair, 1440)); h = kraken(pair, 60)
        st = S.get(coin) or dict(eq=1000.0, start='', last_ts=int(d.ts.iloc[-2]), pos=None, pend_in=None, pend_out=False)
        if not st['start']: st['start'] = pd.to_datetime(d.ts.iloc[-1], unit='s').date().isoformat()
        new = [i for i in range(len(d)) if d.ts.iloc[i] > st['last_ts']]
        last = None
        for i in new:
            last = step(st, d, i, hourly_fill(h), lambda t: trades.append(dict(coin=coin, **t)))
            daily.append(dict(coin=coin, **last))
        S[coin] = st
        r = d.iloc[-1]; pos = st['pos']
        state = (f"IN since {pos['entry_date']} @ {pos['entry']:,.2f}, stop {pos['stop']:,.2f}" if pos else
                 f"BUY at next open (signal {st['pend_in']['signal_date']})" if st.get('pend_in') else
                 "SELL at next open" if st.get('pend_out') else "flat, waiting")
        msgs.append(f"{coin}: {state} · regime {r.regime} · 20d high {r.h20:,.2f} · equity ${(last or {}).get('equity_mtm', st['eq']):,.2f}")
    sf.write_text(json.dumps(S, indent=1, default=float))
    for name, rows in (('r13_trades.csv', trades), ('r13_daily.csv', daily)):
        if rows:
            f = P / name; pd.DataFrame(rows).to_csv(f, mode='a', header=not f.exists(), index=False)
    text = "📈 HIVE PAPER · Turtle R13 (fake $1k/coin, live Kraken prices)\n" + "\n".join(msgs)
    if trades: text += "\nClosed today: " + "; ".join(f"{t['coin']} {t['net_pct']:+.1f}% ({t['reason']})" for t in trades)
    print(text)
    if notify: subprocess.run([sys.executable, str(A / 'tools' / 'notify.py'), text], check=False)

def replay():
    """Self-check: run the same step() on archive data for Jan-Sep 2026 and compare with the frozen holdout (regime_sim)."""
    sys.path.insert(0, str(A / 'tools')); from turtle_sim import bars, worst_fill; from regime_sim import run
    for coin in PAIRS:
        d = indicators(bars(coin, 1440)); s0 = int(pd.Timestamp('2026-01-01', tz='UTC').timestamp()); e0 = int(pd.Timestamp('2026-10-01', tz='UTC').timestamp())
        st = dict(eq=1000.0, pos=None, pend_in=None, pend_out=False); tl = []
        for i in range(len(d)):
            if s0 <= d.ts.iloc[i] < e0: step(st, d, i, lambda t, s, c=coin: worst_fill(c, t, t+86400, s, 'long'), tl.append)
        if st['pos']: tl.append(close(st, d[d.ts < e0].c.iloc[-1], 'end', 'window_end', FEE))
        ref, _ = run(coin, '2026-01-01', '2026-10-01', long_ok={'bull', 'chop'})
        print(coin, 'shadow engine', len(tl), 'trades', round(100*(st['eq']/1000-1), 1), '% | frozen holdout', ref['trades'], ref['net_pct'], '%')

if __name__ == '__main__':
    replay() if '--replay' in sys.argv else live(notify='--no-notify' not in sys.argv)
