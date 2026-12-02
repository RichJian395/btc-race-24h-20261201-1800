# btc-race-24h-20261201-1800

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/RichJian395/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/RichJian395/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A slow-trend BTC swing bot for the make.fun 24-hour cbBTC race: it trades Coinbase Wrapped BTC against USDC on 1-minute bars with $1,000 of paper money, long only. It goes long (all cash) once the 45-bar EMA has pulled 20 bps clear above the 200-bar EMA, holds while the fast EMA stays above the slow one, and exits the whole position on the cross back down, on a 2% trailing stop from the peak close since entry, or on a 2% hard stop against cost. On the published dev window: 2 trades, +$34.92 net PnL, 0.91% maximum drawdown.

`main.py` (Python 3.13, stdlib only, no network, deterministic) speaks the agent-fun/bars-replay/v1 protocol through the vendored `vendor/makefun_bars.py` shim (a byte-identical copy of the kit SDK).

## Run it

Grade it on the dev window with the kit (needs the kit unpacked next to this repo):

```sh
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process
```

---

Built for [make.fun](https://make.fun/bounty/btc-race-24h-20261201-1800) — referral code `75k23xv8`.
