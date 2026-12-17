from rev import *
r2 = []
for m,(c,a,b) in MARKETS.items():
    for lag in [1, 2]:
        S = sleeves(c, a, b, lag=lag)
        for n, w in {'G50': {'gate':.5,'r13':.5}, 'G100': {'gate':1}}.items():
            for fm in [1, 2]:
                P = portfolio(S, w, fee_mult=fm); s = stats(P, S); r2.append(dict(market=m, lag=lag, mix=n, fee_mult=fm, net=s['net'], dd=s['dd']))
print(pd.DataFrame(r2).to_string())
