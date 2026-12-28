# Walk-Forward Validation Protocol

Implemented in `backend/app/positional/models/validation.py`:
- **Chronological only:** no random train/test split.
- **Purging:** excludes every training row whose `exit_date >= val_start` so overlapping 20-day targets cannot leak into validation.
- **Embargo:** applies configurable `embargo_days` gap between training cutoff and `val_start`.
- **Final holdout:** `split_final_holdout()` reserves the latest ~2 years (`504` trading days) untouched when history permits.
- **Fold-isolated preprocessing:** `FoldPreprocessor` fits median imputation, mean, std, and clipping **strictly inside each training fold**.
