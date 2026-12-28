# Strategy-Regime Compatibility

`score_strategy_regime_compatibility()` evaluates strategies against regime alignment, historical return mean, and sample size (flagging `SMALL_SAMPLE_WARNING` when `n < 20`). Outputs are strictly `research_only=True` and never place orders or override risk controls.
