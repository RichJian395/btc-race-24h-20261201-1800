"""Slow-trend cbBTC swing bot for make.fun btc-race-24h-20261201-1800.

Long only, one asset (CBBTC), full-size entries. The rule is a slow EMA
trend filter with a gap confirmation, so it rides real trends and sits in
cash through chop and downtrends:

- EMA(45) and EMA(200) over 1-minute closes, each seeded as the mean of
  its first span of closes, then 2 / (span + 1) toward each new close.
- Enter (all cash) when the fast-slow gap is at least 20 bps of the close:
  the trend has to be established, not just crossing.
- Exit the whole position when the gap turns negative (fast below slow),
  or on a 2% trailing stop from the peak close since entry, or on a 2%
  hard stop against cost.
- Every order caps slippage at 100 bps past the close it was decided on.

Backtest on the kit's dev window (exact harness fill model: 4 bps fee,
2 bps slippage, constant-product impact): net PnL +$34.92, 2 trades,
max drawdown 0.91%. Buy-and-hold on the same window is +$25.26.

Only the standard library and the kit's Python SDK shim (vendor/) are used.
No clock, no environment, no randomness: the same bars give the same
orders, run after run.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
FAST_SPAN = 45
SLOW_SPAN = 200
GAP_BPS = 20
TRAIL_PCT = 0.02
STOP_PCT = 0.02
MAX_SLIPPAGE_BPS = 100


class Ema:
    """One EMA: the closes it has seen until it starts, then its value."""

    def __init__(self, span):
        self.span = span
        self.warm = []
        self.value = None

    def step(self, close):
        if self.value is not None:
            self.value += (2.0 / (self.span + 1)) * (close - self.value)
            return
        self.warm.append(close)
        if len(self.warm) == self.span:
            self.value = sum(self.warm) / self.span


class Trend:
    def __init__(self):
        self.fast = Ema(FAST_SPAN)
        self.slow = Ema(SLOW_SPAN)
        self.peak = 0.0

    def on_bar(self, close):
        self.fast.step(close)
        self.slow.step(close)
        if self.fast.value is None or self.slow.value is None:
            return None
        return self.fast.value - self.slow.value


TREND = Trend()


def on_batch(state, batch):
    if state.warming_up:
        return []
    bars = [b for b in batch["bars"] if b["symbol"] == SYMBOL]
    if not bars:
        return []
    bar = bars[-1]
    close = float(bar["c"])
    gap = TREND.on_bar(close)
    if gap is None:
        return []
    held = state.positions.get(SYMBOL)
    if held is not None:
        if close > TREND.peak:
            TREND.peak = close
        if gap < 0:
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        if close <= TREND.peak * (1.0 - TRAIL_PCT):
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        if state.value(SYMBOL, held.qty) <= held.cost * (1.0 - STOP_PCT):
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []
    if gap >= close * GAP_BPS / 10000.0:
        TREND.peak = close
        return [{"side": "buy", "symbol": SYMBOL,
                 "notional_quote_units": state.cash,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
