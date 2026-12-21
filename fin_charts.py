import datetime
import json
import math
import random
import statistics
import zlib
import streamlit.components.v1 as components


def _to_float(val):
    if val is None:
        return None
    try:
        f = float(val)
        return None if (math.isnan(f) or math.isinf(f)) else f
    except (TypeError, ValueError):
        return None


def _calc_ema(values, period):
    out = [None] * len(values)
    if len(values) < period or period <= 0:
        return out
    k = 2.0 / (period + 1.0)
    ema = sum(values[:period]) / period
    out[period - 1] = ema
    for i in range(period, len(values)):
        ema = values[i] * k + ema * (1.0 - k)
        out[i] = ema
    return out


def _calc_sma(values, period):
    out = [None] * len(values)
    if len(values) < period or period <= 0:
        return out
    win = sum(values[:period])
    out[period - 1] = win / period
    for i in range(period, len(values)):
        win += values[i] - values[i - period]
        out[i] = win / period
    return out


def _calc_bb(values, period=20, mult=2.0):
    n = len(values)
    upper = [None] * n
    lower = [None] * n
    if n < period:
        return upper, lower
    for i in range(period - 1, n):
        chunk = values[i - period + 1 : i + 1]
        mean = sum(chunk) / period
        sd = statistics.pstdev(chunk) if len(chunk) > 1 else 0.0
        upper[i] = mean + mult * sd
        lower[i] = mean - mult * sd
    return upper, lower


def _calc_rsi(closes, period=14):
    """Wilder's RSI — khớp cách tính TradingView."""
    n = len(closes)
    out = [None] * n
    if n <= period:
        return out

    gains, losses = [], []
    for i in range(1, period + 1):
        diff = closes[i] - closes[i - 1]
        gains.append(max(diff, 0.0))
        losses.append(max(-diff, 0.0))

    avg_g = sum(gains) / period
    avg_l = sum(losses) / period
    if avg_l == 0:
        out[period] = 100.0 if avg_g > 0 else 50.0
    else:
        out[period] = 100.0 - 100.0 / (1.0 + avg_g / avg_l)

    for i in range(period + 1, n):
        diff = closes[i] - closes[i - 1]
        g = max(diff, 0.0)
        l = max(-diff, 0.0)
        avg_g = (avg_g * (period - 1) + g) / period
        avg_l = (avg_l * (period - 1) + l) / period
        if avg_l == 0:
            out[i] = 100.0 if avg_g > 0 else 50.0
        else:
            out[i] = 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    return out


def _calc_macd(closes, fast=12, slow=26, signal=9):
    n = len(closes)
    ef = _calc_ema(closes, fast)
    es = _calc_ema(closes, slow)
    macd = [None] * n
    sig = [None] * n
    hist = [None] * n

    valid_vals, valid_idx = [], []
    for i in range(n):
        if ef[i] is not None and es[i] is not None:
            v = ef[i] - es[i]
            macd[i] = v
            valid_vals.append(v)
            valid_idx.append(i)

    sig_raw = _calc_ema(valid_vals, signal)
    for j, sv in enumerate(sig_raw):
        if sv is not None:
            idx = valid_idx[j]
            sig[idx] = sv
            hist[idx] = macd[idx] - sv
    return macd, sig, hist


def render_analytics_candlestick_chart(
    asset_key,
    asset_name,
    unit,
    prices,
    ma7=None,
    ma20=None,
    support=None,
    resistance=None,
    rsi_target=None,
    bb_upper=None,
    bb_lower=None,
    show_bollinger=False,
    events=None,
    round_num=1,
    chg_1d=None,
    pad_bars=55,
    add_hist_markers=True,
    height=540,
):
    """
    Vẽ biểu đồ nến TradingView Dark (Lightweight Charts v4.2.0) đồng bộ số liệu
    từ render_market_analysis_terminal trong FIN-CITY 2077:
    - Khung 1: Nến + MA7 + MA20 + Volume + Hỗ trợ/Kháng cự + Bollinger + Marker
    - Khung 2: RSI (14) kèm vùng tím 30-70 (neo điểm cuối khớp rsi_target)
    - Khung 3: MACD (12, 26, close, 9) kèm Histogram 4 màu
    """
    real_prices = [_to_float(p) for p in (prices or [])]
    real_prices = [p for p in real_prices if p is not None and p > 0]
    if not real_prices:
        return

    n_real = len(real_prices)
    cur_p = real_prices[-1]
    price_dec = 0 if cur_p >= 1000 else 2
    sup_val = _to_float(support)
    res_val = _to_float(resistance)

    # Tự đo độ biến động thật từ chuỗi giá để mỗi kênh (Trái phiếu/Vàng/VN30/Tech/Coin) có dáng nến riêng
    rets = [
        (real_prices[i] - real_prices[i - 1]) / real_prices[i - 1]
        for i in range(1, n_real)
        if real_prices[i - 1] > 0
    ]
    if len(rets) >= 2:
        sigma = max(0.0045, min(0.085, statistics.stdev(rets) * 0.9))
    else:
        sigma = 0.02

    # Seed cố định theo (asset_key, round_num) để không giật hình mỗi lần Streamlit rerun
    seed_val = zlib.crc32(f"{asset_key}|r{round_num}".encode("utf-8"))
    rng = random.Random(seed_val)

    # Nối lùi pad_bars phiên lịch sử từ đúng real_prices[0] để không có khoảng nhảy (gap)
    pad_bars = max(0, int(pad_bars))
    pad_rev = []
    p_walk = real_prices[0]
    for i in range(pad_bars):
        cycle = sigma * 0.38 * math.sin(2.0 * math.pi * i / 18.0)
        step = max(-0.18, min(0.18, rng.gauss(0.0, sigma) + cycle))
        denom = 1.0 + step
        p_prev = p_walk / denom if denom > 0.25 else p_walk * 0.92
        p_prev = max(real_prices[0] * 0.35, min(real_prices[0] * 2.1, p_prev))
        pad_rev.append(p_prev)
        p_walk = p_prev

    pad_closes = list(reversed(pad_rev))
    all_closes = pad_closes + real_prices
    total_bars = len(all_closes)

    # Quy đổi khối lượng nền hợp lý cho hiển thị (K / M)
    base_vol = 90_000 + int(min(sigma, 0.08) * 6_500_000)

    # Dựng chuỗi thời gian YYYY-MM-DD liên tiếp + nhãn P-14 .. Hiện tại
    end_dt = datetime.date.today()
    start_dt = end_dt - datetime.timedelta(days=total_bars - 1)
    times = [(start_dt + datetime.timedelta(days=i)).isoformat() for i in range(total_bars)]
    label_map = {}
    for i, t in enumerate(times):
        dist_from_end = total_bars - 1 - i
        label_map[t] = "Hiện tại" if dist_from_end == 0 else f"P-{dist_from_end}"

    # Tính các chỉ báo trên toàn chuỗi
    ma7_all = _calc_sma(all_closes, 7)
    ma20_all = _calc_sma(all_closes, 20)
    bb_u_all, bb_l_all = _calc_bb(all_closes, 20, 2.0)
    rsi_all = _calc_rsi(all_closes, 14)
    macd_all, sig_all, hist_all = _calc_macd(all_closes, 12, 26, 9)

    # Ghi đè 15 phiên cuối bằng giá trị MA7 / MA20 / Bollinger thật từ analytics_dict
    for j in range(n_real):
        idx = pad_bars + j
        if ma7 and j < len(ma7):
            v = _to_float(ma7[j])
            if v is not None:
                ma7_all[idx] = v
        if ma20 and j < len(ma20):
            v = _to_float(ma20[j])
            if v is not None:
                ma20_all[idx] = v
        if show_bollinger:
            if bb_upper and j < len(bb_upper):
                v = _to_float(bb_upper[j])
                if v is not None:
                    bb_u_all[idx] = v
            if bb_lower and j < len(bb_lower):
                v = _to_float(bb_lower[j])
                if v is not None:
                    bb_l_all[idx] = v

    # Neo mượt điểm cuối RSI(14) để khớp chính xác với thẻ TA bên dưới
    r_target = _to_float(rsi_target)
    if r_target is not None and rsi_all[-1] is not None:
        r_target = max(1.0, min(99.0, r_target))
        err = r_target - rsi_all[-1]
        weights = [0.10, 0.22, 0.38, 0.56, 0.78, 1.00]
        for off, w in enumerate(reversed(weights)):
            idx = total_bars - 1 - off
            if idx >= 0 and rsi_all[idx] is not None:
                rsi_all[idx] = max(2.0, min(98.0, rsi_all[idx] + err * w))

    # Chọn số chữ số thập phân dễ nhìn cho MACD
    macd_samples = [abs(v) for v in (macd_all + sig_all + hist_all) if v is not None]
    max_macd = max(macd_samples) if macd_samples else 1.0
    macd_dec = 2 if max_macd < 100 else (1 if max_macd < 1000 else 0)

    candle_data, vol_data = [], []
    ma7_data, ma20_data = [], []
    bb_u_data, bb_l_data = [], []
    rsi_data, macd_data, sig_data, hist_data = [], [], [], []
    by_time = {}
    prev_hist = 0.0

    for i in range(total_bars):
        t = times[i]
        c_raw = all_closes[i]
        o_raw = all_closes[i - 1] if i > 0 else c_raw * (1.0 + rng.gauss(0.0, sigma * 0.4))
        body = abs(c_raw - o_raw)
        wick_base = max(body, c_raw * sigma * 0.32) * 0.58
        h_raw = max(o_raw, c_raw) + abs(rng.gauss(0.0, wick_base))
        l_raw = max(min(o_raw, c_raw) * 0.45, min(o_raw, c_raw) - abs(rng.gauss(0.0, wick_base)))

        o = round(o_raw, price_dec)
        c = round(c_raw, price_dec)
        h = round(max(h_raw, o, c), price_dec)
        l = round(min(l_raw, o, c), price_dec)

        prev_c = all_closes[i - 1] if i > 0 else o_raw
        chg = c_raw - prev_c
        pct = (chg / prev_c * 100.0) if prev_c else 0.0
        if i == total_bars - 1 and _to_float(chg_1d) is not None:
            pct = float(chg_1d)

        is_up = c >= o
        move_ratio = abs(pct) / max(sigma * 100.0, 0.35)
        vol = int(base_vol * (0.55 + 0.65 * rng.random() + 0.65 * move_ratio))

        candle_data.append({"time": t, "open": o, "high": h, "low": l, "close": c})
        vol_data.append({
            "time": t,
            "value": vol,
            "color": "rgba(8, 153, 129, 0.42)" if is_up else "rgba(242, 54, 69, 0.42)",
        })

        ma7_v = round(ma7_all[i], price_dec) if ma7_all[i] is not None else None
        ma20_v = round(ma20_all[i], price_dec) if ma20_all[i] is not None else None
        ma7_data.append({"time": t, "value": ma7_v} if ma7_v is not None else {"time": t})
        ma20_data.append({"time": t, "value": ma20_v} if ma20_v is not None else {"time": t})

        if show_bollinger:
            bu = round(bb_u_all[i], price_dec) if bb_u_all[i] is not None else None
            bl = round(bb_l_all[i], price_dec) if bb_l_all[i] is not None else None
            bb_u_data.append({"time": t, "value": bu} if bu is not None else {"time": t})
            bb_l_data.append({"time": t, "value": bl} if bl is not None else {"time": t})

        rsi_v = round(rsi_all[i], 2) if rsi_all[i] is not None else None
        macd_v = round(macd_all[i], macd_dec) if macd_all[i] is not None else None
        sig_v = round(sig_all[i], macd_dec) if sig_all[i] is not None else None
        hist_v = round(hist_all[i], macd_dec) if hist_all[i] is not None else None

        rsi_data.append({"time": t, "value": rsi_v} if rsi_v is not None else {"time": t})
        macd_data.append({"time": t, "value": macd_v} if macd_v is not None else {"time": t})
        sig_data.append({"time": t, "value": sig_v} if sig_v is not None else {"time": t})

        if hist_v is not None:
            if hist_v >= 0:
                h_col = "#26a69a" if hist_v >= prev_hist else "#b2dfdb"
            else:
                h_col = "#ef5350" if hist_v <= prev_hist else "#ffcdd2"
            hist_data.append({"time": t, "value": hist_v, "color": h_col})
            prev_hist = hist_v
        else:
            hist_data.append({"time": t})

        by_time[t] = {
            "label": label_map[t],
            "o": o,
            "h": h,
            "l": l,
            "c": c,
            "chg": chg,
            "pct": pct,
            "vol": vol,
            "up": is_up,
            "ma7": ma7_v,
            "ma20": ma20_v,
            "rsi": rsi_v,
            "macd": macd_v,
            "sig": sig_v,
            "hist": hist_v,
            "isReal": i >= pad_bars,
        }

    # Gộp marker lịch sử (F/S mô phỏng) + marker thật của vòng chơi (G/!/W)
    resolved_events = []
    if add_hist_markers and pad_bars > 16:
        for idx in range(12, pad_bars, 4):
            t = times[idx]
            if idx % 12 == 0:
                resolved_events.append({
                    "time": t,
                    "code": "S",
                    "kind": "s",
                    "title": f"{label_map[t]} — Nhịp điều chỉnh lịch sử (mô phỏng)",
                })
            else:
                resolved_events.append({
                    "time": t,
                    "code": "F",
                    "kind": "f",
                    "title": f"{label_map[t]} — Sự kiện tích cực lịch sử (mô phỏng)",
                })

    for ev in (events or []):
        s_idx = ev.get("session_idx")
        if s_idx is not None:
            bar_idx = pad_bars + int(s_idx)
            if 0 <= bar_idx < total_bars:
                resolved_events.append({
                    "time": times[bar_idx],
                    "code": ev.get("code", "F"),
                    "kind": ev.get("kind", "f"),
                    "title": ev.get("title", ""),
                    "color": ev.get("color", ""),
                })
        elif ev.get("time"):
            resolved_events.append(ev)

    total_h = max(460, int(height))
    h_main = int(total_h * 0.54)
    h_rsi = int(total_h * 0.22)
    h_macd = total_h - h_main - h_rsi - 4

    payload = json.dumps(
        {
            "meta": {
                "title": str(asset_name),
                "unit": str(unit),
                "priceDec": price_dec,
                "macdDec": macd_dec,
                "showBB": bool(show_bollinger),
            },
            "levels": {"support": sup_val, "resistance": res_val},
            "heights": {"main": h_main, "rsi": h_rsi, "macd": h_macd},
            "padBars": pad_bars,
            "totalBars": total_bars,
            "labelMap": label_map,
            "candles": candle_data,
            "volume": vol_data,
            "ma7": ma7_data,
            "ma20": ma20_data,
            "bbUpper": bb_u_data,
            "bbLower": bb_l_data,
            "rsi": rsi_data,
            "macd": macd_data,
            "signal": sig_data,
            "hist": hist_data,
            "events": resolved_events,
            "byTime": by_time,
            "lastTime": times[-1],
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    template = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<script src="https://cdn.jsdelivr.net/npm/lightweight-charts@4.2.0/dist/lightweight-charts.standalone.production.js"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    background: #131722;
    color: #d1d4dc;
    font-family: -apple-system, BlinkMacSystemFont, "Trebuchet MS", Roboto, "Segoe UI", sans-serif;
    overflow: hidden;
    user-select: none;
  }
  .tv-shell {
    width: 100%;
    border: 1px solid #2a2e39;
    border-radius: 10px;
    overflow: hidden;
    background: #131722;
  }
  .pane-wrap {
    position: relative;
    width: 100%;
    background: #131722;
  }
  .pane-divider {
    width: 100%;
    height: 2px;
    background: #2a2e39;
  }
  .legend {
    position: absolute;
    left: 10px;
    top: 7px;
    z-index: 12;
    pointer-events: none;
    line-height: 1.42;
    font-size: 11.5px;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.85);
    max-width: calc(100% - 88px);
  }
  .legend-title-row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }
  .sym-title { font-size: 13.5px; font-weight: 700; color: #f1f5f9; }
  .status-dot {
    width: 8px; height: 8px; border-radius: 50%;
    background: #089981;
    box-shadow: 0 0 0 3px rgba(8, 153, 129, 0.22);
    display: inline-block;
  }
  .ohlc-row, .sub-line { color: #b2b5be; font-variant-numeric: tabular-nums; }
  .val-up { color: #089981; }
  .val-dn { color: #f23645; }
  .val-ma7 { color: #34d399; }
  .val-ma20 { color: #2962ff; }
  .val-bb { color: #a78bfa; }
  .val-rsi { color: #a78bfa; }
  .val-macd { color: #2962ff; }
  .val-sig { color: #ff6d00; }
  .val-hist-pos { color: #26a69a; }
  .val-hist-neg { color: #ef5350; }
  #active-zone {
    position: absolute;
    top: 0;
    bottom: 0;
    background: rgba(56, 189, 248, 0.045);
    border-left: 1px dashed rgba(56, 189, 248, 0.35);
    pointer-events: none;
    z-index: 3;
    display: none;
  }
  .active-zone-tag {
    position: absolute;
    top: 6px;
    right: 6px;
    font-size: 9.5px;
    font-weight: 700;
    color: #7dd3fc;
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(56, 189, 248, 0.35);
    padding: 1px 6px;
    border-radius: 4px;
    letter-spacing: 0.3px;
    white-space: nowrap;
  }
  .rsi-band {
    position: absolute;
    left: 0;
    right: 68px;
    background: rgba(126, 87, 194, 0.12);
    pointer-events: none;
    z-index: 2;
    display: none;
  }
  #marker-layer {
    position: absolute;
    left: 0;
    right: 68px;
    bottom: 5px;
    height: 70px;
    pointer-events: none;
    overflow: hidden;
    z-index: 10;
  }
  .evt-badge {
    position: absolute;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10px;
    font-weight: 800;
    background: rgba(19, 23, 34, 0.94);
    cursor: pointer;
    pointer-events: auto;
    transition: transform 0.12s ease;
  }
  .evt-badge:hover { transform: scale(1.22); z-index: 30; }
  .evt-f { border: 1.8px solid #22c55e; color: #22c55e; }
  .evt-s { border: 1.8px solid #f59e0b; color: #fb923c; }
  .evt-w { border: 1.8px solid #fbbf24; color: #fbbf24; }
  .evt-b { border: 1.8px solid #38bdf8; color: #38bdf8; }
  #vol-badge {
    position: absolute;
    right: 0;
    bottom: 5px;
    z-index: 11;
    font-size: 10.5px;
    font-weight: 600;
    color: #ffffff;
    background: #f23645;
    padding: 1px 5px;
    border-radius: 2px 0 0 2px;
    text-align: center;
    pointer-events: none;
    font-variant-numeric: tabular-nums;
  }
  .fallback-msg {
    padding: 28px;
    text-align: center;
    color: #94a3b8;
    font-size: 13px;
  }
  @media (max-width: 640px) {
    .sym-title { font-size: 11.5px; }
    .legend { font-size: 10px; left: 7px; top: 5px; max-width: calc(100% - 70px); }
    .active-zone-tag { font-size: 8.5px; padding: 1px 4px; }
    .evt-badge { width: 16px; height: 16px; font-size: 9px; }
  }
</style>
</head>
<body>
  <div class="tv-shell" id="tv-shell">
    <div class="pane-wrap" id="main-wrap">
      <div class="legend" id="main-legend"></div>
      <div id="active-zone"><div class="active-zone-tag">15 phiên hiện tại</div></div>
      <div id="main-chart"></div>
      <div id="marker-layer"></div>
      <div id="vol-badge">0</div>
    </div>
    <div class="pane-divider"></div>
    <div class="pane-wrap" id="rsi-wrap">
      <div class="legend" id="rsi-legend"></div>
      <div class="rsi-band" id="rsi-band"></div>
      <div id="rsi-chart"></div>
    </div>
    <div class="pane-divider"></div>
    <div class="pane-wrap" id="macd-wrap">
      <div class="legend" id="macd-legend"></div>
      <div id="macd-chart"></div>
    </div>
  </div>

<script>
const DATA = __PAYLOAD__;

if (!window.LightweightCharts) {
  document.getElementById("tv-shell").innerHTML =
    '<div class="fallback-msg">Không tải được thư viện Lightweight Charts (kiểm tra mạng hoặc chặn CDN jsdelivr.net).</div>';
} else {
  const LWC = window.LightweightCharts;
  const shell = document.getElementById("tv-shell");
  const mainEl = document.getElementById("main-chart");
  const rsiEl = document.getElementById("rsi-chart");
  const macdEl = document.getElementById("macd-chart");
  const mainLegend = document.getElementById("main-legend");
  const rsiLegend = document.getElementById("rsi-legend");
  const macdLegend = document.getElementById("macd-legend");
  const rsiBand = document.getElementById("rsi-band");
  const activeZone = document.getElementById("active-zone");
  const markerLayer = document.getElementById("marker-layer");
  const volBadge = document.getElementById("vol-badge");

  const pDec = DATA.meta.priceDec;
  const pMove = Math.pow(10, -pDec);
  const mDec = DATA.meta.macdDec;
  const mMove = Math.pow(10, -mDec);

  function escHtml(s) {
    return String(s).replace(/[&<>"']/g, (ch) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    }[ch]));
  }
  function timeToKey(t) {
    if (typeof t === "string") return t;
    if (typeof t === "number") return String(t);
    if (t && typeof t === "object" && t.year) {
      return t.year + "-" + String(t.month).padStart(2, "0") + "-" + String(t.day).padStart(2, "0");
    }
    return "";
  }
  function fmtNum(v, dec) {
    if (v === null || v === undefined || Number.isNaN(v)) return "--";
    return Number(v).toLocaleString("en-US", {
      minimumFractionDigits: dec,
      maximumFractionDigits: dec,
    });
  }
  function fmtVol(v) {
    if (v === null || v === undefined) return "--";
    const abs = Math.abs(v);
    if (abs >= 1e9) return (v / 1e9).toFixed(2) + "B";
    if (abs >= 1e6) return (v / 1e6).toFixed(2) + "M";
    if (abs >= 1e3) return (v / 1e3).toFixed(1) + "K";
    return String(Math.round(v));
  }

  function makeChart(container, height, showTimeAxis) {
    return LWC.createChart(container, {
      width: Math.max(shell.clientWidth || 0, 320),
      height: height,
      layout: {
        background: { type: "solid", color: "#131722" },
        textColor: "#b2b5be",
        fontSize: 11,
        attributionLogo: false,
      },
      grid: {
        vertLines: { color: "rgba(42, 46, 57, 0.52)" },
        horzLines: { color: "rgba(42, 46, 57, 0.52)" },
      },
      localization: {
        timeFormatter: (t) => DATA.labelMap[timeToKey(t)] || timeToKey(t),
      },
      crosshair: {
        mode: LWC.CrosshairMode.Normal,
        vertLine: { color: "rgba(148, 163, 184, 0.45)", style: LWC.LineStyle.Dashed, labelBackgroundColor: "#2a2e39" },
        horzLine: { color: "rgba(148, 163, 184, 0.45)", style: LWC.LineStyle.Dashed, labelBackgroundColor: "#2a2e39" },
      },
      rightPriceScale: {
        borderColor: "#2a2e39",
        scaleMargins: { top: 0.16, bottom: 0.25 },
      },
      timeScale: {
        borderColor: "#2a2e39",
        visible: showTimeAxis,
        rightOffset: 3,
        barSpacing: 8,
        minBarSpacing: 3,
        tickMarkFormatter: (t) => DATA.labelMap[timeToKey(t)] || "",
      },
      handleScroll: { mouseWheel: true, pressedMouseMove: true, horzTouchDrag: true, vertTouchDrag: false },
      handleScale: { axisPressedMouseMove: true, mouseWheel: true, pinch: true },
    });
  }

  // --- KHUNG 1: NẾN + MA7 + MA20 + BOLLINGER + VOLUME ---
  const mainChart = makeChart(mainEl, DATA.heights.main, false);
  const candleSeries = mainChart.addCandlestickSeries({
    upColor: "#089981",
    downColor: "#f23645",
    wickUpColor: "#089981",
    wickDownColor: "#f23645",
    borderVisible: false,
    priceLineVisible: true,
    lastValueVisible: true,
    priceLineStyle: LWC.LineStyle.Dashed,
    priceFormat: { type: "price", precision: pDec, minMove: pMove },
  });

  if (DATA.levels.resistance !== null) {
    candleSeries.createPriceLine({
      price: DATA.levels.resistance,
      color: "rgba(251, 113, 133, 0.78)",
      lineWidth: 1,
      lineStyle: LWC.LineStyle.Dashed,
      axisLabelVisible: true,
      title: "KC",
    });
  }
  if (DATA.levels.support !== null) {
    candleSeries.createPriceLine({
      price: DATA.levels.support,
      color: "rgba(52, 211, 153, 0.78)",
      lineWidth: 1,
      lineStyle: LWC.LineStyle.Dashed,
      axisLabelVisible: true,
      title: "HT",
    });
  }

  const ma7Series = mainChart.addLineSeries({
    color: "#34d399",
    lineWidth: 1.3,
    lineStyle: LWC.LineStyle.Dotted,
    priceLineVisible: false,
    lastValueVisible: false,
    crosshairMarkerVisible: false,
    priceFormat: { type: "price", precision: pDec, minMove: pMove },
  });
  const ma20Series = mainChart.addLineSeries({
    color: "#2962ff",
    lineWidth: 1.6,
    priceLineVisible: false,
    lastValueVisible: true,
    crosshairMarkerVisible: false,
    priceFormat: { type: "price", precision: pDec, minMove: pMove },
  });

  let bbUSeries = null, bbLSeries = null;
  if (DATA.meta.showBB) {
    bbUSeries = mainChart.addLineSeries({
      color: "rgba(167, 139, 250, 0.72)",
      lineWidth: 1,
      lineStyle: LWC.LineStyle.Dotted,
      priceLineVisible: false,
      lastValueVisible: false,
      crosshairMarkerVisible: false,
    });
    bbLSeries = mainChart.addLineSeries({
      color: "rgba(167, 139, 250, 0.72)",
      lineWidth: 1,
      lineStyle: LWC.LineStyle.Dotted,
      priceLineVisible: false,
      lastValueVisible: false,
      crosshairMarkerVisible: false,
    });
  }

  const volSeries = mainChart.addHistogramSeries({
    priceScaleId: "vol",
    priceFormat: { type: "volume" },
    priceLineVisible: false,
    lastValueVisible: false,
  });
  mainChart.priceScale("vol").applyOptions({
    scaleMargins: { top: 0.78, bottom: 0.0 },
  });

  // --- KHUNG 2: RSI 14 ---
  const rsiChart = makeChart(rsiEl, DATA.heights.rsi, false);
  rsiChart.priceScale("right").applyOptions({
    scaleMargins: { top: 0.14, bottom: 0.12 },
  });
  const rsiSeries = rsiChart.addLineSeries({
    color: "#7e57c2",
    lineWidth: 1.5,
    priceLineVisible: false,
    lastValueVisible: true,
    priceFormat: { type: "price", precision: 2, minMove: 0.01 },
    autoscaleInfoProvider: (original) => {
      const res = original();
      if (!res || !res.priceRange) return { priceRange: { minValue: 20, maxValue: 80 } };
      return {
        priceRange: {
          minValue: Math.min(res.priceRange.minValue, 22),
          maxValue: Math.max(res.priceRange.maxValue, 78),
        },
      };
    },
  });
  rsiSeries.createPriceLine({ price: 70, color: "#787b86", lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: false });
  rsiSeries.createPriceLine({ price: 30, color: "#787b86", lineWidth: 1, lineStyle: LWC.LineStyle.Dashed, axisLabelVisible: false });

  // --- KHUNG 3: MACD (12, 26, close, 9) ---
  const macdChart = makeChart(macdEl, DATA.heights.macd, true);
  macdChart.priceScale("right").applyOptions({
    scaleMargins: { top: 0.18, bottom: 0.08 },
  });
  const histSeries = macdChart.addHistogramSeries({
    priceLineVisible: false,
    lastValueVisible: true,
    priceFormat: { type: "price", precision: mDec, minMove: mMove },
  });
  const macdSeries = macdChart.addLineSeries({
    color: "#2962ff",
    lineWidth: 1.5,
    priceLineVisible: false,
    lastValueVisible: true,
    crosshairMarkerVisible: false,
    priceFormat: { type: "price", precision: mDec, minMove: mMove },
  });
  const sigSeries = macdChart.addLineSeries({
    color: "#ff6d00",
    lineWidth: 1.5,
    priceLineVisible: false,
    lastValueVisible: true,
    crosshairMarkerVisible: false,
    priceFormat: { type: "price", precision: mDec, minMove: mMove },
  });

  // Nạp dữ liệu
  candleSeries.setData(DATA.candles);
  ma7Series.setData(DATA.ma7);
  ma20Series.setData(DATA.ma20);
  if (DATA.meta.showBB && bbUSeries && bbLSeries) {
    bbUSeries.setData(DATA.bbUpper);
    bbLSeries.setData(DATA.bbLower);
  }
  volSeries.setData(DATA.volume);
  rsiSeries.setData(DATA.rsi);
  histSeries.setData(DATA.hist);
  macdSeries.setData(DATA.macd);
  sigSeries.setData(DATA.signal);

  const charts = [mainChart, rsiChart, macdChart];

  function updateLegends(tKey) {
    const d = DATA.byTime[tKey || DATA.lastTime];
    if (!d) return;
    const cls = d.pct >= 0 ? "val-up" : "val-dn";
    const sign = d.pct >= 0 ? "+" : "";
    const chgSign = d.chg >= 0 ? "+" : "";
    const bbTag = DATA.meta.showBB ? ' · <span class="val-bb">BB(20)</span>' : "";
    const tagTxt = d.isReal ? d.label : d.label + " (lịch sử)";

    mainLegend.innerHTML =
      '<div class="legend-title-row">' +
        '<span class="sym-title">' + escHtml(DATA.meta.title) + " · " + escHtml(DATA.meta.unit) + "</span>" +
        '<span class="status-dot"></span>' +
        '<span class="ohlc-row">[' + escHtml(tagTxt) + "] " +
          'O<span class="' + cls + '">' + fmtNum(d.o, pDec) + "</span> " +
          'H<span class="' + cls + '">' + fmtNum(d.h, pDec) + "</span> " +
          'L<span class="' + cls + '">' + fmtNum(d.l, pDec) + "</span> " +
          'C<span class="' + cls + '">' + fmtNum(d.c, pDec) + " " + chgSign + fmtNum(d.chg, pDec) + " (" + sign + d.pct.toFixed(2) + "%)</span>" +
        "</span>" +
      "</div>" +
      '<div class="sub-line">Volume (mô phỏng) <span class="' + cls + '">' + fmtVol(d.vol) + "</span>" + bbTag + "</div>" +
      '<div class="sub-line">MA 7 <span class="val-ma7">' + fmtNum(d.ma7, pDec) + '</span> · MA 20 <span class="val-ma20">' + fmtNum(d.ma20, pDec) + "</span></div>";

    volBadge.textContent = fmtVol(d.vol);
    volBadge.style.background = d.up ? "#089981" : "#f23645";

    rsiLegend.innerHTML =
      '<div class="sub-line">RSI 14 <span class="val-rsi">' + (d.rsi !== null ? d.rsi.toFixed(2) : "--") + "</span></div>";

    const hCls = d.hist !== null && d.hist >= 0 ? "val-hist-pos" : "val-hist-neg";
    macdLegend.innerHTML =
      '<div class="sub-line">MACD 12 26 close 9 ' +
        '<span class="' + hCls + '">' + fmtNum(d.hist, mDec) + "</span> " +
        '<span class="val-macd">' + fmtNum(d.macd, mDec) + "</span> " +
        '<span class="val-sig">' + fmtNum(d.sig, mDec) + "</span>" +
      "</div>";
  }

  let syncedScaleW = 68;
  function syncPriceScaleWidths() {
    const wMax = Math.max(
      mainChart.priceScale("right").width(),
      rsiChart.priceScale("right").width(),
      macdChart.priceScale("right").width(),
      66
    );
    if (Math.abs(wMax - syncedScaleW) > 1 || volBadge.style.width === "") {
      syncedScaleW = wMax;
      mainChart.priceScale("right").applyOptions({ minimumWidth: syncedScaleW });
      rsiChart.priceScale("right").applyOptions({ minimumWidth: syncedScaleW });
      macdChart.priceScale("right").applyOptions({ minimumWidth: syncedScaleW });
      volBadge.style.width = syncedScaleW + "px";
      rsiBand.style.right = syncedScaleW + "px";
      markerLayer.style.right = syncedScaleW + "px";
    }
  }

  function updateRsiBand() {
    const y70 = rsiSeries.priceToCoordinate(70);
    const y30 = rsiSeries.priceToCoordinate(30);
    if (y70 === null || y30 === null) {
      rsiBand.style.display = "none";
      return;
    }
    rsiBand.style.display = "block";
    rsiBand.style.top = Math.min(y70, y30) + "px";
    rsiBand.style.height = Math.max(0, Math.abs(y30 - y70)) + "px";
  }

  function updateActiveZone() {
    const lr = mainChart.timeScale().getVisibleLogicalRange();
    if (!lr || DATA.totalBars <= 0) {
      activeZone.style.display = "none";
      return;
    }
    const plotW = Math.max(0, (mainEl.clientWidth || 700) - syncedScaleW);
    const startIdx = DATA.padBars;
    const endIdx = DATA.totalBars - 1;
    if (lr.to < startIdx - 0.5 || lr.from > endIdx + 0.5) {
      activeZone.style.display = "none";
      return;
    }
    let x1 = mainChart.timeScale().logicalToCoordinate(startIdx - 0.5);
    let x2 = mainChart.timeScale().logicalToCoordinate(endIdx + 0.5);
    if (x1 === null) x1 = 0;
    if (x2 === null) x2 = plotW;
    x1 = Math.max(0, Math.min(plotW, x1));
    x2 = Math.max(0, Math.min(plotW, x2));
    if (x2 <= x1 + 4) {
      activeZone.style.display = "none";
      return;
    }
    activeZone.style.display = "block";
    activeZone.style.left = Math.round(x1) + "px";
    activeZone.style.width = Math.round(x2 - x1) + "px";
  }

  function renderEventBadges() {
    markerLayer.innerHTML = "";
    const evs = DATA.events || [];
    if (!evs.length) return;
    const plotW = Math.max(0, (mainEl.clientWidth || 700) - syncedScaleW);
    const placed = [];

    for (let i = 0; i < evs.length; i++) {
      const ev = evs[i];
      const x = mainChart.timeScale().timeToCoordinate(ev.time);
      if (typeof x !== "number" || x < 9 || x > plotW - 9) continue;

      let stack = 0;
      for (let j = 0; j < placed.length; j++) {
        if (Math.abs(placed[j].x - x) < 19 && placed[j].stack >= stack) {
          stack = placed[j].stack + 1;
        }
      }
      if (stack > 2) continue;
      placed.push({ x: x, stack: stack });

      const kind = (ev.kind || "f").toLowerCase();
      const el = document.createElement("div");
      el.className = "evt-badge evt-" + kind;
      el.textContent = ev.code || kind.toUpperCase();
      el.title = ev.title || "";
      el.style.left = Math.round(x - 9) + "px";
      el.style.bottom = (stack * 21) + "px";
      if (ev.color) {
        el.style.borderColor = ev.color;
        el.style.color = ev.color;
      }
      markerLayer.appendChild(el);
    }
  }

  function refreshOverlays() {
    if ((shell.clientWidth || 0) < 60) return;
    syncPriceScaleWidths();
    updateRsiBand();
    updateActiveZone();
    renderEventBadges();
  }

  let didInitialFit = false;
  function applyFitAndDraw() {
    const w = shell.clientWidth || 0;
    if (w < 60) return;
    charts.forEach((c) => c.applyOptions({ width: w }));
    if (!didInitialFit) {
      const vis = w <= 640 ? Math.min(DATA.totalBars, 42) : Math.min(DATA.totalBars, 70);
      const initRange = { from: Math.max(0, DATA.totalBars - vis), to: DATA.totalBars + 2.5 };
      charts.forEach((c) => c.timeScale().setVisibleLogicalRange(initRange));
      didInitialFit = true;
    }
    refreshOverlays();
  }

  // Đồng bộ kéo / zoom 3 khung
  let isSyncingRange = false;
  charts.forEach((src) => {
    src.timeScale().subscribeVisibleLogicalRangeChange((range) => {
      if (isSyncingRange || !range || !didInitialFit) return;
      isSyncingRange = true;
      charts.forEach((dst) => {
        if (dst !== src) {
          try { dst.timeScale().setVisibleLogicalRange(range); } catch (e) {}
        }
      });
      isSyncingRange = false;
      requestAnimationFrame(refreshOverlays);
    });
  });

  // Đồng bộ crosshair & legend
  let isSyncingCross = false;
  const syncPairs = [
    [mainChart, candleSeries, "c"],
    [rsiChart, rsiSeries, "rsi"],
    [macdChart, macdSeries, "macd"],
  ];
  charts.forEach((src) => {
    src.subscribeCrosshairMove((param) => {
      if (isSyncingCross) return;
      isSyncingCross = true;
      const tKey = param && param.time ? timeToKey(param.time) : "";
      if (!tKey) {
        updateLegends(DATA.lastTime);
        charts.forEach((dst) => { if (dst !== src) dst.clearCrosshairPosition(); });
      } else {
        updateLegends(tKey);
        syncPairs.forEach(([dst, s, key]) => {
          if (dst === src) return;
          const rec = DATA.byTime[tKey];
          if (rec && rec[key] !== null && rec[key] !== undefined) {
            try { dst.setCrosshairPosition(rec[key], param.time, s); } catch (e) {}
          } else {
            dst.clearCrosshairPosition();
          }
        });
      }
      isSyncingCross = false;
    });
  });

  // Tự vẽ lại khi người dùng chuyển tab trong st.tabs (từ width=0 sang width>0)
  let resizeTimer = null;
  const ro = new ResizeObserver(() => {
    if (resizeTimer) clearTimeout(resizeTimer);
    resizeTimer = setTimeout(applyFitAndDraw, 40);
  });
  ro.observe(shell);

  updateLegends(DATA.lastTime);
  setTimeout(applyFitAndDraw, 100);
  setTimeout(applyFitAndDraw, 320);
}
</script>
</body>
</html>"""

    components.html(template.replace("__PAYLOAD__", payload), height=total_h + 14, scrolling=False)
