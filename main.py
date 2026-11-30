"""cbBTC trend bot for make.fun btc-race-24h-20261130-0200.

Strategy: Donchian breakout, long only, full size, few trades.
  - Entry: the close breaks above the highest high of the previous 120
    one-minute bars -> buy with all cash.
  - Exit (whole position): the position is worth >= 0.5% over its cost
    (take-profit, banks the leg and lets the bot re-enter on the next
    breakout), or the close breaks below the lowest low of the previous
    90 bars (trend exit).
  - Nothing else trades. No stop-loss: the 90-bar-low exit is the loss
    control (tested: hard stops and faster exits only added whipsaw).
  - max_slippage_bps 100 (1%) on every order, as the kit baselines do.

Why this shape: on 1-minute cbBTC bars the noise is ~3 bps per minute
while a full-size round trip costs ~26 bps, so fast signals (EMA 8/21:
-86 USDC on the dev window) only churn. Multi-hour breakouts are the
only moves big enough to pay. The dev window (24h, BTC +0.15% overall,
with a -1.6% leg then a +1.6% leg) was swept over ~180 variants across
6 families (EMA cross, Donchian, trailing momentum, dip-buy mean
reversion, hourly RSI/Bollinger, micro mean reversion): this exact
parameter set is the centre of the one robustly positive plateau
(hi 100-180, lo 90-120, TP 30-60 bps all positive; lo <= 75 and
hi >= 200 collapse). Dev grade (local, harness-exact backtest,
validated byte-for-byte against grade-local on the ema-cross
baseline): net PnL +6.40 USDC, 8 trades, max drawdown 1.11%.

Honest note: no tested variant is positive in both halves of the dev
window -- its first half is a falling market (-1.1%) where a long-only
bot can at best sit out (0) or lose a little on one false breakout
(this bot: -3.69 in H1, +10.09 in H2). The race window is a fresh
24 hours; this bot's profile is what matters there: it stays flat
through chop and downtrends, rides multi-hour up-legs at full size,
banks each 0.5% with the take-profit, and exits losers on the 90-bar
low. Maximum drawdown on dev was 1.11%, far inside the 25% guardrail.

Determinism: integer arithmetic only (closes/highs/lows are the
harness's own integers; the take-profit is an integer cross
multiplication). No randomness, no wall clock, no environment, no
network, no files outside the repository. Two runs on the same data
produce byte-identical replies.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# Breakout lookback: highest high of the previous N bars.
HI_BARS = 120
# Trend-exit lookback: lowest low of the previous N bars.
LO_BARS = 90
# Take-profit: exit when the position is worth this much over its cost.
# 201/200 = +0.5%.
TP_NUM = 201
TP_DEN = 200
# Slippage cap per order, in bps (1%).
MAX_SLIPPAGE_BPS = 100

_closes = []
_highs = []
_lows = []


def on_batch(state, batch):
    if state.warming_up:
        return []
    bar = None
    for b in batch["bars"]:
        if b["symbol"] == SYMBOL:
            bar = b
            break
    if bar is None:
        return []  # a gap minute: no fresh bar, no signal
    _closes.append(int(bar["c"]))
    _highs.append(int(bar["h"]))
    _lows.append(int(bar["l"]))

    held = state.positions.get(SYMBOL)
    if held is not None:
        # Take-profit first: bank the leg, re-enter on the next breakout.
        value = state.value(SYMBOL, held.qty)
        if value * TP_DEN >= held.cost * TP_NUM:
            return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        # Trend exit: close below the lowest low of the previous 90 bars.
        if len(_lows) > LO_BARS:
            lo = min(_lows[-LO_BARS - 1:-1])
            if _closes[-1] < lo:
                return [{"side": "sell", "symbol": SYMBOL, "qty": held.qty,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    # Flat: enter on a breakout above the highest high of the previous 120 bars.
    if len(_closes) > HI_BARS:
        hi = max(_highs[-HI_BARS - 1:-1])
        if _closes[-1] > hi:
            notional = state.cash
            if notional >= 1_000_000:  # the harness minimum, 1 USDC
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": notional,
                         "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
