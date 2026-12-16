import html
import streamlit as st
import streamlit.components.v1 as components


def _clean_html(raw_html):
    """Xóa thụt lề đầu dòng để Streamlit luôn render HTML chuẩn, không biến thành code block."""
    return "\n".join(line.strip() for line in raw_html.strip().splitlines() if line.strip())


# ==============================================================================
# 1. ASSET & VISUAL CONSISTENCY: BẢNG MÀU CHUẨN & BỘ ICON SVG ĐỒNG BỘ
# ==============================================================================
ASSET_VISUALS = {
    "bonds": {
        "name": "Trái Phiếu Chính Phủ",
        "ticker": "BOND-VN",
        "risk": "Phòng thủ • Rủi ro thấp",
        "color": "#10B981",
        "bg": "rgba(16, 185, 129, 0.12)",
        "border": "rgba(16, 185, 129, 0.42)",
        "svg": """<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#10B981" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L4 5.5v6.2c0 5.1 3.4 9.8 8 11.3 4.6-1.5 8-6.2 8-11.3V5.5L12 2z"/><path d="M9 12l2 2 4-4"/></svg>""",
    },
    "gold": {
        "name": "Vàng SJC Dự Trữ",
        "ticker": "XAU-SJC",
        "risk": "Trú ẩn • Chống lạm phát",
        "color": "#F59E0B",
        "bg": "rgba(245, 158, 11, 0.12)",
        "border": "rgba(245, 158, 11, 0.45)",
        "svg": """<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#F59E0B" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="6 8 18 8 21 16 3 16 6 8"/><line x1="8" y1="8" x2="6.5" y2="16"/><line x1="16" y1="8" x2="17.5" y2="16"/><path d="M12 3v2M5 4l1.5 1.5M19 4l-1.5 1.5"/></svg>""",
    },
    "stocks": {
        "name": "Cổ Phiếu Trụ VN30",
        "ticker": "VN30-IDX",
        "risk": "Cân bằng • Tăng trưởng",
        "color": "#38BDF8",
        "bg": "rgba(56, 189, 248, 0.12)",
        "border": "rgba(56, 189, 248, 0.45)",
        "svg": """<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/><line x1="3" y1="20" x2="21" y2="20"/></svg>""",
    },
    "tech": {
        "name": "Công Nghệ & AI",
        "ticker": "AI-CORE",
        "risk": "Biến động cao • Đột phá",
        "color": "#A855F7",
        "bg": "rgba(168, 85, 247, 0.13)",
        "border": "rgba(168, 85, 247, 0.48)",
        "svg": """<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#A855F7" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="2" x2="9" y2="6"/><line x1="15" y1="2" x2="15" y2="6"/><line x1="9" y1="18" x2="9" y2="22"/><line x1="15" y1="18" x2="15" y2="22"/><line x1="2" y1="9" x2="6" y2="9"/><line x1="2" y1="15" x2="6" y2="15"/><line x1="18" y1="9" x2="22" y2="9"/><line x1="18" y1="15" x2="22" y2="15"/></svg>""",
    },
    "crypto": {
        "name": "Tài Sản Số Crypto",
        "ticker": "CYBER-X",
        "risk": "Siêu rủi ro • Biên độ cực đại",
        "color": "#F43F5E",
        "bg": "rgba(244, 63, 94, 0.13)",
        "border": "rgba(244, 63, 94, 0.48)",
        "svg": """<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#F43F5E" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 20.5 7 20.5 17 12 22 3.5 17 3.5 7 12 2"/><circle cx="12" cy="12" r="3.5"/><line x1="12" y1="2" x2="12" y2="8.5"/><line x1="12" y1="15.5" x2="12" y2="22"/></svg>""",
    },
}

TACTICAL_VISUALS = {
    "shield": {
        "name": "KHIÊN BẢO VỆ",
        "code": "DEF-01",
        "color": "#38BDF8",
        "desc": "Giảm thiểu thiệt hại nặng khi thị trường sập bất ngờ.",
        "svg": """<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M12 8v8M8 12h8"/></svg>""",
    },
    "intel": {
        "name": "TÌNH BÁO QUANT",
        "code": "INT-02",
        "color": "#FBBF24",
        "desc": "Giải mã độ tin cậy tin đồn và xu hướng dòng tiền vòng này.",
        "svg": """<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FBBF24" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z"/><circle cx="12" cy="12" r="3"/><line x1="12" y1="2" x2="12" y2="4"/><line x1="12" y1="20" x2="12" y2="22"/></svg>""",
    },
    "leverage": {
        "name": "ĐÒN BẨY X2",
        "code": "LEV-03",
        "color": "#F43F5E",
        "desc": "Khuếch đại biên độ lợi nhuận (và cả rủi ro) trong 1 vòng.",
        "svg": """<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#F43F5E" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>""",
    },
}


# ==============================================================================
# 2. UI/MOTION "CÓ GU": HỆ THỐNG FONT, ÁNH SÁNG & CHUYỂN ĐỘNG MƯỢT
# ==============================================================================
def inject_cyber_design_system():
    """Nạp font Cyberpunk, hệ màu chuẩn và micro-interactions mà không che nền 3D."""
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=Chakra+Petch:wght@600;700&display=swap');

    :root {
        --fin-cyan: #38BDF8;
        --fin-gold: #F59E0B;
        --fin-emerald: #10B981;
        --fin-crimson: #F43F5E;
        --fin-surface: rgba(10, 16, 30, 0.84);
        --fin-ease: cubic-bezier(0.22, 1, 0.36, 1);
    }

    /* Giữ trong suốt lớp gốc để không làm mất nền Cyberpunk 3D phía sau */
    [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: transparent !important;
    }

    html, body, [class*="css"] {
        font-family: 'Be Vietnam Pro', sans-serif;
    }

    h1, h2, h3, [data-testid="stMetricValue"] {
        font-family: 'Chakra Petch', 'Be Vietnam Pro', sans-serif !important;
        letter-spacing: 0.3px;
    }

    /* Thẻ Metric đồng nhất phong cách kính tối viền HUD */
    [data-testid="stMainBlockContainer"] [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(11, 18, 34, 0.88), rgba(17, 27, 48, 0.78)) !important;
        border: 1px solid rgba(56, 189, 248, 0.28) !important;
        border-radius: 14px !important;
        padding: 12px 16px !important;
        transition: transform 0.25s var(--fin-ease), border-color 0.25s var(--fin-ease), box-shadow 0.25s var(--fin-ease) !important;
    }
    [data-testid="stMainBlockContainer"] [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: rgba(56, 189, 248, 0.65) !important;
        box-shadow: 0 10px 26px rgba(2, 132, 199, 0.22) !important;
    }
    [data-testid="stMetricValue"] {
        font-variant-numeric: tabular-nums !important;
    }

    /* Nút bấm chính có hiệu ứng vệt sáng lướt ngang (Holographic Sheen) */
    [data-testid="stMainBlockContainer"] button[kind="primary"] {
        position: relative !important;
        overflow: hidden !important;
        background: linear-gradient(135deg, #0284C7 0%, #0EA5E9 50%, #2563EB 100%) !important;
        border: 1px solid #7DD3FC !important;
        border-radius: 12px !important;
        font-family: 'Chakra Petch', 'Be Vietnam Pro', sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: 0.4px !important;
        transition: transform 0.2s var(--fin-ease), box-shadow 0.2s var(--fin-ease) !important;
    }
    [data-testid="stMainBlockContainer"] button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 24px rgba(14, 165, 233, 0.45) !important;
    }
    [data-testid="stMainBlockContainer"] button[kind="primary"]:active {
        transform: scale(0.98) !important;
    }

    /* Nút phụ trong vùng game chính (không đụng vào bong bóng chatbot) */
    [data-testid="stMainBlockContainer"] button[kind="secondary"] {
        background: rgba(13, 21, 38, 0.85) !important;
        border: 1px solid rgba(148, 163, 184, 0.28) !important;
        border-radius: 11px !important;
        transition: all 0.2s var(--fin-ease) !important;
    }
    [data-testid="stMainBlockContainer"] button[kind="secondary"]:hover {
        border-color: #38BDF8 !important;
        background: rgba(14, 116, 144, 0.25) !important;
        transform: translateY(-1px) !important;
    }

    /* Thanh Tab điều hướng tinh gọn */
    [data-testid="stMainBlockContainer"] [data-baseweb="tab-list"] {
        gap: 6px !important;
        background: rgba(9, 14, 28, 0.72) !important;
        padding: 5px !important;
        border-radius: 12px !important;
        border: 1px solid rgba(56, 189, 248, 0.2) !important;
    }
    [data-testid="stMainBlockContainer"] [data-baseweb="tab"] {
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.2s var(--fin-ease) !important;
    }

    /* Thẻ Holographic Card CSS */
    .fin-holo-card {
        position: relative;
        overflow: hidden;
        border-radius: 16px;
        padding: 14px 16px;
        background: linear-gradient(150deg, rgba(11, 18, 35, 0.92), rgba(18, 28, 52, 0.86));
        transition: transform 0.28s var(--fin-ease), box-shadow 0.28s var(--fin-ease), border-color 0.28s var(--fin-ease);
    }
    .fin-holo-card::before {
        content: "";
        position: absolute;
        top: 0;
        left: -120%;
        width: 60%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.12), transparent);
        transform: skewX(-22deg);
        transition: left 0.65s var(--fin-ease);
        pointer-events: none;
    }
    .fin-holo-card:hover {
        transform: translateY(-4px);
    }
    .fin-holo-card:hover::before {
        left: 140%;
    }
    </style>
    """
    st.markdown(_clean_html(css), unsafe_allow_html=True)


# ==============================================================================
# 3. CÁC COMPONENT HIỂN THỊ CHUẨN THẨM MỸ CYBERPUNK
# ==============================================================================
def render_asset_header(asset_key, pct_value=None):
    """Hiển thị thẻ tiêu đề đồng bộ SVG + màu sắc cho từng kênh trong 5 kênh đầu tư."""
    item = ASSET_VISUALS.get(asset_key, ASSET_VISUALS["stocks"])
    pct_badge = ""
    if pct_value is not None:
        pct_badge = (
            f'<div style="font-family:\'Chakra Petch\',sans-serif; font-size:17px; font-weight:700; '
            f'color:{item["color"]}; background:{item["bg"]}; border:1px solid {item["border"]}; '
            f'padding:3px 10px; border-radius:8px; font-variant-numeric:tabular-nums;">'
            f'{int(pct_value)}%</div>'
        )

    card_html = f"""
    <div style="display:flex; align-items:center; justify-content:space-between; gap:10px;
                background:{item['bg']}; border:1px solid {item['border']};
                border-left:3.5px solid {item['color']}; border-radius:12px;
                padding:9px 12px; margin-bottom:6px;">
        <div style="display:flex; align-items:center; gap:10px;">
            <div style="width:38px; height:38px; border-radius:10px; background:rgba(7,12,24,0.85);
                        border:1px solid {item['border']}; display:flex; align-items:center;
                        justify-content:center; flex-shrink:0;">
                {item['svg']}
            </div>
            <div>
                <div style="display:flex; align-items:center; gap:6px;">
                    <span style="font-size:13.5px; font-weight:800; color:#F8FAFC;">{item['name']}</span>
                    <span style="font-family:'Chakra Petch',sans-serif; font-size:10px; font-weight:700;
                                 color:{item['color']}; background:rgba(7,12,24,0.8);
                                 padding:1px 6px; border-radius:5px;">{item['ticker']}</span>
                </div>
                <div style="font-size:11px; color:#94A3B8; margin-top:2px;">{item['risk']}</div>
            </div>
        </div>
        {pct_badge}
    </div>
    """
    st.markdown(_clean_html(card_html), unsafe_allow_html=True)


def render_tactical_card_visual(card_key, is_used=False, is_active=False):
    """Hiển thị Thẻ Chiến Thuật với hiệu ứng ánh kim Holographic và góc ngắm HUD."""
    card = TACTICAL_VISUALS.get(card_key, TACTICAL_VISUALS["shield"])
    if is_used:
        border_col = "rgba(100, 116, 139, 0.35)"
        status_txt = "ĐÃ SỬ DỤNG"
        status_col = "#64748B"
        opacity = "0.52"
        shadow = "none"
    elif is_active:
        border_col = card["color"]
        status_txt = "● ĐANG KÍCH HOẠT"
        status_col = "#34D399"
        opacity = "1"
        shadow = f"0 0 22px {card['color']}44"
    else:
        border_col = f"{card['color']}77"
        status_txt = "SẴN SÀNG"
        status_col = card["color"]
        opacity = "1"
        shadow = "0 8px 20px rgba(0, 0, 0, 0.35)"

    html_str = f"""
    <div class="fin-holo-card" style="border:1.5px solid {border_col}; opacity:{opacity}; box-shadow:{shadow}; margin-bottom:6px;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
            <span style="font-family:'Chakra Petch',sans-serif; font-size:10.5px; font-weight:700;
                         color:#94A3B8; letter-spacing:1px;">[{card['code']}]</span>
            <span style="font-family:'Chakra Petch',sans-serif; font-size:10.5px; font-weight:700;
                         color:{status_col};">{status_txt}</span>
        </div>
        <div style="display:flex; align-items:center; gap:11px; margin-bottom:7px;">
            <div style="width:42px; height:42px; border-radius:11px; background:rgba(7,12,24,0.9);
                        border:1px solid {border_col}; display:flex; align-items:center; justify-content:center;">
                {card['svg']}
            </div>
            <div style="font-family:'Chakra Petch',sans-serif; font-size:14.5px; font-weight:700; color:#F8FAFC;">
                {card['name']}
            </div>
        </div>
        <div style="font-size:11.8px; color:#CBD5E1; line-height:1.42;">{card['desc']}</div>
    </div>
    """
    st.markdown(_clean_html(html_str), unsafe_allow_html=True)


def render_animated_capital_hud(current_cap, prev_cap, initial_cap, target_profit, round_num, max_rounds):
    """Bảng đồng hồ HUD chạy số Odometer mượt mà mỗi khi tổng tài sản biến động."""
    cur_val = float(current_cap)
    prev_val = float(prev_cap)
    init_val = max(float(initial_cap), 1.0)
    target_val = max(float(target_profit), 1.0)

    profit = cur_val - init_val
    roi_pct = (profit / init_val) * 100.0
    delta_round = cur_val - prev_val
    progress_pct = max(0.0, min(100.0, (profit / target_val) * 100.0))

    is_gain = delta_round >= 0
    accent = "#10B981" if is_gain else "#F43F5E"
    glow = "rgba(16, 185, 129, 0.25)" if is_gain else "rgba(244, 63, 94, 0.28)"
    delta_sign = "+" if delta_round >= 0 else ""
    roi_sign = "+" if roi_pct >= 0 else ""

    widget_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@500;700&family=Chakra+Petch:wght@700&display=swap" rel="stylesheet">
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background: transparent;
            font-family: 'Be Vietnam Pro', sans-serif;
            color: #F8FAFC;
            overflow: hidden;
        }}
        @keyframes edgeFlash {{
            0%   {{ box-shadow: 0 0 28px {glow}, inset 0 0 18px {glow}; }}
            100% {{ box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45), inset 0 0 0 transparent; }}
        }}
        .hud-wrap {{
            background: linear-gradient(135deg, rgba(9, 15, 29, 0.92) 0%, rgba(15, 25, 46, 0.88) 100%);
            border: 1.5px solid {accent}88;
            border-radius: 16px;
            padding: 13px 18px;
            animation: edgeFlash 1.4s ease-out forwards;
        }}
        .top-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
        }}
        .label {{
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.8px;
            color: #94A3B8;
            text-transform: uppercase;
        }}
        .cap-num {{
            font-family: 'Chakra Petch', sans-serif;
            font-size: 27px;
            font-weight: 700;
            color: #F8FAFC;
            font-variant-numeric: tabular-nums;
            margin-top: 2px;
        }}
        .pill {{
            display: inline-block;
            font-family: 'Chakra Petch', sans-serif;
            font-size: 12.5px;
            font-weight: 700;
            color: {accent};
            background: {accent}1F;
            border: 1px solid {accent}66;
            padding: 4px 10px;
            border-radius: 8px;
        }}
        .bar-bg {{
            width: 100%;
            height: 7px;
            background: rgba(30, 41, 59, 0.9);
            border-radius: 99px;
            margin-top: 10px;
            overflow: hidden;
        }}
        .bar-fill {{
            height: 100%;
            width: {progress_pct:.1f}%;
            background: linear-gradient(90deg, #0284C7, #38BDF8, #10B981);
            border-radius: 99px;
            transition: width 0.8s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .foot {{
            display: flex;
            justify-content: space-between;
            font-size: 11px;
            color: #94A3B8;
            margin-top: 5px;
        }}
    </style>
    </head>
    <body>
        <div class="hud-wrap">
            <div class="top-row">
                <div>
                    <div class="label">TỔNG TÀI SẢN RÒNG • VÒNG {int(round_num)}/{int(max_rounds)}</div>
                    <div class="cap-num" id="odometer">{int(prev_val):,} đ</div>
                </div>
                <div style="text-align:right;">
                    <div class="pill">{delta_sign}{int(delta_round):,} đ ({roi_sign}{roi_pct:.1f}%)</div>
                </div>
            </div>
            <div class="bar-bg"><div class="bar-fill"></div></div>
            <div class="foot">
                <span>Lãi hiện tại: <b style="color:#E2E8F0;">{int(profit):+,} đ</b></span>
                <span>Mục tiêu thắng: <b style="color:#FBBF24;">+{int(target_val):,} đ ({progress_pct:.0f}%)</b></span>
            </div>
        </div>
        <script>
            const startVal = {prev_val};
            const endVal = {cur_val};
            const el = document.getElementById("odometer");
            const duration = 850;
            const startTime = performance.now();

            function tick(now) {{
                const p = Math.min((now - startTime) / duration, 1);
                const eased = 1 - Math.pow(1 - p, 4);
                const val = Math.round(startVal + (endVal - startVal) * eased);
                el.textContent = val.toLocaleString("en-US") + " đ";
                if (p < 1) requestAnimationFrame(tick);
            }}
            requestAnimationFrame(tick);
        </script>
    </body>
    </html>
    """
    components.html(widget_html, height=118)
