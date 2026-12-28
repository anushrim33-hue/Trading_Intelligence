# Paper Account Isolation

- Every `paper_accounts` row includes `owner_id` (nullable FK referencing `users.user_id`, indexed).
- When a user authenticates, all account creation binds `owner_id = user.user_id`.
- `GET /api/v1/paper-trading/accounts`, `/orders`, and `/fills` automatically filter to the caller's owned accounts unless caller role is `ADMIN`.
- Every account-specific route (`/portfolio`, `/ledger`, `/snapshots`, `/kill-switch`, `/mark-price`, `/orders/{id}/fill`, `/orders/{id}/cancel`) verifies ownership via `_assert_account_access` and returns `403 Forbidden` on cross-user access attempts.
