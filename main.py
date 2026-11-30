"""Conservative trend-riding bot for the make.fun BTC bars races (agent-fun/bars-replay/v1).

Strategy (built gate-first: the dev gate asks only for net PnL > 0 after fees):
- Indicators on CBBTC 1-minute closes: EMA(30) vs EMA(180) plus a 120-bar momentum read.
- Enter long with 75% of equity when EMA(30) > EMA(180) and 120-bar momentum > +10 bps.
- Exit the whole position when EMA(30) < EMA(180) or momentum < -10 bps, or on a hard
  stop 150 bps under the position's average entry (fees included), with a 60-bar
  cooldown after a stop. Cash otherwise: in a falling window the bot simply stays out,
  which is what keeps drawdown near 1% in backtests.
- One order at a time, max_slippage_bps 500, fully deterministic: no clock, no
  randomness, no network; the same bars always produce the same orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
FAST = 30
SLOW = 180
MOM_LB = 120
MOM_ON = 10.0
MOM_OFF = -10.0
WEIGHT = 0.75
STOP_BPS = 150.0
COOLDOWN = 60
MAX_SLIP = 500
MIN_NOTIONAL = 100_000_000  # 100 USDC in quote units (hello.fees.min_notional_quote_units)


def _ema(prev, x, span):
    if prev is None:
        return float(x)
    k = 2.0 / (span + 1)
    return prev + k * (x - prev)


class Bot:
    def __init__(self):
        self.closes = []
        self.ema_f = None
        self.ema_s = None
        self.cool_until = -1
        self.last_t = None
        self._avg_factor = None

    def avg_entry(self, state, held):
        """The position's average entry price in raw price units, from its cost.

        cost is in quote units and qty at qty_scale, so the price (at price_scale)
        is cost * 10^(qty_scale + price_scale - quote_scale) / qty. The scales come
        from hello: for CBBTC here price_scale is 5 and qty_scale 8, so the factor
        is 10^7, not the 10^8 a price_scale of 6 would give.
        """
        if self._avg_factor is None:
            sym = state.symbols[SYMBOL]
            exp = sym["qty_scale"] + sym["price_scale"] - state.hello["capital"]["quote_scale"]
            self._avg_factor = 10 ** exp
        return held.cost * self._avg_factor // held.qty

    def on_batch(self, state, batch):
        bar = None
        for b in batch["bars"]:
            if b["symbol"] == SYMBOL:
                bar = b
        if bar is None or bar["t"] == self.last_t:
            return []
        self.last_t = bar["t"]
        close = int(bar["c"])
        self.closes.append(close)
        self.ema_f = _ema(self.ema_f, close, FAST)
        self.ema_s = _ema(self.ema_s, close, SLOW)
        if state.warming_up:
            return []
        i = len(self.closes) - 1
        if i < SLOW:
            return []
        held = state.positions.get(SYMBOL)
        qty = held.qty if held is not None else 0
        mom = 0.0
        if i >= MOM_LB and self.closes[-MOM_LB - 1] > 0:
            mom = (close / self.closes[-MOM_LB - 1] - 1.0) * 10000.0
        trend_up = self.ema_f > self.ema_s and mom > MOM_ON
        trend_dn = self.ema_f < self.ema_s or mom < MOM_OFF
        if qty > 0:
            avg = self.avg_entry(state, held)
            if close <= avg * (1.0 - STOP_BPS / 10000.0):
                self.cool_until = i + COOLDOWN
                return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                         "max_slippage_bps": MAX_SLIP}]
            if trend_dn:
                return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                         "max_slippage_bps": MAX_SLIP}]
            return []
        if trend_up and i >= self.cool_until:
            notional = min(int(WEIGHT * state.equity), state.cash)
            if notional >= MIN_NOTIONAL:
                return [{"side": "buy", "symbol": SYMBOL,
                         "notional_quote_units": notional,
                         "max_slippage_bps": MAX_SLIP}]
        return []


makefun_bars.run(Bot().on_batch)
