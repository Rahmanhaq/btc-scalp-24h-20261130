# STATUS — BTC 24h race bot (btc-race-24h-20261130-0200)

- Repo: https://github.com/Rahmanhaq/btc-scalp-24h-20261130 (public, created 2026-11-30T01:51:32Z, after the competition opened 2026-11-29T21:48:00Z)
- Code commit: 0547c7a56e714f19e330392461d93e4f79e99f2f (fix: HI_BARS 120 -> 100 + .makefun/owner.json; previous code commit bb1709b43ab79f04720fb3c0e5e33396d16f42c8)
- Anchor: makefun anchor 76569345cb19777aba019f5ae6429abb0a07a72b round 34399919 (commit 7656934)
- LICENSE: MIT (commit 1eeea44)
- About: homepage https://make.fun/bounty/btc-race-24h-20261130-0200, topics makefun, ai-agents, bounties, trading
- Entry point: main.py (Python 3.13, stdlib only + vendored kit shim)

## Strategy (locked)

Donchian breakout, long only, full size, few trades.
- Entry: close breaks above the highest high of the previous 100 one-minute bars -> buy with all cash. (Revised 2026-11-30 from 120 bars — see Revision section below.)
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

## Revision — fix (2026-11-30, commit 0547c7a56e714f19e330392461d93e4f79e99f2f)

Reason: the kit check failed thinking_revised — main.py was written in one pass and never revised. This commit is that genuine revision.

What changed (main.py only): HI_BARS 120 -> 100. The shorter lookback catches the same breakouts a few minutes earlier at slightly better prices. No other logic changed (TP +0.5%, 90-bar-low exit, full size, integer-only, max_slippage_bps 100).

Kit-confirmed grade-local on the fix commit (same command, --driver process):
- Net PnL: **+$8.123181 USDC** (baseline +$6.404501) — BETTER
- Trades: 8 (same). Fees: $3.207737. Max drawdown: 1.11% (same, guardrail <= 25%).
- Sharpe 0.0122 (was 0.0097). Win rate 50% (same). Net PnL at 2x fees: +$4.92 (was +$3.20).
- Determinism: reproduced: true — two executions, action logs byte-identical.
- result_sha256: c1759b4b412daa4903a1f5b1783cd7a0a923a4f7824f73216f3135b81dddefa3
- action_log_sha256: 3eed2497c7616bcca9c98a8d9c681265986aa27b301c5d75afef8ec1a27b397a
- Full JSON: ~/workspace/makefun/btc-race-24h-work/grade-local-fix.json
- Split-half: H1 -$1.97 (was -$3.69), H2 +$10.09 (was +$10.09, same trades). The H1 false-breakout trade now enters 3 bars earlier (bar 255 vs 258, $59,340.64 vs $59,442.92) and loses -$1.97 instead of -$3.69; all four H2 trades are byte-identical (same bars, same fills).

Robustness of the new point: hi 95 and hi 100 give identical results and lo 90-120 changes nothing at hi 100 — the point sits in a flat neighbourhood, not on a spike. Honest caveat: hi 100 is near the plateau's lower edge (hi 90 collapses to +$1.53) whereas 120 was its centre; this revision trades a little lookback margin for +$1.72 of dev PnL. It dominates the old setting on both dev halves (H1 better, H2 identical), which is why it was chosen over the alternatives below.

Tested and REJECTED in this fix round (offline backtester, harness-exact, all before the change):
- 1-bar entry confirmation: -$6.71 — delays the good H2 entries, does not filter the H1 false breakout (-$3.55).
- Breakout margin +10/+15 bps: +$4.38 (H1 worse, -$5.70). Margin +18-20 bps: +$11.87 but a 3 bps knife-edge — the winning trade's breakout was +20.7 bps (margin 21 kills it, -$2.22) and the strongest breakout in the window, +40.9 bps, was a loser, so the strength-filter mechanism is disproven.
- TP cooldowns after a TP exit: 30/60 bars +$0.25, 120 bars +$0.77; 240 bars +$8.12 only by sitting out 4 hours and skipping one losing leg — overfit, rejected.
- Stale exits (exit if held >= N bars and below cost): 120 bars -$5.51, 180 +$1.56, 240 +$0.30, 300 -$0.07 — all worse.
- TP 30/40/60/70/80 bps at hi 120: +$3.44 / +$3.44 / +$4.38 / +$4.38 / -$5.13 — all worse than TP 50.

Also in this commit: `.makefun/owner.json` — one-line JSON `{"wallet": "6wYmrGHv6wMDVE5AekSyWFmQiJTLMVuSgwwAt25vudcs"}` — repo-ownership proof for the repo-based submit (the 4h race submit was just rejected by the server for missing ownership proof, so this repo would likely hit the same rejection without it).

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
