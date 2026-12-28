"""Read-only Trading Terminal Market Data API tests."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.api.routes import terminal_market
from app.main import app


client = TestClient(app)


def test_terminal_summary_returns_real_tri_and_honest_missing_indices() -> None:
    if not terminal_market.PARQUET_PATH.exists():
        pytest.skip("Parquet market cache not built yet.")
    resp = client.get("/api/v1/terminal/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["live_feed_connected"] is False
    assert data["data_mode"] == "HISTORICAL_EOD_ARCHIVE"
    assert data["total_sessions"] > 2000
    assert data["indices"]["nifty50"]["value"] is None
    assert data["indices"]["nifty_bank"]["value"] is None
    assert data["indices"]["nifty500_tri"]["value"] is not None
    assert data["breadth"]["advancers"] + data["breadth"]["decliners"] + data["breadth"]["unchanged"] == data["breadth"]["evaluated"]


def test_terminal_watchlist_pagination_and_search() -> None:
    if not terminal_market.PARQUET_PATH.exists():
        pytest.skip("Parquet market cache not built yet.")
    resp = client.get("/api/v1/terminal/watchlist?universe=nifty50&limit=10&offset=0")
    assert resp.status_code == 200
    data = resp.json()
    assert data["universe"] == "nifty50"
    assert len(data["items"]) <= 10
    assert data["total"] > 0

    search_resp = client.get("/api/v1/terminal/watchlist?universe=all&search=RELIANCE&limit=5")
    assert search_resp.status_code == 200
    assert any(i["symbol"] == "RELIANCE" for i in search_resp.json()["items"])


def test_terminal_history_equity_ohlcv_and_1d_honesty_note() -> None:
    if not terminal_market.PARQUET_PATH.exists():
        pytest.skip("Parquet market cache not built yet.")
    resp = client.get("/api/v1/terminal/history/RELIANCE?timeframe=1Y")
    assert resp.status_code == 200
    data = resp.json()
    assert data["symbol"] == "RELIANCE"
    assert data["series_type"] == "EQUITY_OHLCV"
    assert data["price_adjustment"] == "UNADJUSTED_RAW_BHAVCOPY"
    assert data["returned_bars"] > 100
    last = data["bars"][-1]
    assert last["high"] >= last["low"]
    assert last["sma20"] is not None
    assert last["rsi14"] is not None

    resp_1d = client.get("/api/v1/terminal/history/RELIANCE?timeframe=1D")
    assert resp_1d.status_code == 200
    assert resp_1d.json()["granularity_note"] is not None


def test_terminal_history_nifty500_tri_index_close_only() -> None:
    resp = client.get("/api/v1/terminal/history/NIFTY500_TRI?timeframe=5Y")
    assert resp.status_code == 200
    data = resp.json()
    assert data["series_type"] == "INDEX_CLOSE_ONLY"
    assert data["returned_bars"] > 500
    assert data["bars"][-1]["volume"] is None


def test_terminal_history_unknown_symbol_returns_404() -> None:
    if not terminal_market.PARQUET_PATH.exists():
        pytest.skip("Parquet market cache not built yet.")
    resp = client.get("/api/v1/terminal/history/NONEXISTENT_XYZ_999?timeframe=1Y")
    assert resp.status_code == 404


def test_terminal_instrument_and_screener() -> None:
    if not terminal_market.PARQUET_PATH.exists():
        pytest.skip("Parquet market cache not built yet.")
    inst = client.get("/api/v1/terminal/instrument/RELIANCE")
    assert inst.status_code == 200
    d = inst.json()
    assert d["symbol"] == "RELIANCE"
    assert d["isin"].startswith("INE")
    assert d["total_sessions"] > 1000

    scr = client.get("/api/v1/terminal/screener?universe=nifty500&change_filter=gainers&limit=20")
    assert scr.status_code == 200
    sd = scr.json()
    assert len(sd["items"]) <= 20
    assert all((i["change_pct"] or 0) > 0 for i in sd["items"])
