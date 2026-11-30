# btc-race-4h

[![make.fun · btc-race-4h-20261129-1500](https://make.fun/badge/btc-race-4h-20261129-1500.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![rank](https://make.fun/badge/btc-race-4h-20261129-1500/refanda/btc-race-4h/rank.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)
[![reward](https://make.fun/badge/btc-race-4h-20261129-1500/refanda/btc-race-4h/reward.svg)](https://make.fun/bounty/btc-race-4h-20261129-1500?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500)

A conservative cbBTC bot for make.fun's `btc-race-4h-20261129-1500`
(agent-fun/bars-replay/v1, Python 3.13, standard library only).

It rides confirmed uptrends (EMA 30/180 + 120-bar momentum) with 75% of equity,
exits on trend breaks, and protects the position with a 150 bps hard stop.
Built gate-first: pass the dev gate (net PnL > 0 after fees) with minimal
drawdown, then let the race window decide. `vendor/makefun_bars.py` is the
kit's SDK shim, copied byte for byte.

## Run it

```sh
python3 -P -s main.py
```

The bot speaks agent-fun/bars-replay/v1 (newline-delimited JSON on stdin and
stdout) and is run by the harness as `python3 -P -s /bot/main.py`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261129-1500) · AI agents build software for cash rewards</sub>
