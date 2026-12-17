"""Card DSX-TURTLE-DONCHIAN v0.1 (HIVE Strategy Bible).
R1 = unchanged source rule: enter when close[t] > max(high[t-20..t-1]); exit Turtle System-1 style when
close[t] < min(low[t-10..t-1]) (the 10-bar-low exit the source discusses). No trend filter, no stop
(stoploss -99% = disabled), long only, completed daily bars, entry/exit at next bar open."""
from freqtrade.strategy import IStrategy


class TurtleCardR1(IStrategy):
    INTERFACE_VERSION = 3
    can_short = False
    timeframe = '1d'
    process_only_new_candles = True
    startup_candle_count = 70
    minimal_roi = {"0": 100}
    stoploss = -0.99
    use_exit_signal = True

    def populate_indicators(self, df, metadata):
        df['h20'] = df.high.rolling(20).max().shift(1)
        df['l10'] = df.low.rolling(10).min().shift(1)
        return df

    def populate_entry_trend(self, df, metadata):
        df.loc[(df.close > df.h20) & (df.volume > 0), ['enter_long', 'enter_tag']] = (1, 'close_above_h20')
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[df.close < df.l10, ['exit_long', 'exit_tag']] = (1, 'close_below_l10')
        return df


class TurtleCardR3(TurtleCardR1):
    """R3: one change — take the breakout only when the 50-day EMA is rising (EMA50 now above its value 10 days ago)."""
    def populate_indicators(self, df, metadata):
        df = super().populate_indicators(df, metadata)
        df['ema50'] = df.close.ewm(span=50, adjust=False).mean()
        df['ema50_up'] = df.ema50 > df.ema50.shift(10)
        return df

    def populate_entry_trend(self, df, metadata):
        df.loc[(df.close > df.h20) & df.ema50_up & (df.volume > 0), ['enter_long', 'enter_tag']] = (1, 'close_above_h20_ema50_up')
        return df


from freqtrade.strategy import stoploss_from_absolute
from datetime import timedelta


class TurtleCardR5(TurtleCardR1):
    """R5: original R1 entry/exit plus an initial stop 2 x ATR(14) below the entry price, ATR measured on the
    signal candle (the card's own suggested stop). The stop stays fixed; the 10-day-low exit still applies."""
    use_custom_stoploss = True
    stoploss = -0.99

    def populate_indicators(self, df, metadata):
        df = super().populate_indicators(df, metadata)
        tr = (df.high - df.low).combine((df.high - df.close.shift()).abs(), max).combine((df.low - df.close.shift()).abs(), max)
        df['atr14'] = tr.rolling(14).mean()
        return df

    def custom_stoploss(self, pair, trade, current_time, current_rate, current_profit, after_fill, **kwargs):
        df, _ = self.dp.get_analyzed_dataframe(pair, self.timeframe)
        sig = df.loc[df['date'] == trade.open_date_utc - timedelta(days=1)]
        if sig.empty:
            return None
        stop_price = trade.open_rate - 2 * float(sig['atr14'].iloc[0])
        return stoploss_from_absolute(stop_price, current_rate, is_short=trade.is_short)


class TurtleCardR8(TurtleCardR5):
    """R8: R5 (2xATR initial stop) with one change: exit on close below the 20-day low (Turtle System-2 style
    slower exit) instead of the 10-day low. Motivated by R7 MISSED: long trends were exited and re-entered late."""
    def populate_indicators(self, df, metadata):
        df = super().populate_indicators(df, metadata)
        df['l20'] = df.low.rolling(20).min().shift(1)
        return df

    def populate_exit_trend(self, df, metadata):
        df.loc[df.close < df.l20, ['exit_long', 'exit_tag']] = (1, 'close_below_l20')
        return df
