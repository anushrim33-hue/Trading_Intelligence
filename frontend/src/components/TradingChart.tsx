import { useEffect, useRef, useState } from "react";
import {
  AreaSeries,
  CandlestickSeries,
  ColorType,
  CrosshairMode,
  HistogramSeries,
  LineSeries,
  LineStyle,
  createChart,
  type IChartApi,
  type ISeriesApi,
  type MouseEventParams,
  type Time,
} from "lightweight-charts";
import { AlertTriangle, BarChart2, Loader2, Maximize2 } from "lucide-react";
import type { HistoryBar, HistoryResponse, Timeframe } from "../types/terminal";
import { formatNumber, formatVolume } from "../services/terminalApi";

const TIMEFRAMES: Timeframe[] = ["1D", "1W", "1M", "3M", "6M", "1Y", "5Y", "ALL"];

interface OverlayState {
  sma20: boolean;
  sma50: boolean;
  sma200: boolean;
  ema20: boolean;
  bollinger: boolean;
  rsi14: boolean;
  macd: boolean;
}

interface TradingChartProps {
  symbol: string;
  history: HistoryResponse | null;
  loading: boolean;
  error: string | null;
  timeframe: Timeframe;
  onTimeframeChange: (tf: Timeframe) => void;
}

const CHART_COLORS = {
  bg: "#0b0f19",
  grid: "#182032",
  border: "#1f293d",
  text: "#8b98b4",
  up: "#26a69a",
  down: "#ef5350",
  upVol: "rgba(38, 166, 154, 0.35)",
  downVol: "rgba(239, 83, 80, 0.35)",
  sma20: "#f59e0b",
  sma50: "#38bdf8",
  sma200: "#a855f7",
  ema20: "#ec4899",
  bb: "#64748b",
  rsi: "#38bdf8",
  macd: "#38bdf8",
  signal: "#f59e0b",
};

function baseChartOptions(height: number, showTimeScale: boolean) {
  return {
    height,
    layout: {
      background: { type: ColorType.Solid, color: CHART_COLORS.bg },
      textColor: CHART_COLORS.text,
      fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif",
      fontSize: 11,
    },
    grid: {
      vertLines: { color: CHART_COLORS.grid },
      horzLines: { color: CHART_COLORS.grid },
    },
    crosshair: {
      mode: CrosshairMode.Normal,
      vertLine: { color: "#475569", width: 1 as const, style: LineStyle.Dashed },
      horzLine: { color: "#475569", width: 1 as const, style: LineStyle.Dashed },
    },
    rightPriceScale: {
      borderColor: CHART_COLORS.border,
      scaleMargins: { top: 0.08, bottom: 0.24 },
    },
    timeScale: {
      borderColor: CHART_COLORS.border,
      visible: showTimeScale,
      timeVisible: false,
      rightOffset: 6,
      barSpacing: 7,
    },
    handleScroll: { mouseWheel: true, pressedMouseMove: true, horzTouchDrag: true },
    handleScale: { axisPressedMouseMove: true, mouseWheel: true, pinch: true },
  };
}

export function TradingChart({
  symbol,
  history,
  loading,
  error,
  timeframe,
  onTimeframeChange,
}: TradingChartProps) {
  const mainContainerRef = useRef<HTMLDivElement | null>(null);
  const rsiContainerRef = useRef<HTMLDivElement | null>(null);
  const macdContainerRef = useRef<HTMLDivElement | null>(null);

  const mainChartRef = useRef<IChartApi | null>(null);
  const rsiChartRef = useRef<IChartApi | null>(null);
  const macdChartRef = useRef<IChartApi | null>(null);

  const [overlays, setOverlays] = useState<OverlayState>({
    sma20: true,
    sma50: true,
    sma200: false,
    ema20: false,
    bollinger: false,
    rsi14: true,
    macd: false,
  });

  const [hoverBar, setHoverBar] = useState<HistoryBar | null>(null);

  const bars = history?.bars ?? [];
  const lastBar = bars.length > 0 ? bars[bars.length - 1] : null;
  const activeBar = hoverBar ?? lastBar;
  const avail = history?.indicator_availability ?? {};
  const isIndexCloseOnly = history?.series_type === "INDEX_CLOSE_ONLY";

  const toggle = (key: keyof OverlayState) =>
    setOverlays((prev) => ({ ...prev, [key]: !prev[key] }));

  useEffect(() => {
    setHoverBar(null);
  }, [symbol, timeframe, history?.returned_bars]);

  // Main Candlestick / Area + Volume + Overlays
  useEffect(() => {
    const el = mainContainerRef.current;
    if (!el || bars.length === 0) return;

    const chart = createChart(el, {
      ...baseChartOptions(390, !overlays.rsi14 && !overlays.macd),
      width: el.clientWidth || 700,
    });
    mainChartRef.current = chart;

    let priceSeries: ISeriesApi<"Candlestick"> | ISeriesApi<"Area">;
    if (isIndexCloseOnly) {
      priceSeries = chart.addSeries(AreaSeries, {
        lineColor: "#38bdf8",
        topColor: "rgba(56, 189, 248, 0.25)",
        bottomColor: "rgba(56, 189, 248, 0.01)",
        lineWidth: 2,
      });
      priceSeries.setData(
        bars
          .filter((b) => b.close !== null)
          .map((b) => ({ time: b.time as Time, value: b.close as number }))
      );
    } else {
      priceSeries = chart.addSeries(CandlestickSeries, {
        upColor: CHART_COLORS.up,
        downColor: CHART_COLORS.down,
        borderVisible: false,
        wickUpColor: CHART_COLORS.up,
        wickDownColor: CHART_COLORS.down,
      });
      priceSeries.setData(
        bars
          .filter((b) => b.open !== null && b.high !== null && b.low !== null && b.close !== null)
          .map((b) => ({
            time: b.time as Time,
            open: b.open as number,
            high: b.high as number,
            low: b.low as number,
            close: b.close as number,
          }))
      );

      // Volume histogram on bottom overlay scale
      const volSeries = chart.addSeries(HistogramSeries, {
        priceFormat: { type: "volume" },
        priceScaleId: "volume",
      });
      chart.priceScale("volume").applyOptions({
        scaleMargins: { top: 0.8, bottom: 0 },
      });
      volSeries.setData(
        bars
          .filter((b) => b.volume !== null)
          .map((b) => ({
            time: b.time as Time,
            value: b.volume as number,
            color:
              (b.close ?? 0) >= (b.open ?? 0) ? CHART_COLORS.upVol : CHART_COLORS.downVol,
          }))
      );
    }

    const addLineOverlay = (
      key: keyof HistoryBar,
      color: string,
      title: string,
      dashed = false
    ) => {
      const data = bars
        .filter((b) => b[key] !== null && b[key] !== undefined)
        .map((b) => ({ time: b.time as Time, value: b[key] as number }));
      if (data.length === 0) return;
      const line = chart.addSeries(LineSeries, {
        color,
        lineWidth: 1,
        lineStyle: dashed ? LineStyle.Dashed : LineStyle.Solid,
        priceLineVisible: false,
        lastValueVisible: false,
        title,
      });
      line.setData(data);
    };

    if (overlays.sma20) addLineOverlay("sma20", CHART_COLORS.sma20, "SMA20");
    if (overlays.sma50) addLineOverlay("sma50", CHART_COLORS.sma50, "SMA50");
    if (overlays.sma200) addLineOverlay("sma200", CHART_COLORS.sma200, "SMA200");
    if (overlays.ema20) addLineOverlay("ema20", CHART_COLORS.ema20, "EMA20", true);
    if (overlays.bollinger) {
      addLineOverlay("bb_upper", CHART_COLORS.bb, "BB+", true);
      addLineOverlay("bb_middle", "#475569", "BB", false);
      addLineOverlay("bb_lower", CHART_COLORS.bb, "BB-", true);
    }

    const byTime = new Map(bars.map((b) => [b.time, b]));
    const handleCrosshair = (param: MouseEventParams<Time>) => {
      if (!param.time) {
        setHoverBar(null);
        return;
      }
      const key = String(param.time);
      const match = byTime.get(key);
      if (match) setHoverBar(match);
    };
    chart.subscribeCrosshairMove(handleCrosshair);

    chart.timeScale().fitContent();

    const ro = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const w = Math.floor(entry.contentRect.width);
        if (w > 0) chart.applyOptions({ width: w });
      }
    });
    ro.observe(el);

    return () => {
      ro.disconnect();
      chart.unsubscribeCrosshairMove(handleCrosshair);
      chart.remove();
      mainChartRef.current = null;
    };
  }, [bars, isIndexCloseOnly, overlays.sma20, overlays.sma50, overlays.sma200, overlays.ema20, overlays.bollinger, overlays.rsi14, overlays.macd]);

  // RSI 14 Panel
  useEffect(() => {
    const el = rsiContainerRef.current;
    if (!el || !overlays.rsi14 || bars.length === 0) return;
    const rsiData = bars
      .filter((b) => b.rsi14 !== null)
      .map((b) => ({ time: b.time as Time, value: b.rsi14 as number }));
    if (rsiData.length === 0) return;

    const chart = createChart(el, {
      ...baseChartOptions(115, !overlays.macd),
      rightPriceScale: {
        borderColor: CHART_COLORS.border,
        scaleMargins: { top: 0.12, bottom: 0.12 },
      },
      width: el.clientWidth || 700,
    });
    rsiChartRef.current = chart;

    const s = chart.addSeries(LineSeries, {
      color: CHART_COLORS.rsi,
      lineWidth: 2,
      priceLineVisible: false,
      title: "RSI 14",
    });
    s.setData(rsiData);
    s.createPriceLine({ price: 70, color: "rgba(239,83,80,0.45)", lineWidth: 1, lineStyle: LineStyle.Dashed, axisLabelVisible: true, title: "" });
    s.createPriceLine({ price: 30, color: "rgba(38,166,154,0.45)", lineWidth: 1, lineStyle: LineStyle.Dashed, axisLabelVisible: true, title: "" });

    chart.timeScale().fitContent();

    const ro = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const w = Math.floor(entry.contentRect.width);
        if (w > 0) chart.applyOptions({ width: w });
      }
    });
    ro.observe(el);

    return () => {
      ro.disconnect();
      chart.remove();
      rsiChartRef.current = null;
    };
  }, [bars, overlays.rsi14, overlays.macd]);

  // MACD Panel
  useEffect(() => {
    const el = macdContainerRef.current;
    if (!el || !overlays.macd || bars.length === 0) return;
    const macdData = bars
      .filter((b) => b.macd !== null)
      .map((b) => ({ time: b.time as Time, value: b.macd as number }));
    if (macdData.length === 0) return;

    const chart = createChart(el, {
      ...baseChartOptions(125, true),
      rightPriceScale: {
        borderColor: CHART_COLORS.border,
        scaleMargins: { top: 0.15, bottom: 0.15 },
      },
      width: el.clientWidth || 700,
    });
    macdChartRef.current = chart;

    const hist = chart.addSeries(HistogramSeries, {
      priceLineVisible: false,
      lastValueVisible: false,
    });
    hist.setData(
      bars
        .filter((b) => b.macd_hist !== null)
        .map((b) => ({
          time: b.time as Time,
          value: b.macd_hist as number,
          color: (b.macd_hist ?? 0) >= 0 ? "rgba(38,166,154,0.55)" : "rgba(239,83,80,0.55)",
        }))
    );

    const ml = chart.addSeries(LineSeries, {
      color: CHART_COLORS.macd,
      lineWidth: 1,
      priceLineVisible: false,
      title: "MACD",
    });
    ml.setData(macdData);

    const sigData = bars
      .filter((b) => b.macd_signal !== null)
      .map((b) => ({ time: b.time as Time, value: b.macd_signal as number }));
    if (sigData.length > 0) {
      const sl = chart.addSeries(LineSeries, {
        color: CHART_COLORS.signal,
        lineWidth: 1,
        priceLineVisible: false,
        title: "Sig",
      });
      sl.setData(sigData);
    }

    chart.timeScale().fitContent();

    const ro = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const w = Math.floor(entry.contentRect.width);
        if (w > 0) chart.applyOptions({ width: w });
      }
    });
    ro.observe(el);

    return () => {
      ro.disconnect();
      chart.remove();
      macdChartRef.current = null;
    };
  }, [bars, overlays.macd]);

  // Bidirectional time-range sync (main -> sub-panels)
  useEffect(() => {
    const main = mainChartRef.current;
    if (!main) return;
    const sync = () => {
      const range = main.timeScale().getVisibleLogicalRange();
      if (!range) return;
      if (rsiChartRef.current) rsiChartRef.current.timeScale().setVisibleLogicalRange(range);
      if (macdChartRef.current) macdChartRef.current.timeScale().setVisibleLogicalRange(range);
    };
    main.timeScale().subscribeVisibleLogicalRangeChange(sync);
    return () => {
      main.timeScale().unsubscribeVisibleLogicalRangeChange(sync);
    };
  }, [bars, overlays.rsi14, overlays.macd]);

  const handleFit = () => {
    mainChartRef.current?.timeScale().fitContent();
    rsiChartRef.current?.timeScale().fitContent();
    macdChartRef.current?.timeScale().fitContent();
  };

  const dayChg =
    activeBar && activeBar.close !== null && activeBar.open !== null
      ? activeBar.close - activeBar.open
      : null;
  const isUp = dayChg !== null ? dayChg >= 0 : true;

  return (
    <div className="chart-shell">
      {/* Toolbar: Timeframes + Indicator Toggles */}
      <div className="chart-toolbar">
        <div className="chart-tf-group" role="group" aria-label="Timeframe Selector">
          {TIMEFRAMES.map((tf) => (
            <button
              key={tf}
              type="button"
              className={`tf-btn ${timeframe === tf ? "active" : ""}`}
              onClick={() => onTimeframeChange(tf)}
            >
              {tf}
            </button>
          ))}
        </div>

        <div className="chart-ind-group" role="group" aria-label="Technical Indicators">
          <button
            type="button"
            className={`ind-btn ${overlays.sma20 ? "active amber" : ""}`}
            onClick={() => toggle("sma20")}
            title={avail.sma20 === false ? "Insufficient history for SMA 20" : "Toggle SMA 20"}
          >
            SMA20
          </button>
          <button
            type="button"
            className={`ind-btn ${overlays.sma50 ? "active sky" : ""}`}
            onClick={() => toggle("sma50")}
            title={avail.sma50 === false ? "Insufficient history for SMA 50" : "Toggle SMA 50"}
          >
            SMA50
          </button>
          <button
            type="button"
            className={`ind-btn ${overlays.sma200 ? "active purple" : ""}`}
            onClick={() => toggle("sma200")}
            title={avail.sma200 === false ? "Insufficient history for SMA 200" : "Toggle SMA 200"}
          >
            SMA200
          </button>
          <button
            type="button"
            className={`ind-btn ${overlays.ema20 ? "active pink" : ""}`}
            onClick={() => toggle("ema20")}
            title={avail.ema20 === false ? "Insufficient history for EMA 20" : "Toggle EMA 20"}
          >
            EMA20
          </button>
          <button
            type="button"
            className={`ind-btn ${overlays.bollinger ? "active slate" : ""}`}
            onClick={() => toggle("bollinger")}
            title={avail.bollinger === false ? "Insufficient history for Bollinger Bands" : "Toggle Bollinger Bands (20,2)"}
          >
            BB
          </button>
          <span className="chart-sep" />
          <button
            type="button"
            className={`ind-btn ${overlays.rsi14 ? "active sky" : ""}`}
            onClick={() => toggle("rsi14")}
          >
            RSI14
          </button>
          <button
            type="button"
            className={`ind-btn ${overlays.macd ? "active amber" : ""}`}
            onClick={() => toggle("macd")}
          >
            MACD
          </button>
          <button type="button" className="ind-btn" onClick={handleFit} title="Reset zoom">
            <Maximize2 size={12} />
          </button>
        </div>
      </div>

      {/* Live OHLCV Crosshair Legend */}
      <div className="chart-legend">
        <span className="legend-sym">
          <BarChart2 size={13} />
          {symbol}
        </span>
        <span className="legend-tag">{isIndexCloseOnly ? "INDEX CLOSE" : "NSE · EQ · EOD"}</span>
        {activeBar && (
          <>
            <span className="legend-kv mono">
              <span className="lbl">DATE</span> {activeBar.time}
            </span>
            {!isIndexCloseOnly && (
              <>
                <span className="legend-kv mono">
                  <span className="lbl">O</span>{" "}
                  <span className={isUp ? "up" : "down"}>{formatNumber(activeBar.open)}</span>
                </span>
                <span className="legend-kv mono">
                  <span className="lbl">H</span>{" "}
                  <span className={isUp ? "up" : "down"}>{formatNumber(activeBar.high)}</span>
                </span>
                <span className="legend-kv mono">
                  <span className="lbl">L</span>{" "}
                  <span className={isUp ? "up" : "down"}>{formatNumber(activeBar.low)}</span>
                </span>
              </>
            )}
            <span className="legend-kv mono">
              <span className="lbl">C</span>{" "}
              <span className={isUp ? "up" : "down"}>{formatNumber(activeBar.close)}</span>
            </span>
            {!isIndexCloseOnly && activeBar.volume !== null && (
              <span className="legend-kv mono">
                <span className="lbl">VOL</span> {formatVolume(activeBar.volume)}
              </span>
            )}
            {overlays.sma20 && activeBar.sma20 !== null && (
              <span className="legend-kv mono" style={{ color: CHART_COLORS.sma20 }}>
                SMA20 {formatNumber(activeBar.sma20)}
              </span>
            )}
            {overlays.sma50 && activeBar.sma50 !== null && (
              <span className="legend-kv mono" style={{ color: CHART_COLORS.sma50 }}>
                SMA50 {formatNumber(activeBar.sma50)}
              </span>
            )}
            {overlays.sma200 && activeBar.sma200 !== null && (
              <span className="legend-kv mono" style={{ color: CHART_COLORS.sma200 }}>
                SMA200 {formatNumber(activeBar.sma200)}
              </span>
            )}
            {overlays.ema20 && activeBar.ema20 !== null && (
              <span className="legend-kv mono" style={{ color: CHART_COLORS.ema20 }}>
                EMA20 {formatNumber(activeBar.ema20)}
              </span>
            )}
          </>
        )}
      </div>

      {/* Granularity / Data Honesty Banner */}
      {history?.granularity_note && (
        <div className="chart-note">
          <AlertTriangle size={12} />
          <span>{history.granularity_note}</span>
        </div>
      )}

      {/* Main Chart Body */}
      <div className="chart-stage">
        {loading && (
          <div className="chart-overlay-state">
            <Loader2 size={20} className="spin" />
            <span>Loading {symbol} ({timeframe}) from NSE archive…</span>
          </div>
        )}
        {!loading && error && (
          <div className="chart-overlay-state error">
            <AlertTriangle size={18} />
            <span>{error}</span>
          </div>
        )}
        {!loading && !error && bars.length === 0 && (
          <div className="chart-overlay-state">
            <span>No historical bars available for {symbol}.</span>
          </div>
        )}
        <div ref={mainContainerRef} className="chart-canvas" />
      </div>

      {/* RSI 14 Panel */}
      {overlays.rsi14 && !loading && !error && bars.length > 0 && (
        <div className="subchart-wrap">
          <div className="subchart-label">
            <span>RSI (14)</span>
            <span className="mono" style={{ color: CHART_COLORS.rsi }}>
              {activeBar?.rsi14 !== null && activeBar?.rsi14 !== undefined
                ? formatNumber(activeBar.rsi14, 2)
                : avail.rsi14 === false
                ? "INSUFFICIENT HISTORY"
                : "—"}
            </span>
          </div>
          <div ref={rsiContainerRef} className="chart-canvas" />
        </div>
      )}

      {/* MACD Panel */}
      {overlays.macd && !loading && !error && bars.length > 0 && (
        <div className="subchart-wrap">
          <div className="subchart-label">
            <span>MACD (12, 26, 9)</span>
            <span className="mono" style={{ color: CHART_COLORS.macd }}>
              {activeBar?.macd !== null && activeBar?.macd !== undefined
                ? `M ${formatNumber(activeBar.macd, 2)} · S ${formatNumber(activeBar.macd_signal, 2)} · H ${formatNumber(activeBar.macd_hist, 2)}`
                : avail.macd === false
                ? "INSUFFICIENT HISTORY"
                : "—"}
            </span>
          </div>
          <div ref={macdContainerRef} className="chart-canvas" />
        </div>
      )}

      {/* Chart Footer Metadata */}
      <div className="chart-footer">
        <span>
          Source: <strong>{history?.source ?? "Official NSE Daily Bhavcopy"}</strong>
        </span>
        <span>
          {history?.price_adjustment === "UNADJUSTED_RAW_BHAVCOPY"
            ? "Unadjusted EOD prices · "
            : ""}
          Bars: <strong className="mono">{history?.returned_bars ?? 0}</strong> /{" "}
          <span className="mono">{history?.total_history_bars ?? 0}</span>
        </span>
      </div>
    </div>
  );
}
