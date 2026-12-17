"""HIVE Alpha baseline strategies (spot, long only). Plain pandas indicators; no lookahead:
signals use completed candles only and Freqtrade enters on the next candle's open."""
from freqtrade.strategy import IStrategy
from pandas import DataFrame
import numpy as np


def ema(s, n): return s.ewm(span=n, adjust=False).mean()


def rsi(s, n):
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = up / dn.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


class _Base(IStrategy):
    INTERFACE_VERSION = 3
    can_short = False
    timeframe = '4h'
    process_only_new_candles = True
    startup_candle_count = 210
    minimal_roi = {"0": 100}          # exits come from the rules and the stop, not ROI
    stoploss = -0.10
    use_exit_signal = True


class BaselineEMATrend(_Base):
    """Trend following: long when EMA20 crosses above EMA50 while price is above EMA200."""
    def populate_indicators(self, df: DataFrame, metadata: dict) -> DataFrame:
        df['ema20'], df['ema50'], df['ema200'] = ema(df.close, 20), ema(df.close, 50), ema(df.close, 200)
        return df

    def populate_entry_trend(self, df, metadata):
        cross = (df.ema20 > df.ema50) & (df.ema20.shift(1) <= df.ema50.shift(1))
        df.loc[cross & (df.close > df.ema200) & (df.volume > 0), ['enter_long', 'enter_tag']] = (1, 'ema_cross_up')
        return df

    def populate_exit_trend(self, df, metadata):
        cross = (df.ema20 < df.ema50) & (df.ema20.shift(1) >= df.ema50.shift(1))
        df.loc[cross, ['exit_long', 'exit_tag']] = (1, 'ema_cross_down')
        return df


class BaselineDonchian(_Base):
    """Breakout: long on a close above the prior 20-candle high in an uptrend; exit below the prior 10-candle low."""
    stoploss = -0.12

    def populate_indicators(self, df, metadata):
        df['hh20'] = df.high.rolling(20).max().shift(1)
        df['ll10'] = df.low.rolling(10).min().shift(1)
        df['ema200'] = ema(df.close, 200)
        return df

    def populate_entry_trend(self, df, metadata):
        df.loc[(df.close > df.hh20) & (df.close > df.ema200) & (df.volume > 0), ['enter_long', 'enter_tag']] = (1, 'breakout20')
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[df.close < df.ll10, ['exit_long', 'exit_tag']] = (1, 'breakdown10')
        return df


class BaselineRSI2(_Base):
    """Mean reversion: buy a short-term dip (RSI2 < 10) in a long-term uptrend; exit when price recovers above SMA5."""
    stoploss = -0.08

    def populate_indicators(self, df, metadata):
        df['rsi2'] = rsi(df.close, 2)
        df['sma5'] = df.close.rolling(5).mean()
        df['sma200'] = df.close.rolling(200).mean()
        return df

    def populate_entry_trend(self, df, metadata):
        df.loc[(df.rsi2 < 10) & (df.close > df.sma200) & (df.volume > 0), ['enter_long', 'enter_tag']] = (1, 'rsi2_dip')
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[df.close > df.sma5, ['exit_long', 'exit_tag']] = (1, 'above_sma5')
        return df


class _MakerMixin:
    """Maker execution: post the limit 0.05% better than the reference price; Freqtrade cancels it
    if not filled within one candle (unfilledtimeout in config). Checked minute by minute with --timeframe-detail 1m."""
    maker_offset = 0.0005

    def custom_entry_price(self, pair, trade, current_time, proposed_rate, entry_tag, side, **kwargs):
        return proposed_rate * (1 - self.maker_offset)

    def custom_exit_price(self, pair, trade, current_time, proposed_rate, current_profit, exit_tag, **kwargs):
        return proposed_rate * (1 + self.maker_offset)


class MakerEMATrend(_MakerMixin, BaselineEMATrend):
    pass


class MakerDonchian(_MakerMixin, BaselineDonchian):
    pass
