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
