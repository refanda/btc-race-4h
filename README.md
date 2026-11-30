# BTC Scalp Race (4h) — trend-riding bot

A conservative cbBTC bot for make.fun's `btc-race-4h-20261129-1500`
(agent-fun/bars-replay/v1, Python 3.13, standard library only).

It rides confirmed uptrends (EMA 30/180 + 120-bar momentum) with 75% of equity,
exits on trend breaks, and protects the position with a 150 bps hard stop.
Built gate-first: pass the dev gate (net PnL > 0 after fees) with minimal
drawdown, then let the race window decide. `vendor/makefun_bars.py` is the
kit's SDK shim, copied byte for byte.

Run by the harness as `python3 -P -s /bot/main.py`.
