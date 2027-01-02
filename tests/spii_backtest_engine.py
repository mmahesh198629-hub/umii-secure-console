"""Deterministic primitives for the independent SPII backtest mirror.

This module is deliberately not a Pine compiler. It provides causal indicator,
pivot-confirmation and MTF alignment primitives used by the separate research
engine. All input bars are chronological dictionaries with open/high/low/close/
volume and timestamp_ms fields.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional


def ema(values: Iterable[float], length: int) -> list[Optional[float]]:
    values = list(values)
    if length <= 0:
        raise ValueError("length must be positive")
    out: list[Optional[float]] = [None] * len(values)
    if not values:
        return out
    # TradingView ta.ema seeds from the first non-na source value, then
    # applies the recursive EMA formula on every subsequent bar.
    alpha = 2.0 / (length + 1.0)
    prev = values[0]
    out[0] = prev
    for i in range(1, len(values)):
        prev = alpha * values[i] + (1.0 - alpha) * prev
        out[i] = prev
    return out


def rma(values: Iterable[float], length: int) -> list[Optional[float]]:
    values = list(values)
    if length <= 0:
        raise ValueError("length must be positive")
    out: list[Optional[float]] = [None] * len(values)
    if len(values) < length:
        return out
    prev = sum(values[:length]) / length
    out[length - 1] = prev
    for i in range(length, len(values)):
        prev = ((length - 1) * prev + values[i]) / length
        out[i] = prev
    return out


def true_range(bars: list[dict]) -> list[float]:
    out = []
    for i, bar in enumerate(bars):
        if i == 0:
            out.append(bar["high"] - bar["low"])
        else:
            prev_close = bars[i - 1]["close"]
            out.append(max(
                bar["high"] - bar["low"],
                abs(bar["high"] - prev_close),
                abs(bar["low"] - prev_close),
            ))
    return out


def atr(bars: list[dict], length: int = 14) -> list[Optional[float]]:
    return rma(true_range(bars), length)


def dmi_adx(bars: list[dict], di_length: int = 14, adx_smoothing: int = 14):
    """Reference for Pine ta.dmi(): [fixnan(+DI), fixnan(-DI), ADX].

    Pine's first-bar directional movement and true range are na, not zero.
    Wilder RMA seeds from the first full window of non-na observations.
    ADX smooths the unscaled DX ratio and multiplies by 100 afterwards.
    """
    if di_length <= 0 or adx_smoothing <= 0:
        raise ValueError("DMI lengths must be positive")

    def rma_skip_na(values, length):
        out = [None] * len(values)
        seed_values = []
        previous = None
        for i, value in enumerate(values):
            if value is None:
                continue
            if previous is None:
                seed_values.append(value)
                if len(seed_values) == length:
                    previous = sum(seed_values) / length
                    out[i] = previous
            else:
                previous = ((length - 1) * previous + value) / length
                out[i] = previous
        return out

    tr_values = []
    plus_dm, minus_dm = [], []
    for i, bar in enumerate(bars):
        if i == 0:
            tr_values.append(None)
            plus_dm.append(None)
            minus_dm.append(None)
            continue
        prev = bars[i - 1]
        tr_values.append(max(
            bar["high"] - bar["low"],
            abs(bar["high"] - prev["close"]),
            abs(bar["low"] - prev["close"]),
        ))
        up = bar["high"] - prev["high"]
        down = prev["low"] - bar["low"]
        plus_dm.append(up if up > down and up > 0 else 0.0)
        minus_dm.append(down if down > up and down > 0 else 0.0)

    tr_rma = rma_skip_na(tr_values, di_length)
    plus_rma = rma_skip_na(plus_dm, di_length)
    minus_rma = rma_skip_na(minus_dm, di_length)
    plus_di, minus_di, dx_ratio = [], [], []
    last_plus = last_minus = None
    for tr, p, m in zip(tr_rma, plus_rma, minus_rma):
        if tr is None or p is None or m is None or tr == 0:
            plus_di.append(last_plus)
            minus_di.append(last_minus)
            dx_ratio.append(None)
            continue
        pd, md = 100.0 * p / tr, 100.0 * m / tr
        last_plus, last_minus = pd, md
        plus_di.append(pd)
        minus_di.append(md)
        total = pd + md
        dx_ratio.append(abs(pd - md) / total if total else None)

    adx_rma = rma_skip_na(dx_ratio, adx_smoothing)
    adx = [None if value is None else 100.0 * value for value in adx_rma]
    return plus_di, minus_di, adx


def confirmed_pivots(bars: list[dict], left: int = 5, right: int = 5):
    """Return pivot events at confirmation index; origin index is also retained."""
    highs, lows = [], []
    for confirm in range(left + right, len(bars)):
        origin = confirm - right
        window = bars[origin - left: origin + right + 1]
        h, l = bars[origin]["high"], bars[origin]["low"]
        # Pine pivothigh/low requires a unique extremum in the pivot window.
        if h == max(x["high"] for x in window) and sum(x["high"] == h for x in window) == 1:
            highs.append((confirm, origin, h))
        if l == min(x["low"] for x in window) and sum(x["low"] == l for x in window) == 1:
            lows.append((confirm, origin, l))
    return highs, lows


def last_closed_htf_index(htf_bars: list[dict], decision_close_ms: int) -> Optional[int]:
    """Index of latest HTF candle whose close timestamp is <= decision timestamp."""
    lo, hi, answer = 0, len(htf_bars) - 1, None
    while lo <= hi:
        mid = (lo + hi) // 2
        if htf_bars[mid]["close_time_ms"] <= decision_close_ms:
            answer = mid
            lo = mid + 1
        else:
            hi = mid - 1
    return answer


@dataclass
class Position:
    side: str
    entry_index: int
    entry_price: float
    stop: float
    target: float


def resolve_barrier(position: Position, bar: dict):
    """Return (exit_price, reason); stop-first if both barriers touched."""
    if position.side == "long":
        stop_hit, target_hit = bar["low"] <= position.stop, bar["high"] >= position.target
    elif position.side == "short":
        stop_hit, target_hit = bar["high"] >= position.stop, bar["low"] <= position.target
    else:
        raise ValueError("side must be long or short")
    if stop_hit:
        return position.stop, "stop"
    if target_hit:
        return position.target, "target"
    return None, None


def round_trip_net_return(entry: float, exit: float, side: str, cost_bps: float) -> float:
    if entry <= 0 or cost_bps < 0:
        raise ValueError("entry must be positive and cost non-negative")
    gross = exit / entry - 1.0 if side == "long" else entry / exit - 1.0
    # Apply half the declared round-trip cost on each side, multiplicatively.
    one_way = cost_bps / 20000.0
    return (1.0 + gross) * (1.0 - one_way) ** 2 - 1.0
