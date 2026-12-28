# Phase 11.4.3.2 — `JIOFIN` July 17, 2023 Official Source Audit

**Project:** Trading Intelligence System  
**Date:** `2026-12-28`  
**Status:** **`CLOSED_VERIFIED_SOURCE`** (raw official PDF archived immutably; human review of membership event remains `PENDING_REVIEW`).

---

## 1. Newly Archived Official Source

- **Original Filename:** `ind_prs17072023.pdf`
- **Archive Path:** `data/raw/nifty_indices/evidence_archive/2023/ind_prs17072023.pdf`
- **Official URL:** https://www.niftyindices.com/Press_Release/ind_prs17072023.pdf
- **Title:** `Corporate Adjustment for Reliance Industries Ltd. in Nifty indices`
- **Publication Date:** `2023-07-17` (`Mumbai, July 17, 2023`)
- **Close-of Date:** `2023-07-19`
- **Effective Date:** `2023-07-20`
- **Byte Size:** `152,252` bytes
- **SHA-256:** `dc666369d2d960fc7045f0e5b44e8f606e33b97617b962444ab3e500e7c80702`
- **Pages:** `2`

## 2. Independently Verified Exact Wording (Page 1)

> *"NSE vide its circular NSE/CMTR/57524 dated July 12, 2023 has announced special pre-open session to be conducted for Reliance Industries Limited (RELIANCE) in Capital Market segment on July 20, 2023 on account of demerger of its financial services business into Reliance Strategic Investments Limited (‘spun-off entity’ to be renamed as Jio Financial Services Limited)."*
>
> *"In accordance with the index methodology, spun off entity shall be included in following indices effective from July 20, 2023 (close of July 19, 2023)."*

- **Nifty 500 Table Entry:** Row `4` — `Nifty 500` (plus Row `7` — `Nifty500 Multicap 50:25:25`). All 19 indices match `ind_prs05092023.pdf` **1-to-1**.
- **Ticker note:** `ind_prs17072023.pdf` does **not** print `RSIL` or `JIOFIN`; it identifies the entity as *"Reliance Strategic Investments Limited (‘spun-off entity’ to be renamed as Jio Financial Services Limited)"*.

## 3. Relationship to September 5, 2023 Ad-Hoc Exclusion

| Step | Date | Effective Date | Document | Event | Status |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `2023-07-17` | `2023-07-20` | `ind_prs17072023.pdf` | Special demerger **INCLUSION** (Reliance spun-off entity → Nifty 500) | `PENDING_REVIEW` (source enrichment; no auto-approval) |
| 2 | `2023-08-21` | `2023-08-21` | Referenced in `ind_prs05092023.pdf` | Listing of `JIOFIN` at NSE | External reference |
| 3 | `2023-09-05` | `2023-09-07` | `ind_prs05092023.pdf` | Ad-hoc **EXCLUSION** (`JIOFIN` failed to hit price bands on Sep 4–5, 2023) | `PENDING_REVIEW` (existing event `N500_202309ADHOC_ADHOC_REM_01_JIOFIN`) |
| 4 | `2023-09-06` | `2023-09-06` | `cm06SEP2023bhav.csv.zip` | Pre-effective bhavcopy identity verification (`INE758E01017`, `EQ`, `225,413,157` shares) | `VERIFIED_IDENTITY` |

- **No August 18–22, 2023** or **September 1–7, 2023** update/deferral notices exist on NSE Indices (`22` July–September 2023 press releases checked).
- **Both membership events remain strictly separate** and **`PENDING_REVIEW`**.
