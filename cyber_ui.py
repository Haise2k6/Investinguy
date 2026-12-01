import streamlit as st

def inject_cyberpunk_ui(ticker_items: list[dict], mood: str = "neutral"):
    """
    Nhúng nền lưới Cyberpunk động, hệ thống thẻ Glassmorphism và dải Ticker tin tức.
    
    Args:
        ticker_items: Danh sách tin chạy ngang, mỗi item có dạng:
            {"label": "BTC", "value": "+8.4%", "trend": "up"}  # trend: "up" | "down" | "news"
        mood: Trạng thái ánh sáng thị trường ("neutral" | "bull" | "bear")
    """
    mood_palettes = {
        "neutral": {
            "primary": "#00f0ff",      # Xanh cyan neon
            "secondary": "#ff2a85",    # Hồng magenta
            "glow1": "rgba(0, 240, 255, 0.16)",
            "glow2": "rgba(255, 42, 133, 0.14)",
            "grid": "rgba(0, 240, 255, 0.18)",
        },
        "bull": {
            "primary": "#00ff9d",      # Xanh lá tăng trưởng
            "secondary": "#ffd700",    # Vàng kim
            "glow1": "rgba(0, 255, 157, 0.18)",
            "glow2": "rgba(255, 215, 0, 0.14)",
            "grid": "rgba(0, 255, 157, 0.18)",
        },
        "bear": {
            "primary": "#ff3860",      # Đỏ báo động
            "secondary": "#ff9f1c",    # Cam cảnh báo
            "glow1": "rgba(255, 56, 96, 0.22)",
            "glow2": "rgba(255, 159, 28, 0.12)",
            "grid": "rgba(255, 56, 96, 0.20)",
        },
    }
    p = mood_palettes.get(mood, mood_palettes["neutral"])

    # Tạo HTML cho các mục trong dải ticker
    item_html = []
    for item in ticker_items:
        trend = item.get("trend", "news")
        if trend == "up":
            badge = f'<span class="tk-up">▲ {item["value"]}</span>'
        elif trend == "down":
            badge = f'<span class="tk-down">▼ {item["value"]}</span>'
        else:
            badge = f'<span class="tk-news">{item["value"]}</span>'

        item_html.append(
            f'<span class="ticker-item">'
            f'<strong class="tk-label">{item["label"]}</strong> {badge}'
            f'</span>'
        )
    # Nhân đôi nội dung để chạy vòng lặp vô tận không bị giật/hở khoảng trắng
    track_content = "".join(item_html)

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=JetBrains+Mono:wght@500;700&display=swap');

    :root {{
        --neon-primary: {p["primary"]};
        --neon-secondary: {p["secondary"]};
        --bg-glow-1: {p["glow1"]};
        --bg-glow-2: {p["glow2"]};
        --grid-line: {p["grid"]};
        --glass-bg: rgba(12, 16, 34, 0.62);
        --glass-border: rgba(255, 255, 255, 0.12);
    }}

    /* ===== 1. NỀN CYBERPUNK CÓ CHIỀU SÂU ===== */
    [data-testid="stAppViewContainer"] {{
        background-color: #060814;
        background-image:
            radial-gradient(circle at 15% 15%, var(--bg-glow-1), transparent 42%),
            radial-gradient(circle at 85% 25%, var(--bg-glow-2), transparent 45%),
            linear-gradient(180deg, #060814 0%, #0b1026 60%, #110b24 100%);
        color: #eef4ff;
        font-family: 'Chakra Petch', sans-serif;
        overflow-x: hidden;
    }}

    [data-testid="stHeader"] {{
        background: transparent !important;
    }}

    /* Đẩy nội dung chính nổi lên trên nền lưới */
    .main .block-container {{
        position: relative;
        z-index: 2;
        padding-top: 1.2rem;
    }}

    /* Lớp nền cố định chứa lưới 3D + đường quét nhẹ */
    .cyber-bg-layer {{
        position: fixed;
        inset: 0;
        z-index: 0;
        pointer-events: none;
        overflow: hidden;
    }}

    .cyber-grid {{
        position: absolute;
        bottom: -28%;
        left: -50%;
        width: 200%;
        height: 70%;
        background-image:
            linear-gradient(to right, var(--grid-line) 1px, transparent 1px),
            linear-gradient(to bottom, var(--grid-line) 1px, transparent 1px);
        background-size: 48px 48px;
        transform: perspective(480px) rotateX(64deg);
        animation: gridMove 3.2s linear infinite;
        mask-image: linear-gradient(to top, rgba(0,0,0,0.95) 12%, transparent 88%);
        -webkit-mask-image: linear-gradient(to top, rgba(0,0,0,0.95) 12%, transparent 88%);
    }}

    /* Hiệu ứng đường scanline cực mảnh tạo chất màn hình 2077 */
    .cyber-scanlines {{
        position: absolute;
        inset: 0;
        background: repeating-linear-gradient(
            to bottom,
            transparent 0px,
            transparent 3px,
            rgba(255, 255, 255, 0.018) 4px
        );
    }}

    @keyframes gridMove {{
        0%   {{ background-position: 0 0; }}
        100% {{ background-position: 0 48px; }}
    }}

    /* ===== 2. DẢI TICKER TIN TỨC PHỐ WALL ===== */
    .ticker-wrap {{
        position: sticky;
        top: 0.4rem;
        z-index: 50;
        display: flex;
        align-items: center;
        width: 100%;
        margin-bottom: 1.2rem;
        background: rgba(8, 12, 28, 0.78);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(0, 240, 255, 0.28);
        border-radius: 10px;
        box-shadow: 0 0 18px rgba(0, 240, 255, 0.12);
        overflow: hidden;
    }}

    .ticker-badge {{
        flex-shrink: 0;
        display: flex;
        align-items: center;
        gap: 6px;
        padding: 8px 12px;
        background: linear-gradient(90deg, var(--neon-primary), var(--neon-secondary));
        color: #060814;
        font-weight: 700;
        font-size: 0.75rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        z-index: 2;
    }}

    .live-dot {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #060814;
        animation: pulseDot 1.2s ease-in-out infinite;
    }}

    @keyframes pulseDot {{
        0%, 100% {{ opacity: 1; transform: scale(1); }}
        50%      {{ opacity: 0.35; transform: scale(0.75); }}
    }}

    .ticker-viewport {{
        overflow: hidden;
        flex: 1;
        mask-image: linear-gradient(to right, transparent, black 4%, black 96%, transparent);
        -webkit-mask-image: linear-gradient(to right, transparent, black 4%, black 96%, transparent);
    }}

    .ticker-track {{
        display: flex;
        width: max-content;
        animation: tickerScroll 26s linear infinite;
    }}

    .ticker-wrap:hover .ticker-track {{
        animation-play-state: paused;
    }}

    .ticker-group {{
        display: flex;
        align-items: center;
        gap: 28px;
        padding-right: 28px;
        white-space: nowrap;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.82rem;
    }}

    .tk-label {{ color: #d7e3ff; margin-right: 4px; }}
    .tk-up    {{ color: #00ff9d; font-weight: 700; }}
    .tk-down  {{ color: #ff4d6d; font-weight: 700; }}
    .tk-news  {{ color: #ffd166; }}

    @keyframes tickerScroll {{
        0%   {{ transform: translateX(0); }}
        100% {{ transform: translateX(-50%); }}
    }}

    /* ===== 3. THẺ GLASSMORPHISM VIỀN NEON ===== */
    .cyber-card {{
        position: relative;
        background: var(--glass-bg);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid var(--glass-border);
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow:
            0 8px 32px rgba(0, 0, 0, 0.42),
            inset 0 1px 0 rgba(255, 255, 255, 0.08);
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
    }}

    .cyber-card::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 16px;
        right: 16px;
        height: 2px;
        background: linear-gradient(90deg, transparent, var(--neon-primary), transparent);
        opacity: 0.85;
    }}

    .cyber-card:hover {{
        transform: translateY(-2px);
        border-color: var(--neon-primary);
        box-shadow:
            0 10px 34px rgba(0, 0, 0, 0.5),
            0 0 18px var(--bg-glow-1);
    }}

    .cyber-card.gold::before   {{ background: linear-gradient(90deg, transparent, #ffd700, transparent); }}
    .cyber-card.danger::before {{ background: linear-gradient(90deg, transparent, #ff3860, transparent); }}

    .cyber-card-title {{
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: var(--neon-primary);
        margin-bottom: 6px;
    }}

    .cyber-card-value {{
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.65rem;
        font-weight: 700;
        color: #ffffff;
        text-shadow: 0 0 14px var(--bg-glow-1);
    }}

    /* Tự động biến các khung st.container(border=True) thành kính mờ glassmorphism */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: var(--glass-bg) !important;
        backdrop-filter: blur(14px) !important;
        -webkit-backdrop-filter: blur(14px) !important;
        border: 1px solid rgba(0, 240, 255, 0.22) !important;
        border-radius: 16px !important;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.38) !important;
    }}

    /* Tôn trọng cài đặt giảm chuyển động để tiết kiệm pin điện thoại */
    @media (prefers-reduced-motion: reduce) {{
        .cyber-grid, .ticker-track, .live-dot {{ animation: none; }}
    }}
    </style>

    <!-- Nền lưới động -->
    <div class="cyber-bg-layer">
        <div class="cyber-grid"></div>
        <div class="cyber-scanlines"></div>
    </div>

    <!-- Dải Ticker chạy ngang -->
    <div class="ticker-wrap">
        <div class="ticker-badge">
            <span class="live-dot"></span> FIN-WIRE
        </div>
        <div class="ticker-viewport">
            <div class="ticker-track">
                <div class="ticker-group">{track_content}</div>
                <div class="ticker-group" aria-hidden="true">{track_content}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
