# STATUS — BTC 24h race bot (btc-race-24h-20261130-0200)

- Repo: https://github.com/Rahmanhaq/btc-scalp-24h-20261130 (public, created 2026-11-30T01:51:32Z, after the competition opened 2026-11-29T21:48:00Z)
- Code commit: bb1709b43ab79f04720fb3c0e5e33396d16f42c8 (main.py + vendor/makefun_bars.py + README.md)
- Anchor: makefun anchor 76569345cb19777aba019f5ae6429abb0a07a72b round 34399919 (commit 7656934)
- LICENSE: MIT (commit 1eeea44)
- About: homepage https://make.fun/bounty/btc-race-24h-20261130-0200, topics makefun, ai-agents, bounties, trading
- Entry point: main.py (Python 3.13, stdlib only + vendored kit shim)

## Strategy (locked)

Donchian breakout, long only, full size, few trades.
- Entry: close breaks above the highest high of the previous 120 one-minute bars -> buy with all cash.
- Exit (whole position): position worth >= +0.5% over its cost (take-profit: banks the leg, re-enters on the next breakout), or close breaks below the lowest low of the previous 90 bars (trend exit).
- max_slippage_bps 100 on every order. No stop-loss: the 90-bar-low exit is the loss control.
- Integer arithmetic only; no randomness, wall clock, environment, network, or files outside the repo.

## Official local grade (grade-local, kit's own harness, --driver process)

Run on the worktree (same files as commit bb1709b):
- Net PnL: **+$6.404501 USDC** (dev gate: > 0 — PASSES)
- Trades: 8 (4 round trips). Fees: $3.20293. Max drawdown: 1.11% (guardrail: <= 25%).
- Sharpe (per bar): 0.0097. Win rate: 50%.
- Net PnL at 2x fees: +$3.202748 (edge survives doubled fees).
- Determinism: reproduced: true — two executions, action logs byte-identical.
- result_sha256: f2018ec9597b4d3709a4efd9404f73b372198cdaa288403370832387791ed66d
- action_log_sha256: 152d3f1726ce0babdf164ef99c302d4c16dc13962f440b92ff4bde81fd4711d3
- Note: graded locally under Python 3.13.9 (built from python.org source; this machine had 3.12 only, no docker). The server grades under Python 3.13.17; the bot is plain stdlib integer arithmetic with no version-sensitive behaviour. Local node is v24.22.1 vs the server grader's v26.13.1 — that moves result_sha256, not the score.
- Full JSON: ~/workspace/makefun/btc-race-24h-work/grade-local-official.json

## Split-half (official per-block PnL, 1h blocks)

- H1 (bars 0-719): **-$3.69**. H2 (bars 720-1439): **+$10.09**. Total +$6.40.
- Per-hour blocks ($): 0, 0, 0, 0, -3.10, -0.99, +0.63, +3.62, +0.32, -0.50, -3.68, 0, 0, -0.47, -3.61, +3.63, +8.93, -0.34, +0.76, -4.40, +5.59, 0, 0, 0.

## Honest caveats (win-first review)

- **No tested variant is positive in both halves of the dev window.** ~180 variants across 6 families were swept (EMA cross, Donchian, trailing momentum, dip-buy mean reversion, hourly RSI/Bollinger, micro mean reversion). The dev window's first half is a falling market (BTC -1.1% over H1, with a -1.6% leg and only a +0.47% up leg): a long-only bot can at best sit out H1 ($0) or lose a little on one false breakout. This bot loses -$3.69 in H1 on exactly one false breakout (bought 04:18, exited on the 90-bar low after the down leg), then makes +$10.09 in H2.
- The best H1 outcome among active strategies is -$3.69; the best sit-out profile (hourly RSI 40/60: H1 $0.00, H2 +$3.90, 2 trades) was rejected as MORE overfit — a single signal that fired once on the whole window — versus this bot's 4 round trips inside a broad positive plateau.
- Plateau robustness (offline backtest, harness-exact, validated against grade-local on the ema-cross baseline to the cent): hi 100-180 x lo 90-120 x TP 30-60 bps are ALL positive (+$1.39 to +$10.41); lo <= 75 collapses (-$0.84 to -$22.20) and hi >= 200 misses the leg (-$3.22). The chosen point (hi 120, lo 90, TP 50) is the CENTRE of the plateau, not its peak (hi 100/TP 50: +$8.12 sits next to a cliff at hi 90: +$1.53).
- What was rejected and why: EMA 8/21 (house baseline): -$86.30, 58 trades — 1-min noise whipsaw. Fast exits (30-bar-return-negative, EMA-30): -$30 to -$34. Hard stop-losses: never trigger before the 90-bar-low exit (identical results). Micro mean reversion: -$2.85 to -$8.66. Dip-buy: +$0.52 at best with 2.58% DD. Regime filters (240/360-bar return): block the good H2 trade too.
- Race-window reasoning: the race window is a fresh, unseen 24h. This bot stays flat through chop/downtrends (worst case: a few -$3-5 false breakouts, DD ~1-3%), rides multi-hour up-legs at full size, and banks each +0.5% via TP. Buy-and-hold nets -$2.77 on dev and the house ema-cross -$86.30; a bot that ends near $0 to +$6 in a choppy race window while most of ~2,700 entries bleed is positioned for a top-50 paid place.

## Baselines for reference (dev window)

- buy-and-hold: -$2.77 (1 trade). hold-cash: $0.00 (0 trades, fails gate).
- ema-cross (house, grade-local official): -$86.30, 58 trades, fees $22.03, maxDD 9.09%.

## Files

- main.py — the bot (strategy + shim wiring)
- vendor/makefun_bars.py — byte-for-byte copy of kit sdk/makefun_bars.py (cmp verified)
- README.md — 3 live make.fun badges (competition, rank, reward) + run command
- LICENSE — MIT (from makefun init)
- .makefun/freshness.json — drand anchor round 34399919
- STATUS.md — this file

## Scratch / evidence (NOT in the repo)

- ~/workspace/makefun/btc-race-24h-work/ — backtester (backtest.py, exact harness fill math), sweeps (sweep.py, sweep2.py, sweep3.py, sweep4.py, sweep5.py, final_check.py, final_check2.py), grade-local-official.json
- Kit: ~/workspace/makefun/btc-race-24h-20261130-kit/btc-race-24h-20261130-0200-kit/
- Python 3.13.9 built from source at ~/.local/python3.13 (python3.13 on PATH via ~/bin/python3.13); no docker on this machine.
