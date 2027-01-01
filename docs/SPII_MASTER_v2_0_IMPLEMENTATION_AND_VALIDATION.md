# SPII Master v2.0 — implementation and validation record

## Consolidated user requirements
- High-quality, potentially longer-duration trend setups; avoid frequent noisy trades.
- Show the first eligible BUY/SELL entry candle before a major move where chart evidence supports it.
- Detect major trend continuation in both directions, with explicit continuation SELL coverage.
- Use meaningful support/resistance context for first entries.
- A trap label requires a significant top/bottom liquidity sweep, rejection, counter-move/retest, then renewed move through the sweep extreme. A wick alone is not a trap.
- Warn on sideways compression that may precede expansion; do not guess expansion direction.
- Keep labels sparse, clearly named, bounded in number, and the panel concise.
- Use multi-timeframe context: 1s, 5s, 1m, 5m, 15m where available.
- UMII backend evidence (order-book/depth, trade flow, OI, funding, liquidations, cross-exchange divergence, freshness/data quality) belongs in the backend intelligence layer; Pine cannot directly access private UMII data.
- When evidence is missing, stale, or conflicting, the integrated system must show WAIT rather than invent backend confirmation.
- Paper-only validation; never place live orders.

## Implemented in the TradingView chart layer
- EMA 20/50/200 structure, DMI/ADX, volume participation.
- 1m/5m/15m context and optional 1s/5s micro context from TradingView chart data when available.
- First eligible breakout, pullback continuation, and support/resistance reclaim/rejection chart setups.
- Shared entry cooldown to suppress repeat entries.
- Confirmed pivot support/resistance.
- Trap state machine: boundary sweep + rejection wick/volume, then retest near the swept level, then renewed move through the sweep candle extreme before a trap label.
- Sideways compression warning from Bollinger width, ATR contraction, and weak ADX.
- Bounded recent labels and compact middle-right panel.

## Important limitations
- 1s/5s history/data availability varies by symbol, exchange and TradingView plan. Lower-timeframe security values on higher chart timeframes are not a complete intrabar tape reconstruction.
- Pine chart signals are not UMII backend confirmation. Pine cannot directly read private UMII WebSocket/order-book, OI, funding, liquidation, or cross-exchange tables.
- No exact early entry, trap, or volatility expansion prediction can be guaranteed.
- Static source checks are not a TradingView compiler test.

## Required validation before claiming complete
1. Compile v2.0 in TradingView Pine Editor and fix every compiler/runtime error.
2. Replay BTCUSDT 1m, 5m, and 15m across trend, range, breakout, reversal, and liquidity-sweep periods.
3. Explicitly verify major downtrend continuation SELL and major uptrend continuation BUY after pullbacks.
4. Verify a wick-only sweep does not print a trap; sweep -> counter-move/retest -> renewed leg does.
5. Verify sideways warning is sparse and does not claim direction.
6. Count labels and contradictory signals; confirm bounded chart clutter.
7. Run chronological backtest and untouched out-of-sample validation with fees/slippage; report precision, false positives, MAE/MFE, trade duration, and regime breakdown.
8. Integrate backend evidence only through a separately authenticated, read-only, freshness-gated UMII signal contract. Missing/stale feeds force WAIT.
9. Keep all execution in paper simulation. Do not enable live trading.

## Status
- v2.0 source committed to GitHub.
- Repository-level structural checks passed.
- TradingView compilation, replay, out-of-sample, and backend integration are pending.
- Not production-ready; no profitability claim.
