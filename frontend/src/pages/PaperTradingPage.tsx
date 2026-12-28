import { useCallback, useEffect, useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  cancelPaperOrder,
  createPaperAccount,
  fetchPaperAccounts,
  fetchPaperFills,
  fetchPaperOrders,
  fetchPaperPortfolio,
  fetchPaperSnapshots,
  fillPaperOrder,
  submitPaperOrder,
  toggleKillSwitch,
} from "../services/api";
import type {
  PaperAccount,
  PaperFill,
  PaperOrder,
  PaperPortfolioSummary,
  SnapshotPoint,
  TrackMode,
} from "../types/terminal";

interface PaperTradingPageProps {
  selectedTrack: TrackMode;
}

export function PaperTradingPage({ selectedTrack }: PaperTradingPageProps) {
  const [accounts, setAccounts] = useState<PaperAccount[]>([]);
  const [selectedId, setSelectedId] = useState<string>("");
  const [portfolio, setPortfolio] = useState<PaperPortfolioSummary | null>(null);
  const [orders, setOrders] = useState<PaperOrder[]>([]);
  const [fills, setFills] = useState<PaperFill[]>([]);
  const [snapshots, setSnapshots] = useState<SnapshotPoint[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  // Account creation
  const [newName, setNewName] = useState("Research Paper Account");
  const [newCapital, setNewCapital] = useState("1000000");

  // Order ticket
  const [symbol, setSymbol] = useState("RELIANCE");
  const [side, setSide] = useState<"BUY" | "SELL">("BUY");
  const [orderType, setOrderType] = useState<"LIMIT" | "MARKET">("LIMIT");
  const [qty, setQty] = useState("10");
  const [limitPrice, setLimitPrice] = useState("2500");

  const loadAccounts = useCallback(async () => {
    const res = await fetchPaperAccounts();
    setAccounts(res.accounts);
    if (!selectedId && res.accounts.length > 0) {
      setSelectedId(res.accounts[0].account_id);
    }
  }, [selectedId]);

  const loadAccountDetail = useCallback(async (accountId: string) => {
    if (!accountId) return;
    const [port, ord, fl, sn] = await Promise.all([
      fetchPaperPortfolio(accountId),
      fetchPaperOrders(accountId),
      fetchPaperFills(accountId),
      fetchPaperSnapshots(accountId),
    ]);
    setPortfolio(port.portfolio);
    setOrders(ord.orders);
    setFills(fl.fills);
    setSnapshots(sn.snapshots);
  }, []);

  useEffect(() => {
    loadAccounts().catch((err) => setError(err instanceof Error ? err.message : "Failed to load accounts."));
  }, [loadAccounts]);

  useEffect(() => {
    if (!selectedId) return;
    loadAccountDetail(selectedId).catch((err) =>
      setError(err instanceof Error ? err.message : "Failed to load account details.")
    );
  }, [selectedId, loadAccountDetail]);

  const handleCreateAccount = async () => {
    setError(null);
    setNotice(null);
    try {
      const res = await createPaperAccount({
        name: newName,
        track: selectedTrack,
        starting_capital: Number(newCapital),
      });
      await loadAccounts();
      setSelectedId(res.account.account_id);
      setNotice(`Created virtual paper account ${res.account.account_id}.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Account creation failed.");
    }
  };

  const handleSubmitOrder = async () => {
    if (!selectedId) return;
    setError(null);
    setNotice(null);
    try {
      const res = await submitPaperOrder({
        account_id: selectedId,
        symbol,
        side,
        order_type: orderType,
        quantity: Number(qty),
        ...(orderType === "LIMIT" ? { limit_price: Number(limitPrice) } : { reference_price: Number(limitPrice) }),
      });
      await loadAccountDetail(selectedId);
      if (res.order.status === "REJECTED") {
        setError(res.order.rejection_reason || "Order rejected by server-side risk check.");
      } else {
        setNotice(`Simulated order ${res.order.order_id} submitted (${res.order.status}).`);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Order submission failed.");
    }
  };

  const handleSimulateFill = async (order: PaperOrder) => {
    setError(null);
    setNotice(null);
    try {
      const price = order.limit_price ?? Number(limitPrice);
      const res = await fillPaperOrder(order.order_id, order.remaining_quantity, price);
      await loadAccountDetail(selectedId);
      setNotice(`Simulated fill ${res.fill.fill_id}: ${res.fill.quantity} @ ${res.fill.fill_price}.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Fill simulation failed.");
    }
  };

  const handleCancelOrder = async (orderId: string) => {
    setError(null);
    try {
      await cancelPaperOrder(orderId);
      await loadAccountDetail(selectedId);
      setNotice(`Order ${orderId} cancelled.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Cancel failed.");
    }
  };

  const handleKillSwitch = async () => {
    if (!portfolio) return;
    const next = portfolio.kill_switch_state === "HALTED" ? "ACTIVE" : "HALTED";
    try {
      await toggleKillSwitch(portfolio.account_id, next, `Manual toggle via terminal to ${next}`);
      await loadAccountDetail(portfolio.account_id);
      setNotice(`Kill switch set to ${next}.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Kill switch update failed.");
    }
  };

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Paper Trading Terminal</h1>
          <p className="page-subtitle">
            Simulated virtual accounts only — no live broker, no real-money execution, placeholder cost schedule
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <select
            className="select"
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
            aria-label="Select Paper Account"
          >
            {accounts.length === 0 && <option value="">No accounts yet</option>}
            {accounts.map((a) => (
              <option key={a.account_id} value={a.account_id}>
                {a.name} ({a.track})
              </option>
            ))}
          </select>
          {portfolio && (
            <button
              type="button"
              className={`btn ${portfolio.kill_switch_state === "HALTED" ? "btn-primary" : "btn-danger"}`}
              onClick={handleKillSwitch}
            >
              {portfolio.kill_switch_state === "HALTED" ? "Reset Kill Switch" : "Halt (Kill Switch)"}
            </button>
          )}
        </div>
      </div>

      {error && <div className="banner-err">{error}</div>}
      {notice && <div className="banner-warn">{notice}</div>}

      <div className="panel">
        <div className="panel-header">
          <h2 className="panel-title">Create Virtual Paper Account</h2>
          <span className="badge badge-purple">INR · Simulated Capital</span>
        </div>
        <div className="form-grid">
          <div className="field">
            <label>Account Name</label>
            <input className="input" value={newName} onChange={(e) => setNewName(e.target.value)} />
          </div>
          <div className="field">
            <label>Starting Capital (INR)</label>
            <input className="input" type="number" value={newCapital} onChange={(e) => setNewCapital(e.target.value)} />
          </div>
          <button type="button" className="btn btn-primary" onClick={handleCreateAccount}>
            Create Account ({selectedTrack})
          </button>
        </div>
      </div>

      {portfolio && (
        <>
          <div className="grid-4">
            <div className="panel">
              <div className="kpi-label">Paper Equity</div>
              <div className="kpi-value mono">₹{portfolio.equity.toLocaleString("en-IN")}</div>
              <div className="kpi-foot">Starting ₹{portfolio.starting_capital.toLocaleString("en-IN")}</div>
            </div>
            <div className="panel">
              <div className="kpi-label">Cash Balance</div>
              <div className="kpi-value mono">₹{portfolio.cash_balance.toLocaleString("en-IN")}</div>
              <div className="kpi-foot">Total costs ₹{portfolio.total_costs.toFixed(2)}</div>
            </div>
            <div className="panel">
              <div className="kpi-label">Realized / Unrealized P&amp;L</div>
              <div className={`kpi-value mono ${portfolio.realized_pnl + portfolio.unrealized_pnl >= 0 ? "text-green" : "text-red"}`}>
                ₹{(portfolio.realized_pnl + portfolio.unrealized_pnl).toFixed(2)}
              </div>
              <div className="kpi-foot">
                R: ₹{portfolio.realized_pnl.toFixed(2)} · U: ₹{portfolio.unrealized_pnl.toFixed(2)}
              </div>
            </div>
            <div className="panel">
              <div className="kpi-label">Kill Switch</div>
              <div className="kpi-value">
                <span className={`badge ${portfolio.kill_switch_state === "ACTIVE" ? "badge-green" : "badge-red"}`}>
                  {portfolio.kill_switch_state}
                </span>
              </div>
              <div className="kpi-foot">Gross exp: {portfolio.gross_exposure_pct.toFixed(1)}%</div>
            </div>
          </div>

          <div className="grid-2">
            <div className="panel">
              <div className="panel-header">
                <h2 className="panel-title">Simulated Order Ticket</h2>
                <span className="badge badge-blue">Server-Side Risk Checks</span>
              </div>
              <div className="form-grid">
                <div className="field">
                  <label>Symbol</label>
                  <input className="input" value={symbol} onChange={(e) => setSymbol(e.target.value)} />
                </div>
                <div className="field">
                  <label>Side</label>
                  <select className="select" value={side} onChange={(e) => setSide(e.target.value as "BUY" | "SELL")}>
                    <option value="BUY">BUY</option>
                    <option value="SELL">SELL</option>
                  </select>
                </div>
                <div className="field">
                  <label>Type</label>
                  <select className="select" value={orderType} onChange={(e) => setOrderType(e.target.value as "LIMIT" | "MARKET")}>
                    <option value="LIMIT">LIMIT</option>
                    <option value="MARKET">MARKET</option>
                  </select>
                </div>
                <div className="field">
                  <label>Qty</label>
                  <input className="input" type="number" value={qty} onChange={(e) => setQty(e.target.value)} />
                </div>
                <div className="field">
                  <label>{orderType === "LIMIT" ? "Limit Price" : "Ref Price"}</label>
                  <input className="input" type="number" value={limitPrice} onChange={(e) => setLimitPrice(e.target.value)} />
                </div>
                <button type="button" className="btn btn-primary" onClick={handleSubmitOrder}>
                  Submit Simulated Order
                </button>
              </div>
            </div>

            <div className="panel">
              <div className="panel-header">
                <h2 className="panel-title">Equity Snapshots</h2>
                <span className="badge badge-purple">{snapshots.length} pts</span>
              </div>
              <div style={{ width: "100%", height: 180 }}>
                <ResponsiveContainer>
                  <AreaChart data={snapshots}>
                    <CartesianGrid stroke="#1e2a45" strokeDasharray="3 3" />
                    <XAxis dataKey="snapshot_id" hide />
                    <YAxis stroke="#93a1be" fontSize={11} domain={["auto", "auto"]} />
                    <Tooltip
                      contentStyle={{ background: "#0d1322", border: "1px solid #2b3b60", borderRadius: 6 }}
                    />
                    <Area type="monotone" dataKey="equity" stroke="#10b981" fill="rgba(16,185,129,0.2)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="panel">
            <div className="panel-header">
              <h2 className="panel-title">Orders ({orders.length})</h2>
            </div>
            <div className="table-wrap">
              {orders.length === 0 ? (
                <div className="empty-state">No simulated orders yet.</div>
              ) : (
                <table>
                  <thead>
                    <tr>
                      <th>Order ID</th>
                      <th>Symbol</th>
                      <th>Side</th>
                      <th>Type</th>
                      <th>Qty</th>
                      <th>Filled</th>
                      <th>Limit</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {orders.map((o) => (
                      <tr key={o.order_id}>
                        <td className="mono">{o.order_id}</td>
                        <td className="mono">{o.symbol}</td>
                        <td className={o.side === "BUY" ? "text-green" : "text-red"}>{o.side}</td>
                        <td>{o.order_type}</td>
                        <td className="mono">{o.quantity}</td>
                        <td className="mono">{o.filled_quantity}</td>
                        <td className="mono">{o.limit_price ?? "MKT"}</td>
                        <td>
                          <span
                            className={`badge ${
                              o.status === "FILLED"
                                ? "badge-green"
                                : o.status === "REJECTED" || o.status === "CANCELLED"
                                ? "badge-red"
                                : "badge-amber"
                            }`}
                          >
                            {o.status}
                          </span>
                        </td>
                        <td style={{ display: "flex", gap: 6 }}>
                          {(o.status === "OPEN" || o.status === "PARTIALLY_FILLED") && (
                            <>
                              <button type="button" className="btn btn-sm" onClick={() => handleSimulateFill(o)}>
                                Simulate Fill
                              </button>
                              <button type="button" className="btn btn-sm btn-danger" onClick={() => handleCancelOrder(o.order_id)}>
                                Cancel
                              </button>
                            </>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>

          <div className="panel">
            <div className="panel-header">
              <h2 className="panel-title">Simulated Fills ({fills.length})</h2>
            </div>
            <div className="table-wrap">
              {fills.length === 0 ? (
                <div className="empty-state">No simulated fills recorded yet.</div>
              ) : (
                <table>
                  <thead>
                    <tr>
                      <th>Fill ID</th>
                      <th>Symbol</th>
                      <th>Side</th>
                      <th>Qty</th>
                      <th>Price</th>
                      <th>Gross Value</th>
                      <th>Est. Costs</th>
                      <th>Realized P&amp;L</th>
                    </tr>
                  </thead>
                  <tbody>
                    {fills.map((f) => (
                      <tr key={f.fill_id}>
                        <td className="mono">{f.fill_id}</td>
                        <td className="mono">{f.symbol}</td>
                        <td>{f.side}</td>
                        <td className="mono">{f.quantity}</td>
                        <td className="mono">₹{f.fill_price.toFixed(2)}</td>
                        <td className="mono">₹{f.gross_value.toFixed(2)}</td>
                        <td className="mono">₹{f.total_cost.toFixed(2)}</td>
                        <td className={`mono ${f.realized_pnl >= 0 ? "text-green" : "text-red"}`}>
                          ₹{f.realized_pnl.toFixed(2)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </>
      )}
    </>
  );
}
