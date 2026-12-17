from rv import *
pd.set_option('display.width', 250)
rows = []
for m, (c, a, b) in MK.items():
    d, f = sig(c, a, b); T, cash, mdd = sim(d, f, 0.008); eq = sim.eq
    T = T.copy(); T['netp'] = (100*T.net).round(1)
    best = T.sort_values('net', ascending=False).head(3)
    worst = T.sort_values('net').head(3)
    yr = eq.groupby(eq.index.year).agg(lambda x: x.iloc[-1]); yr0 = yr.shift().fillna(1.0); yrr = (100*(yr/yr0-1)).round(1)
    # gap risk: worst single 1h bar return (open->low and close->close) while in a position
    O, L, C = d.o.values, d.l.values, d.c.values
    inpos = np.zeros(len(d), bool)
    for _, t in T.iterrows(): inpos[t.ei:t.xi] = True
    r1h = C[1:]/C[:-1]-1; w1h = r1h[inpos[1:]].min()
    # signal-to-fill slippage: exit fill vs close of the signal bar (one-hour gap) worst
    gap = [(O[t.xi]/C[t.xi-1]-1) for _, t in T.iterrows() if t.get('end') is not True]
    # worst trade MAE and worst open-trade equity drawdown
    print(f"\n{m}: n={len(T)} net={100*(cash-1):.1f}% ex-best1={100*net_ex(T,1):.1f}% ex-best2={100*net_ex(T,2):.1f}% ex-best3={100*net_ex(T,3):.1f}% B&H={100*bh(c,a,b):.1f}%  hourlyMTMdd={100*mdd:.1f}%")
    print(' best3:', [(str(t.t_in.date()), t.netp) for _, t in best.iterrows()])
    print(' worst3:', [(str(t.t_in.date()), t.netp, round(100*t.mae,1)) for _, t in worst.iterrows()], ' worst MAE any trade:', round(100*T.mae.min(),1))
    print(' worst 1h close-close in pos:', round(100*w1h,1), '% ; worst signal-close->next-open gap on exit:', round(100*min(gap),2), '%')
    print(' years:', dict(yrr))
    print(' share of trades held >30d:', round((T.xi-T.ei).gt(720).mean(),2), ' window-end open trade:', bool(T.get('end', pd.Series([False])).fillna(False).any()))
