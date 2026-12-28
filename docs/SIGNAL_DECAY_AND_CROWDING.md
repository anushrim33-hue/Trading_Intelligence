# Signal Decay & Crowding Monitoring

Compares recent IC window against historical IC using standard-error z-statistics to distinguish temporary dips (`OK`/`WATCH`) from statistically meaningful deterioration (`DECAY_ALERT`). Estimates lag-1 autocorrelation half-life. Uses proxy-based crowding terminology whenever direct positioning data is absent.
