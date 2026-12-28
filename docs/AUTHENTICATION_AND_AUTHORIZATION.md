# Authentication & Authorization

- **Password Storage:** `bcrypt` salted hashes (`rounds=12`). Plaintext passwords are never stored; `password_hash` is never returned by APIs.
- **Tokens:** `PyJWT` HS256 signed JWTs carrying `sub`, `username`, `role`, `jti`, `iat`, `exp`. Configurable TTL via `ACCESS_TOKEN_EXPIRE_MINUTES`.
- **Logout Revocation:** `POST /api/v1/auth/logout` stores `jti` in `revoked_tokens`; revoked tokens immediately fail verification with `401`.
- **Roles:** `ADMIN`, `RESEARCHER`, `PAPER_TRADER`, `READ_ONLY`.
  - First registered user bootstraps as `ADMIN`.
  - Subsequent registrations require `ADMIN`.
  - `READ_ONLY` cannot create accounts, submit orders, or mutate workspace state.
  - `RESEARCHER` / `ADMIN` manage experiments, backtests, and model registration.
  - Only `ADMIN` may approve a model for `APPROVED_FOR_PAPER_TRADING` or list platform users.
- **Production Enforcement:** `Settings` validator forbids `enforce_user_auth=False` or weak/default `AUTH_SECRET_KEY` when `app_env="production"`.
