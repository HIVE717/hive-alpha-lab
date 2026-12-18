"""Development-data guard (HIVE Alpha mission 2026-12-18): pre-loads turtle_sim's bar and minute caches TRUNCATED at 2025-01-01 so no
2025/2026 row can enter any computation. Import this BEFORE anything else calls turtle_sim.bars / minutes.
usage: import devdata; devdata.guard(['BTC','ETH','SOL'], minutes=True)"""
import numpy as np, pandas as pd
import turtle_sim
CUT = int(pd.Timestamp('2025-01-01', tz='UTC').timestamp())
BREADTH = {'XRP':'XRPUSD','ADA':'ADAUSD','DOGE':'XDGUSD','LINK':'LINKUSD','LTC':'LTCUSD','ATOM':'ATOMUSD','XMR':'XMRUSD','BCH':'BCHUSD','ALGO':'ALGOUSD','XLM':'XLMUSD'}
def guard(coins, minutes=False):
    turtle_sim.SYM.update(BREADTH)
    for c in coins:
        k = (c, 1440)
        if k not in turtle_sim._bars or turtle_sim._bars[k].ts.max() >= CUT:
            df = pd.read_csv(f'{turtle_sim.D}/{turtle_sim.SYM[c]}_1440.csv', header=None, usecols=[0,1,2,3,4,5], names=['ts','o','h','l','c','v'])
            df = df[df.ts < CUT]
            turtle_sim._bars[k] = df.sort_values('ts').drop_duplicates('ts').reset_index(drop=True)
        if minutes and c in ('BTC','ETH','SOL') and c not in turtle_sim._min:
            m = pd.read_csv(f'{turtle_sim.D}/{turtle_sim.SYM[c]}_1.csv', header=None, usecols=[0,2,3], names=['ts','h','l'],
                            dtype={'ts':np.int64,'h':np.float64,'l':np.float64})
            m = m[m.ts < CUT].sort_values('ts'); turtle_sim._min[c] = (m.ts.values, m.h.values, m.l.values)
    for c in coins: assert turtle_sim.bars(c, 1440).ts.max() < CUT
