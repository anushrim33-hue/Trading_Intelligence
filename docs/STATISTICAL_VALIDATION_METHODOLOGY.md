# Statistical Validation Methodology

- **Deflated Sharpe Ratio (DSR):** adjusts Sharpe ratio standard error for skewness, kurtosis, sample size, and number of trials.
- **Probability of Backtest Overfitting (PBO):**
  - `compute_cscv_pbo(returns_matrix, n_blocks=6)`: exact Combinatorially Symmetric Cross-Validation over all $\binom{S}{S/2}$ complementary contiguous block splits with relative OOS rank logits $\lambda = \ln(\omega / (1 - \omega))$.
  - `estimate_pbo(is_scores, oos_scores)`: retained as a simplified paired IS-winner-vs-OOS-median approximation when full return matrices are unavailable.
- **Moving-Block Bootstrap CI:** preserves short-range serial dependence when estimating mean-return confidence intervals.
- **Multiple-Testing Control:** Bonferroni (FWER) and Benjamini-Hochberg (FDR) adjustments.
