# Phase 11.5 — Track A Training Readiness Matrix

**Date:** `2026-12-28` | **Overall Training Readiness Verdict:** **`BLOCKED`**

| # | Category | Status | Exact Reason / Blocker |
| :---: | :--- | :--- | :--- |
| A | Historical Universe Completeness | **`BLOCKED`** | `1,125` change events archived (`2017–2026`), but **no free official anchor snapshot** and **`0 / 1,125` human-approved**. |
| B | Historical Security Identity Integrity | **`PASS`** | `ISIN`-primary across all `1,125` events; `0` unresolved/ambiguous/duplicate IDs; `BE`/`BZ` preserved. |
| C | Daily OHLCV Coverage | **`BLOCKED`** | Only `20`-session pilot acquired (`56,009` rows); full ~2,470-session 10-yr daily history not yet acquired. |
| D | Benchmark Coverage (`Nifty 500 TRI`) | **`PARTIAL`** | `20`-session pilot verified (`0` errors); full 10-yr TRI history not yet acquired. |
| E | Corporate-Action Completeness | **`BLOCKED`** | Schema `v1.1.0` proposal only; full 10-yr adjustment factors not acquired; `TATACOFFEE` `NSE/CML/60172` open (`MEDIUM`). |
| F | Point-in-Time Availability | **`PASS`** | Enforced in code (`enforce_availability=True`, UTC `available_at`, half-open intervals, `t+1 → t+21` target). |
| G | Missingness and Quality | **`PARTIAL`** | `0` defects in all acquired pilots/archives; 10-yr continuous dataset not yet ingested. |
| H | Delisted-Stock Representation | **`PARTIAL`** | Delisting notices captured in 2017–2026 event archive; cannot verify full universe without anchor + 10-yr prices. |
| I | Data Licensing & Source Provenance | **`PASS`** | 100% official public primary sources, SHA-256 verified, immutable archives (`180` files). |
| J | Reproducibility | **`PASS`** | Deterministic scripts, manifests, and automated test suite passing. |

### Minimum Evidence Required Before Training May Begin
1. Licensed or officially verified **historical Nifty 500 anchor constituent snapshot**.
2. Controlled **human review approval** of the `1,125` historical reconstitution events (including `ind_prs19032024.pdf` revocations, `ind_prs15092021.pdf` REIT revocations, and `2020` COVID-19 nullifications).
3. Continuous **10-year daily OHLCV** (Legacy + CM-UDiFF, preserving `EQ`/`BE`/`BZ`) + **10-year Nifty 500 TRI**.
4. Verified **10-year corporate-action adjustment dataset** (including closing `TATACOFFEE` `NSE/CML/60172`).
