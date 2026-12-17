from rev import *
MIX = {'S100': {'r13':1}, 'C30': {'bh':.3,'r13':.7}, 'C50': {'bh':.5,'r13':.5}, 'B100': {'bh':1}, 'G50': {'gate':.5,'r13':.5},
       'G100': {'gate':1}, 'G50cash': {'gate':.5,'cash':.5}, 'G30': {'gate':.3,'r13':.7}, 'G70': {'gate':.7,'r13':.3}}
rows = []
for m,(c,a,b) in MARKETS.items():
    S = sleeves(c, a, b); S.to_pickle(f'S_{m}.pkl')
    print(m, 'start', pd.to_datetime(S.index[0], unit='s').date(), 'end', pd.to_datetime(S.index[-1], unit='s').date(), 'days', len(S),
          'gaps', int((np.diff(S.index) != 86400).sum()), 'gate switches', int(S.hold.diff().abs().sum()), 'gate in-market %', round(100*S.hold.mean()),
          'R13 in-market proxy(nonzero ret)%', round(100*(S.r13 != 0).mean()))
    for n, w in MIX.items():
        P = portfolio(S, w); rows.append(dict(market=m, mix=n, fees=round(P.attrs['fees'],1), **stats(P, S)))
D = pd.DataFrame(rows); D.to_csv('base.csv', index=False); pd.set_option('display.width', 300); print(D.fillna('').to_string())
