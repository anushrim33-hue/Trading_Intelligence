# PHASE 11.10 — RISK AND DEPENDENCY REGISTER

**Date:** `2026-12-28`  
**Mode:** **PLANNING ONLY**

| ID | Risk / Dependency | Likelihood | Impact | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| **R-01** | Human review bottleneck (`1,125` events) | High | High | Batch with `25`-event pilot first; prioritize `HIGH` (`13`) & semi-annual cycles; unlock scoped verified windows incrementally. |
| **R-02** | Missing or paywalled historical NSE circulars (`2017–2020`) | Medium-High | High | Search official NSE → BSE → company IR → NCLT/SEBI in order; keep unresolved items explicitly `QUARANTINED` rather than guessing ratios. |
| **R-03** | Scale of `8,005` uninvestigated ISINs | High | Medium | Resumable 4-tier queue prioritizing Nifty 500 and liquid EQ stocks first; Tier 4 long-tail explicitly stays `NOT_YET_INVESTIGATED` until reached. |
| **R-04** | Cost & licensing of historical 1m/5m intraday data (`Track B`) | High | High | Keep `Track B` `BLOCKED` until budget and redistribution/research license are explicitly approved; never scrape or synthesize. |
| **R-05** | Rate-limiting / anti-bot gates on official websites | Medium | Medium | Respect robots/terms, throttle politely, manual browser download workflow fallback; never bypass CAPTCHA or access controls. |
| **R-06** | Unintentional waiver of governance gates | Low | Critical | Automated fail-closed tests enforce `BLOCKED` on unmet eligibility, `INVALID_INSUFFICIENT_PURGE`, and unverified CA adjustments. |
| **R-07** | Host PostgreSQL schema drift on migration `0004` | Low | Medium | Non-destructive additive tables only; test upgrade/downgrade on disposable DB before applying to dev PostgreSQL. |

## Unresolved Decisions Requiring User Input Before Execution
1. **Who is the authorized human reviewer** (and review cadence) for the `25`-event pilot and remaining `1,100` membership events?
2. **Budget decision for Track B intraday data:** Keep `BLOCKED` at ₹0, or evaluate licensed vendors (NSE Data & Analytics / TrueData / Global Datafeeds)?
3. **Target scope for first adjusted-return ML unlock:** Require all `8,087` ISINs, or allow a strictly scoped **Nifty 500 Tier 1+2 verified subset**?
4. **Optional Nifty 50 & Nifty Bank local daily archives:** Acquire so terminal Market Summary Strip replaces `N/A`?

## Recommendation
**Approve Phase 11.10 execution starting with Steps 1–3** (migration `0004`, `25`-event human review pilot, and `41` `CRITICAL` ISIN transition circulars) at **₹0 budget**, keeping `Track B` intraday **`BLOCKED`** until a licensing decision is made.
