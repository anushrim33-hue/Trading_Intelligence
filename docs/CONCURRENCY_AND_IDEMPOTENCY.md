# Concurrency & Order Idempotency

## Transaction Safety
- `PaperTradingService` guards mutating order/fill transactions with `threading.RLock()` on SQLite (avoiding SQLite single-writer lock contention) and emits `SELECT ... FOR UPDATE` on PostgreSQL (`engine.dialect.name == "postgresql"`).
- SQLite `PRAGMA foreign_keys=ON` is enabled on every connection.
- Failed commits explicitly roll back (`session.rollback()`).
- Open `BUY` orders reserve cash (`limit_price * remaining_quantity + est_costs`) and open `SELL` orders reserve held shares so concurrent submissions cannot overspend or oversell.

## Order Idempotency
- `paper_orders` enforces `UniqueConstraint("account_id", "client_order_id")`.
- Computes SHA-256 `payload_hash` of canonical order fields.
- Identical retries with the same `client_order_id` return the original order without creating a duplicate row.
- Conflicting payloads reusing the same `client_order_id` raise `IdempotencyConflictError` (HTTP `409 Conflict`).
