# Phase 11.6 — Nifty 500 TRI Acquisition Report

**Date:** `2026-12-28`  
**Status:** **`VERIFIED_COMPLETE_10_YEAR_SERIES`**  
**Source Portal:** `https://www.niftyindices.com/reports/historical-data`  
**Report Type:** `Total Returns Index Values` (`Equity` → `Broad Market Indices` → `NIFTY 500`) — **NOT Price Index**  
**Archive Location:** `data/raw/nifty_indices/tri_2017_2026/`

## Summary
- **Files Acquired:** `10` consecutive yearly CSVs (`01-Jan-2017` → `24-Dec-2026`, chunked due to portal's 1-year maximum query cap).
- **Total Observations:** **`2,474`** unique trading dates (`2017-01-02` → `2026-12-24`).
- **Range Check:** First TRI = `10123.35` (`2017-01-02`), Last TRI = `38102.76` (`2026-12-24`).
- **Headers Verified:** `["IndexName", "Date", "Total Returns Index", "Net Total Return Index"]` across all 10 files.
- **Pilot Overlap Verification:** **`20 / 20`** sessions (`2026-11-27` → `2026-12-24`) match the existing Phase 11.1 pilot TRI CSV with **`0` mismatches**.

## File Inventory & Checksums
| Filename | Rows | First Date | Last Date | Bytes | SHA-256 |
| :--- | ---: | :--- | :--- | ---: | :--- |
| `NIFTY_500_Historical_TR_01012017to31122017.csv` | 248 | `2017-01-02` | `2017-12-29` | 12192 | `1df3ee65dd4826b8dc20d63e81a6a12bd242bf3ecfcb8b663490d27efb2d9c80` |
| `NIFTY_500_Historical_TR_01012018to31122018.csv` | 246 | `2018-01-01` | `2018-12-31` | 12076 | `661850d744ac99728a58ad73ab0f06e6809625457c014e321ecdfa60bc04c6f2` |
| `NIFTY_500_Historical_TR_01012019to31122019.csv` | 245 | `2019-01-01` | `2019-12-31` | 12039 | `b00f6c67e7b0414f10b041cf266c2341754f09086a8784fc488bddc38fe35d73` |
| `NIFTY_500_Historical_TR_01012020to31122020.csv` | 252 | `2020-01-01` | `2020-12-31` | 12379 | `728472a419fb252e621307290ca0ef525e8eba4d9eb8c4a76e1a2fa1851284b8` |
| `NIFTY_500_Historical_TR_01012021to31122021.csv` | 248 | `2021-01-01` | `2021-12-31` | 12182 | `b1cadace4863defd2ad48e9fbfd7085885a0954bfe4db9a9268f72006d5bbf57` |
| `NIFTY_500_Historical_TR_01012022to31122022.csv` | 248 | `2022-01-03` | `2022-12-30` | 12171 | `9832ebe959c4d3e8bee4a611b660b6f9e5cb65932a3098d2e91bbb7651e5e225` |
| `NIFTY_500_Historical_TR_01012023to31122023.csv` | 246 | `2023-01-02` | `2023-12-29` | 12086 | `521b05c46eac94134a0f33f2c9bb6af7ed28fec7f25774f54458a2d859a3566a` |
| `NIFTY_500_Historical_TR_01012024to31122024.csv` | 249 | `2024-01-01` | `2024-12-31` | 12223 | `46fe0b4107d7ea705b472a881d7363e5341b26a206b20f76b8ba9784e42fe5da` |
| `NIFTY_500_Historical_TR_01012025to31122025.csv` | 249 | `2025-01-01` | `2025-12-31` | 12234 | `b6c7cd608a703fc3d85341255a22ce49dafbf9aabf60b747d454acc6cabf736f` |
| `NIFTY_500_Historical_TR_01012026to24122026.csv` | 243 | `2026-01-01` | `2026-12-24` | 11929 | `b3352d4effe124a704f245772210e0c7f84b366dc31a667bcd37862e297c7d4a` |
