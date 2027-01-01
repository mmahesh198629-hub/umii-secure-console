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
    if len(values) < length:
        return out
    seed = sum(values[:length]) / length
    out[length - 1] = seed
    alpha = 2.0 / (length + 1.0)
    prev = seed
    for i in range(length, len(values)):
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


def dmi_adx(bars: list[dict], length: int = 14):
    plus_dm, minus_dm = [], []
    for i, bar in enumerate(bars):
        if i == 0:
            plus_dm.append(0.0)
            minus_dm.append(0.0)
            continue
        up = bar["high"] - bars[i - 1]["high"]
        down = bars[i - 1]["low"] - bar["low"]
        plus_dm.append(up if up > down and up > 0 else 0.0)
        minus_dm.append(down if down > up and down > 0 else 0.0)
    tr_rma = rma(true_range(bars), length)
    plus_rma, minus_rma = rma(plus_dm, length), rma(minus_dm, length)
    plus_di, minus_di = [], []
    dx = []
    for tr, p, m in zip(tr_rma, plus_rma, minus_rma):
        if tr is None or p is None or m is None:
            plus_di.append(None); minus_di.append(None); dx.append(None)
        else:
            pd = 100.0 * p / tr if tr else 0.0
            md = 100.0 * m / tr if tr else 0.0
            plus_di.append(pd); minus_di.append(md)
            dx.append(100.0 * abs(pd - md) / (pd + md) if pd + md else 0.0)
    # Wilder ADX starts from the first full DX window.
    valid = [x for x in dx if x is not None]
    adx_valid = rma(valid, length)
    adx, k = [None] * len(dx), 0
    for i, value in enumerate(dx):
        if value is not None:
            adx[i] = adx_valid[k]
            k += 1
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
