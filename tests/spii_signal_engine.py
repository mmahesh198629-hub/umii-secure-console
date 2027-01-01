"""Causal SPII Master 3.0 signal-state reference model.
Not a Pine runtime. MTF inputs must be computed from fully closed HTF bars.
"""
from spii_backtest_engine import ema, dmi_adx, atr, confirmed_pivots


def evaluate(bars, mtf_bias, *, use_mtf=True, fast_len=20, mid_len=50,
             dmi_len=14, adx_floor=18.0, vol_floor=1.15,
             range_len=20, entry_cooldown=12, pivot_len=5,
             level_atr=0.7, wick_min=0.45):
    """Return one signal/diagnostic dictionary per chronological chart bar.

    mtf_bias[i] = (1m, 5m, 15m), each -1/0/+1, aligned to chart close.
    Pass None when unavailable; default MTF mode then fails closed.
    Experimental Supertrend and UT filters are OFF, matching Pine defaults.
    """
    n = len(bars)
    if len(mtf_bias) != n:
        raise ValueError("mtf_bias must have one row per chart bar")
    close = [b["close"] for b in bars]
    high = [b["high"] for b in bars]
    low = [b["low"] for b in bars]
    volume = [b.get("volume", 0.0) for b in bars]
    fast, mid, _ = ema(close, fast_len), ema(close, mid_len), ema(close, 200)
    plus, minus, adx = dmi_adx(bars, dmi_len)
    atr14 = atr(bars, 14)
    vavg = [None] * n
    for i in range(19, n):
        vavg[i] = sum(volume[i-19:i+1]) / 20
    prior_high = [None if i < range_len else max(high[i-range_len:i]) for i in range(n)]
    prior_low = [None if i < range_len else min(low[i-range_len:i]) for i in range(n)]
    piv_hi, piv_lo = confirmed_pivots(bars, pivot_len, pivot_len)
    hi_events = {c: p for c, _, p in piv_hi}
    lo_events = {c: p for c, _, p in piv_lo}
    support = resistance = None
    trend, last_entry = 0, None
    out = []
    for i, b in enumerate(bars):
        if i in hi_events: resistance = hi_events[i]
        if i in lo_events: support = lo_events[i]
        required = (fast[i], mid[i], plus[i], minus[i], adx[i],
                    atr14[i], vavg[i], prior_high[i], prior_low[i])
        if any(x is None for x in required) or not vavg[i]:
            out.append({"buy": False, "sell": False, "trend": trend, "reason": "WARMUP"})
            continue
        if use_mtf:
            votes = mtf_bias[i]
            if votes is None:
                mtf_up = mtf_down = False
            else:
                b1, b5, b15 = votes
                mtf_up = sum(x == 1 for x in votes) >= 2 and b15 != -1
                mtf_down = sum(x == -1 for x in votes) >= 2 and b15 != 1
        else:
            mtf_up = mtf_down = True
        span = max(high[i] - low[i], 1e-12)
        body = abs(b["close"] - b["open"]) / span
        up_wick = (high[i] - max(b["open"], b["close"])) / span
        down_wick = (min(b["open"], b["close"]) - low[i]) / span
        vr = volume[i] / vavg[i]
        active_vol = vr >= vol_floor
        rising = adx[i-1] is not None and (adx[i] > adx[i-1] or adx[i-1] < adx_floor)
        bull_start = (b["close"] > prior_high[i] and b["close"] > b["open"]
                      and body >= .45 and fast[i] > mid[i] and b["close"] > fast[i]
                      and plus[i] > minus[i] and adx[i] >= adx_floor and rising
                      and active_vol and mtf_up)
        bear_start = (b["close"] < prior_low[i] and b["close"] < b["open"]
                      and body >= .45 and fast[i] < mid[i] and b["close"] < fast[i]
                      and minus[i] > plus[i] and adx[i] >= adx_floor and rising
                      and active_vol and mtf_down)
        can_enter = last_entry is None or i - last_entry >= entry_cooldown
        first_buy = bull_start and trend != 1 and can_enter and not bear_start
        first_sell = bear_start and trend != -1 and can_enter and not bull_start
        if first_buy:
            trend, last_entry = 1, i
        if first_sell:
            trend, last_entry = -1, i
        if trend == 1 and b["close"] < mid[i] and minus[i] > plus[i]: trend = 0
        if trend == -1 and b["close"] > mid[i] and plus[i] > minus[i]: trend = 0
        near_support = support is not None and abs(b["close"]-support) <= atr14[i]*level_atr
        near_resist = resistance is not None and abs(b["close"]-resistance) <= atr14[i]*level_atr
        buy_cont = (trend == 1 and low[i] <= fast[i] and b["close"] > fast[i]
                    and b["close"] > high[i-1] and b["close"] > b["open"]
                    and active_vol and mtf_up and can_enter)
        sell_cont = (trend == -1 and high[i] >= fast[i] and b["close"] < fast[i]
                     and b["close"] < low[i-1] and b["close"] < b["open"]
                     and active_vol and mtf_down and can_enter)
        buy_support = (near_support and low[i] < support and b["close"] > support
                       and b["close"] > b["open"] and down_wick >= wick_min
                       and active_vol and mtf_up and can_enter)
        sell_resist = (near_resist and high[i] > resistance and b["close"] < resistance
                       and b["close"] < b["open"] and up_wick >= wick_min
                       and active_vol and mtf_down and can_enter)
        buy = first_buy or ((buy_cont or buy_support) and not sell_cont and not sell_resist)
        sell = first_sell or ((sell_cont or sell_resist) and not buy_cont and not buy_support)
        if buy and not first_buy: last_entry = i
        if sell and not first_sell: last_entry = i
        out.append({"buy": bool(buy), "sell": bool(sell),
                    "first_buy": bool(first_buy), "first_sell": bool(first_sell),
                    "buy_cont": bool(buy_cont), "sell_cont": bool(sell_cont),
                    "buy_support": bool(buy_support), "sell_resistance": bool(sell_resist),
                    "trend": trend, "mtf_up": mtf_up, "mtf_down": mtf_down,
                    "adx": adx[i], "volume_ratio": vr, "support": support,
                    "resistance": resistance})
    return out
