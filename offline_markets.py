"""Offline Kraken market metadata so Freqtrade can backtest without reaching api.kraken.com.
Values approximate Kraken spot rules (tick size, minimum order); they only affect order rounding in backtests."""
import ccxt, ccxt.async_support as ca

def _m(sym, mid, base, quote, tick, min_amt):
    return dict(id=mid, symbol=sym, base=base, quote=quote, baseId=base, quoteId=quote, settle=None, settleId=None,
                active=True, type='spot', spot=True, margin=False, swap=False, future=False, option=False,
                contract=False, linear=None, inverse=None, contractSize=None, expiry=None, expiryDatetime=None,
                strike=None, optionType=None, taker=0.004, maker=0.0025, percentage=True, tierBased=True,
                precision={'amount': 1e-8, 'price': tick},
                limits={'amount': {'min': min_amt, 'max': None}, 'price': {'min': None, 'max': None},
                        'cost': {'min': 0.5, 'max': None}, 'leverage': {'min': 1, 'max': 1}},
                info={'altname': mid, 'wsname': sym}, created=None)

MARKETS = [
    _m('BTC/USD', 'XXBTZUSD', 'BTC', 'USD', 0.1, 0.00005),
    _m('ETH/USD', 'XETHZUSD', 'ETH', 'USD', 0.01, 0.002),
    _m('SOL/USD', 'SOLUSD', 'SOL', 'USD', 0.01, 0.02),
]

def _sync_markets(self, params={}): return [dict(m) for m in MARKETS]
async def _async_markets(self, params={}): return [dict(m) for m in MARKETS]
def _sync_cur(self, params={}): return {}
async def _async_cur(self, params={}): return {}

for cls in (ccxt.kraken,):
    cls.fetch_markets = _sync_markets; cls.fetch_currencies = _sync_cur
for cls in (ca.kraken,):
    cls.fetch_markets = _async_markets; cls.fetch_currencies = _async_cur
