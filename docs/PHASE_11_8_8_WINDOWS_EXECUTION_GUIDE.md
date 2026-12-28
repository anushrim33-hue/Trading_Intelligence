# Phase 11.8.8 — Windows PowerShell Execution Guide

Run these commands from your **host Windows PowerShell** (with Docker Desktop running):

```powershell
# 1. Move to project directory
Set-Location C:\Users\anuss\.gemini\antigravity\scratch\trading-intelligence-system

# 2. Start PostgreSQL container (if not already running)
docker compose -f docker-compose.postgres.yml up -d

# 3. Point ONLY to a disposable test database (name must contain test/tmp/disposable)
$env:TEST_POSTGRES_URL = "postgresql+psycopg://postgres:<YOUR_LOCAL_PASSWORD>@localhost:5432/tis_test"

# 4. Run the 9-check PostgreSQL verification script
python scripts/verify_phase11_8_8_postgres.py

# 5. Run the Phase 10.3 PostgreSQL pytest suite
python -m pytest tests/test_phase10_3_postgres.py -v
```

Paste the stdout output of Steps 4 and 5 back to close PostgreSQL verification (never paste your password!).
