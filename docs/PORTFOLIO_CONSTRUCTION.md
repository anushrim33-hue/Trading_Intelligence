# Portfolio Construction & Optimization (`optimizer.py`)

Supported SLSQP long-only objectives with covariance diagonal shrinkage (`shrinkage=0.15`):
- `mean_variance`: maximize `w'μ - 0.5 λ w'Σw`
- `min_variance`: minimize `w'Σw`
- `risk_parity`: equalize marginal risk contributions
- `max_diversification`: maximize `(w'σ) / sqrt(w'Σw)`
- `return_risk_penalty`: maximize `w'μ - λ sqrt(w'Σw)`

If SLSQP does not converge, `fallback_used=True` is explicitly reported with the solver message — never silently replaced with arbitrary weights.
