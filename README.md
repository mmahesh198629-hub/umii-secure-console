# umii-secure-console
UMII Secure Market Intelligence Console


## Scheduled Intelligence Dashboard (Category 12, Task 12.2)

- The `umii-intelligence-scheduler` Edge Function runs from Supabase Cron every three minutes (Job 6).
- The scheduler runs the data-quality audit first. Intelligence and the Intelligence Paper Engine run only when the audit is healthy and signal-eligible.
- The scheduler records an outcome audit after the Paper Engine. It is research/Paper Mode only; live orders and live trading remain disabled.
- The dashboard reads the latest saved BTC/USDT observation through the `umii-intelligence-latest` Edge Function. The endpoint uses the signed-in user's JWT to call the authenticated-only `public.umii_authenticated_latest_observation_v1` RPC.
- The RPC returns a narrow summary only. Execution is granted to `authenticated`; it is revoked from `PUBLIC` and `anon`. The private observations table is not exposed directly.
- The dashboard refreshes the saved observation every 60 seconds. This does not trigger a scan or imply continuous market monitoring.
- Validation on 2027-01-01: consecutive scheduled requests 125, 129, 132, 135 and 139 returned HTTP 200 with `ok=true`; each reported a HEALTHY data-quality audit, a successful outcome audit, and `live_orders=0` / `live_trading_enabled=false`. The signed-in dashboard screenshot displayed observation #1212 successfully; subsequent scheduler request 139 produced observation #1213.
- The Paper Engine returned `NO_TRADE` in these checks because its entry gates were not satisfied. This is expected protective behavior, not a failed scheduler run.


## Cross-exchange ticker timestamp alignment (2027-01-01)

- Deployed `umii-multi-derivatives-ingest` Version 21.
- The strict maximum provider ticker timestamp skew remains 5,000 ms; no tolerance was widened.
- When all three provider snapshots are fresh but the initial skew exceeds 5,000 ms, the function performs one simultaneous price-only resample from Binance, Bybit and OKX.
- The resampled prices replace the cross-exchange comparison prices only when all three timestamps are present, fresh (<=60 seconds), not materially future-dated (<=5 seconds), and aligned within the original 5,000 ms gate.
- If resampling fails or remains unaligned, the comparison stays unusable; the gate is not bypassed.
- Verification request 155 (2027-01-01 07:46:34 UTC): HTTP 200, all three derivatives providers stored successfully; initial skew 5,412 ms triggered the resample; resample accepted; final skew 3,495 ms; price comparison aligned=true; strict gate_usable=true; 6/6 freshness self-tests passed; cross-exchange analysis stored as row 668. Funding comparison was comparable; raw OI was deliberately not combined because provider units differ.
- This is a bounded refresh during ingestion, not a continuous feed. No orders were placed.


## End-to-end scheduler verification after cross-exchange alignment update

- Manual scheduler verification Request 156 (2027-01-01 07:46:55 UTC) returned HTTP 200 and `ok=true`.
- Data-quality audit: HEALTHY and signal_eligible=true.
- Intelligence observation 1218: WATCH_SHORT, POTENTIAL_ABSORPTION, confidence 52, data quality usable.
- Paper Engine correctly returned NO_TRADE because pattern approval, directional structure confirmation, second-observation confirmation, hard-risk and confidence gates were not satisfied. Outcome audit ok=true; live_orders=0; live_trading_enabled=false.
- The next scheduled scheduler execution Request 157 (07:47:04 UTC) also returned HTTP 200 and ok=true, creating observation 1219 with the same cautious NO_TRADE outcome and successful outcome audit.
- Cron Job 6 remained active and the latest eight recorded executions (07:26 through 07:47 UTC) all reported succeeded.
- Observation 1219 is the latest verified observation at the time of this check.
- This confirms the scheduler -> audit -> intelligence -> paper decision -> outcome audit path. It does not establish predictive profitability, always-on WebSocket coverage, or live-trading readiness.


## TradingView UMII Intelligence Companion validation

- Source: `tradingview/UMII_Intelligence_Companion_v1.pine` (script title v1.3).
- Corrected the status panel so TOP/BOTTOM/TRAP watch labels are shown only when the corresponding mode-filtered, cooldown-eligible signal is actually active. Previously, the panel could display a raw pattern even when the selected mode suppressed that signal.
- Static source checks passed: Pine v6 directive, indicator declaration, DMI tuple, confirmed-bar signal guards, alert declarations, balanced braces/parentheses, and panel signal/mode consistency.
- Commit: `ba79e7a4666aaca99548fe816f8d537919375ca8`.
- Limitation: TradingView's Pine Editor compiler/runtime is not available through this repository connection. A genuine TradingView compile and chart-runtime test remains pending; static checks must not be represented as a Pine compile pass.
- No strategy orders or live trading were added. This remains an indicator-only chart companion; backend order-book, OI, funding, liquidation and cross-exchange data are not directly available to Pine.
