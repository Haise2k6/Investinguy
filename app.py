import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import random
import base64
from pathlib import Path

# --- CẤU HÌNH TRANG ---
st.set_page_config(
    page_title="FIN-CITY 2077 | Thế Giới Giả Lập Tài Chính",
    page_icon="🌃",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CUSTOM CSS: CYBER-BENTO, GEN Z HUD & NPC MÈO FIN ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700;800&family=Space+Grotesk:wght@500;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
    background-color: #090D16;
    color: #F8FAFC;
}

.stApp {
    background: radial-gradient(circle at 15% 10%, #161E35 0%, #090D16 55%);
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* Thẻ Bento Metric phát sáng */
div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #131B2E 0%, #0E1424 100%);
    border: 1px solid rgba(0, 245, 212, 0.25);
    border-radius: 18px;
    padding: 14px 18px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    transition: transform 0.2s ease, border-color 0.2s ease;
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-3px);
    border-color: #00F5D4;
}
div[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 800 !important;
    color: #00F5D4 !important;
    font-size: 1.55rem !important;
}
div[data-testid="stMetricLabel"] {
    color: #94A3B8 !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px;
}

/* Container thẻ nội dung */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #111827 !important;
    border: 1px solid rgba(148, 163, 184, 0.18) !important;
    border-radius: 20px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
}

/* Nút bấm phong cách Neon Arcade */
.stButton > button {
    border-radius: 12px !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 700 !important;
    letter-spacing: 0.4px;
    border: 1px solid rgba(255, 255, 255, 0.15) !important;
    transition: all 0.18s ease !important;
}
.stButton > button:hover {
    transform: scale(1.02);
    box-shadow: 0 0 16px rgba(0, 245, 212, 0.4);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #00F5D4 0%, #00BBF9 100%) !important;
    color: #090D16 !important;
    border: none !important;
}

/* Băng chạy thời sự (News Ticker) */
.ticker-wrap {
    width: 100%;
    overflow: hidden;
    background: linear-gradient(90deg, #1E1B4B, #311042, #1E1B4B);
    border: 1px solid #FF2A85;
    border-radius: 12px;
    padding: 8px 0;
    margin-bottom: 12px;
    box-shadow: 0 0 15px rgba(255, 42, 133, 0.25);
}
.ticker-move {
    display: inline-block;
    white-space: nowrap;
    animation: ticker 28s linear infinite;
    font-family: 'JetBrains Mono', monospace;
    font-size: 13px;
    color: #FEE440;
}
@keyframes ticker {
    0% { transform: translateX(60%); }
    100% { transform: translateX(-100%); }
}

/* Khung NPC Mèo Fin nhún nhảy */
@keyframes npcFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-6px); }
}
.npc-box {
    display: flex;
    align-items: center;
    gap: 16px;
    background: linear-gradient(135deg, #131B2E 0%, #1E1B4B 100%);
    border: 1.5px solid #00F5D4;
    border-radius: 18px;
    padding: 12px 18px;
    margin: 6px 0 10px 0;
    box-shadow: 0 6px 22px rgba(0, 245, 212, 0.16);
}
.npc-img {
    width: 82px;
    height: 82px;
    object-fit: contain;
    animation: npcFloat 2.4s ease-in-out infinite;
    flex-shrink: 0;
}
.npc-name {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 800;
    color: #FEE440;
    letter-spacing: 0.8px;
    margin-bottom: 4px;
}
.npc-msg {
    font-size: 14.5px;
    color: #F8FAFC;
    line-height: 1.45;
    margin: 0;
}

/* Hộp Tin hành lang & Biến cố */
.rumor-card {
    background: linear-gradient(135deg, rgba(254, 228, 64, 0.12) 0%, rgba(255, 42, 133, 0.12) 100%);
    border: 1px solid #FEE440;
    border-radius: 16px;
    padding: 14px 18px;
    margin: 10px 0;
}
.event-card {
    background: linear-gradient(135deg, #2E1065 0%, #4C1D95 100%);
    border: 2px solid #F472B6;
    border-radius: 18px;
    padding: 18px 22px;
    margin: 12px 0;
    box-shadow: 0 0 25px rgba(244, 114, 182, 0.35);
}

/* Huy hiệu thành tựu */
.badge-chip {
    display: inline-block;
    padding: 6px 12px;
    margin: 4px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 700;
    background: rgba(0, 245, 212, 0.15);
    border: 1px solid #00F5D4;
    color: #00F5D4;
}
.badge-locked {
    display: inline-block;
    padding: 6px 12px;
    margin: 4px;
    border-radius: 999px;
    font-size: 13px;
    background: rgba(148, 163, 184, 0.08);
    border: 1px dashed #475569;
    color: #64748B;
}

/* Thanh điều hướng khu vực */
div[role="radiogroup"] {
    background: #131B2E;
    padding: 6px;
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    justify-content: space-around;
}
</style>
""", unsafe_allow_html=True)

# --- HÀM FORMAT TIỀN TỆ ---
def fmt_vnd(val):
    return f"{val:,.0f} đ"

def fmt_tr(val):
    return f"{val / 1_000_000:,.1f}M"

# --- HỆ THỐNG NPC MÈO FIN (ĐỌC ẢNH TỪ THƯ MỤC ASSETS) ---
def load_npc_image_html(base_name):
    assets_dir = Path(__file__).parent / "assets"
    for ext in [".png", ".PNG", ".jpg", ".jpeg", ".webp"]:
        img_path = assets_dir / f"{base_name}{ext}"
        if img_path.exists():
            mime = "image/jpeg" if ext.lower() in [".jpg", ".jpeg"] else "image/png"
            b64 = base64.b64encode(img_path.read_bytes()).decode()
            return f'<img src="data:{mime};base64,{b64}" class="npc-img" alt="Mèo Fin"/>'
    return '<div class="npc-img" style="font-size:54px; line-height:82px; text-align:center;">🐱</div>'

def render_npc_guide(net_worth):
    if "npc_step" not in st.session_state:
        st.session_state.npc_step = 0
    if "npc_minimized" not in st.session_state:
        st.session_state.npc_minimized = False

    tour_steps = [
        ("npc_hi", "Chào cư dân mới! Mình là Mèo Fin 🐾 — hướng dẫn viên tại FIN-CITY 2077. Bạn có 50M vốn khởi điểm và 36 tháng để đạt Tự Do Tài Chính!"),
        ("npc_hi", "Bí kíp sinh tồn: Cất một phần tiền vào Két Dự Phòng, đọc Tín hiệu Vũ trụ để lướt Sàn Giao Dịch, rồi sang Khu Khởi Nghiệp xây cửa hàng lấy dòng tiền thụ động."),
        ("npc_rich", "Nhớ giữ Stress dưới 100% kẻo phải nhập viện tốn 15M nha! Bấm 'Qua Tháng' bất cứ lúc nào bạn chốt xong chiến thuật. Chúc bạn sớm thành Tài Phiệt!")
    ]

    if st.session_state.npc_minimized:
        if st.button("🐾 Gọi Mèo Fin hướng dẫn", key="npc_open"):
            st.session_state.npc_minimized = False
            st.rerun()
        return

    if st.session_state.npc_step < len(tour_steps):
        img_key, msg = tour_steps[st.session_state.npc_step]
        is_tour = True
    else:
        is_tour = False
        if st.session_state.current_event is not None:
            img_key = "npc_warn"
            msg = "Có biến cố bất ngờ ập tới kìa! Bạn hãy chọn phương án xử lý bên dưới trước khi qua tháng mới nhé!"
        elif st.session_state.stress >= 75:
            img_key = "npc_warn"
            msg = "Báo động đỏ! Stress của bạn chạm ngưỡng nguy hiểm rồi, ghé Trạm Chữa Lành đi chill gấp kẻo Burnout mất 15M!"
        elif st.session_state.cash < 5_000_000:
            img_key = "npc_warn"
            msg = "Ví tiền mặt hơi mỏng rồi đó! Cẩn thận biến cố bất ngờ, nhớ giữ tiền mặt hoặc rút bớt từ Két Dự Phòng nha."
        elif net_worth >= 200_000_000:
            img_key = "npc_rich"
            msg = "Quá cháy Chủ tịch ơi! Tài sản vượt mốc 200M rồi, xây thêm cơ sở kinh doanh để khóa sổ Tự Do Tài Chính luôn đi!"
        else:
            img_key = "npc_hi"
            msg = f"Tháng {st.session_state.month} đang ở chu kỳ {st.session_state.economy}. Bạn đã soi Tín hiệu Vũ trụ tháng tới chưa?"

    img_html = load_npc_image_html(img_key)
    npc_html = (
        f'<div class="npc-box">{img_html}'
        f'<div><div class="npc-name">🐾 MÈO FIN • HƯỚNG DẪN VIÊN FIN-CITY</div>'
        f'<p class="npc-msg">{msg}</p></div></div>'
    )
    st.markdown(npc_html, unsafe_allow_html=True)

    c1, c2, _ = st.columns([1.3, 1.1, 4])
    if is_tour:
        btn_label = "Tiếp theo ➡️" if st.session_state.npc_step < len(tour_steps) - 1 else "Bắt đầu chơi! 🚀"
        if c1.button(btn_label, key="npc_next", use_container_width=True, type="primary"):
            st.session_state.npc_step += 1
            st.rerun()
        if c2.button("Bỏ qua", key="npc_skip", use_container_width=True):
            st.session_state.npc_step = len(tour_steps)
            st.rerun()
    else:
        if c1.button("📖 Hướng dẫn lại", key="npc_replay", use_container_width=True):
            st.session_state.npc_step = 0
            st.rerun()
        if c2.button("Ẩn Mèo Fin", key="npc_hide", use_container_width=True):
            st.session_state.npc_minimized = True
            st.rerun()

# --- ĐỒ HỌA VECTOR: THẾ GIỚI THÀNH PHỐ ĐỘNG ---
def render_city_svg(economy, businesses):
    sky_themes = {
        "🚀 Bùng nổ": ("#1A0B2E", "#FF2A85", "#FEE440", "BULL RUN • THỊ TRƯỜNG HƯNG PHẤN"),
        "🌤️ Ổn định": ("#0B132B", "#1C2541", "#00F5D4", "CHILL MODE • KINH TẾ ỔN ĐỊNH"),
        "🔥 Lạm phát": ("#2B0902", "#9A3412", "#FB923C", "INFLATION ALERT • BÃO GIÁ ĐANG TỚI"),
        "⛈️ Suy thoái": ("#090A0F", "#1E293B", "#38BDF8", "RECESSION STORM • MÙA ĐÔNG TÀI CHÍNH"),
    }
    c1, c2, accent, status_label = sky_themes.get(economy, sky_themes["🌤️ Ổn định"])

    coffee_svg = ""
    if businesses["coffee"] > 0:
        coffee_svg = (
            '<g transform="translate(65, 118)">'
            '<rect x="0" y="22" width="68" height="40" rx="6" fill="#F59E0B" stroke="#FEF3C7" stroke-width="2"/>'
            '<polygon points="-6,22 74,22 64,6 4,6" fill="#FF2A85"/>'
            '<rect x="10" y="32" width="48" height="16" rx="3" fill="#090D16"/>'
            '<text x="34" y="43" fill="#FEE440" font-size="9" font-weight="bold" text-anchor="middle">CAFE x' + str(businesses["coffee"]) + '</text>'
            '</g>'
        )

    shop_svg = ""
    if businesses["shop"] > 0:
        shop_svg = (
            '<g transform="translate(175, 78)">'
            '<rect x="0" y="0" width="84" height="102" rx="8" fill="#1E293B" stroke="#00BBF9" stroke-width="2"/>'
            '<rect x="12" y="14" width="22" height="16" rx="3" fill="#00F5D4" opacity="0.85"/>'
            '<rect x="50" y="14" width="22" height="16" rx="3" fill="#00F5D4" opacity="0.85"/>'
            '<rect x="12" y="40" width="22" height="16" rx="3" fill="#FEE440" opacity="0.85"/>'
            '<rect x="50" y="40" width="22" height="16" rx="3" fill="#00F5D4" opacity="0.85"/>'
            '<rect x="14" y="68" width="56" height="18" rx="4" fill="#00BBF9"/>'
            '<text x="42" y="80" fill="#090D16" font-size="9" font-weight="bold" text-anchor="middle">E-COM x' + str(businesses["shop"]) + '</text>'
            '</g>'
        )

    tower_svg = ""
    if businesses["airbnb"] > 0:
        tower_svg = (
            '<g transform="translate(300, 32)">'
            '<rect x="0" y="14" width="96" height="134" rx="10" fill="#311042" stroke="#F472B6" stroke-width="2.5"/>'
            '<polygon points="48,0 16,14 80,14" fill="#FEE440"/>'
            '<rect x="14" y="26" width="68" height="12" rx="3" fill="#00F5D4" opacity="0.9"/>'
            '<rect x="14" y="46" width="68" height="12" rx="3" fill="#F472B6" opacity="0.9"/>'
            '<rect x="14" y="66" width="68" height="12" rx="3" fill="#00F5D4" opacity="0.9"/>'
            '<rect x="14" y="86" width="68" height="12" rx="3" fill="#FEE440" opacity="0.9"/>'
            '<rect x="12" y="110" width="72" height="20" rx="5" fill="#FF2A85"/>'
            '<text x="48" y="123" fill="#FFFFFF" font-size="9" font-weight="bold" text-anchor="middle">TOWER x' + str(businesses["airbnb"]) + '</text>'
            '</g>'
        )

    if economy == "⛈️ Suy thoái":
        weather_fx = (
            '<line x1="120" y1="20" x2="108" y2="55" stroke="#38BDF8" stroke-width="1.5" opacity="0.6"/>'
            '<line x1="260" y1="15" x2="248" y2="50" stroke="#38BDF8" stroke-width="1.5" opacity="0.6"/>'
            '<line x1="430" y1="25" x2="418" y2="60" stroke="#38BDF8" stroke-width="1.5" opacity="0.6"/>'
            '<polygon points="480,18 468,42 478,42 465,68 492,38 480,38" fill="#FEE440"/>'
        )
    elif economy == "🚀 Bùng nổ":
        weather_fx = (
            '<circle cx="460" cy="42" r="18" fill="none" stroke="#FEE440" stroke-width="2" stroke-dasharray="4 4"/>'
            '<circle cx="460" cy="42" r="6" fill="#FF2A85"/>'
            '<circle cx="515" cy="58" r="12" fill="none" stroke="#00F5D4" stroke-width="2" stroke-dasharray="3 3"/>'
        )
    else:
        weather_fx = '<circle cx="495" cy="42" r="16" fill="#FEE440" opacity="0.85"/>'

    empty_hint = ""
    if sum(businesses.values()) == 0:
        empty_hint = '<text x="290" y="135" fill="#94A3B8" font-size="12" text-anchor="middle">🏙️ Khu đất trống — Vào [Khu Khởi Nghiệp] để xây đế chế của bạn!</text>'

    svg_parts = [
        '<svg viewBox="0 0 580 195" width="100%" style="border-radius: 18px; border: 1px solid rgba(255,255,255,0.15); box-shadow: 0 10px 30px rgba(0,0,0,0.5);">',
        '<defs><linearGradient id="skyGrad" x1="0%" y1="0%" x2="0%" y2="100%">',
        f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/>',
        '</linearGradient></defs>',
        '<rect width="580" height="195" fill="url(#skyGrad)"/>',
        '<circle cx="50" cy="30" r="1.5" fill="#FFF" opacity="0.7"/>',
        '<circle cx="150" cy="22" r="2" fill="#FFF" opacity="0.8"/>',
        '<circle cx="340" cy="28" r="1.5" fill="#FFF" opacity="0.6"/>',
        weather_fx,
        '<rect x="20" y="110" width="35" height="70" fill="#0F172A" opacity="0.7"/>',
        '<rect x="142" y="95" width="28" height="85" fill="#0F172A" opacity="0.7"/>',
        '<rect x="266" y="105" width="28" height="75" fill="#0F172A" opacity="0.7"/>',
        '<rect x="415" y="88" width="42" height="92" fill="#0F172A" opacity="0.7"/>',
        '<rect x="465" y="115" width="38" height="65" fill="#0F172A" opacity="0.7"/>',
        '<rect x="512" y="98" width="45" height="82" fill="#0F172A" opacity="0.7"/>',
        coffee_svg,
        shop_svg,
        tower_svg,
        empty_hint,
        '<rect x="0" y="178" width="580" height="17" fill="#090D16"/>',
        f'<line x1="0" y1="178" x2="580" y2="178" stroke="{accent}" stroke-width="2.5"/>',
        '<rect x="14" y="12" width="275" height="24" rx="8" fill="rgba(9,13,22,0.75)" stroke="' + accent + '" stroke-width="1"/>',
        f'<text x="24" y="28" fill="{accent}" font-size="11" font-weight="bold">{status_label}</text>',
        '</svg>'
    ]
    return "".join(svg_parts)

# --- ĐỒ HỌA VECTOR: AVATAR NHÂN VẬT ĐỘNG ---
def render_avatar_svg(stress, net_worth, cash):
    if stress >= 80:
        aura = "#FF2A85"
        eyes = '<text x="32" y="54" fill="#FF2A85" font-size="13" font-weight="bold">X</text><text x="56" y="54" fill="#FF2A85" font-size="13" font-weight="bold">X</text>'
        mouth = '<path d="M 38 72 Q 50 62 62 72" stroke="#FF2A85" stroke-width="3" fill="none"/>'
        accessory = '<text x="72" y="34" font-size="16">💦</text>'
        mood_tag = "QUÁ TẢI / SẮP BURNOUT"
    elif net_worth >= 250_000_000:
        aura = "#FEE440"
        eyes = '<rect x="26" y="43" width="20" height="11" rx="3" fill="#090D16" stroke="#FEE440" stroke-width="1.5"/><rect x="54" y="43" width="20" height="11" rx="3" fill="#090D16" stroke="#FEE440" stroke-width="1.5"/><line x1="46" y1="48" x2="54" y2="48" stroke="#FEE440" stroke-width="2"/>'
        mouth = '<path d="M 38 66 Q 50 77 62 66" stroke="#00F5D4" stroke-width="3" fill="none"/>'
        accessory = '<polygon points="34,20 42,8 50,18 58,8 66,20" fill="#FEE440"/>'
        mood_tag = "CHỦ TỊCH NGẦM • FLEXING"
    elif cash < 3_000_000:
        aura = "#FB923C"
        eyes = '<circle cx="37" cy="49" r="4" fill="#F8FAFC"/><circle cx="63" cy="49" r="4" fill="#F8FAFC"/>'
        mouth = '<path d="M 40 70 Q 50 64 60 70" stroke="#FB923C" stroke-width="3" fill="none"/>'
        accessory = '<text x="70" y="35" font-size="15">💸</text>'
        mood_tag = "HỆ CHÁY VÍ • CẦN CỨU TRỢ"
    else:
        aura = "#00F5D4"
        eyes = '<circle cx="37" cy="49" r="4.5" fill="#00F5D4"/><circle cx="63" cy="49" r="4.5" fill="#00F5D4"/>'
        mouth = '<path d="M 39 66 Q 50 75 61 66" stroke="#00F5D4" stroke-width="3" fill="none"/>'
        accessory = '<path d="M 22 48 A 28 28 0 0 1 78 48" stroke="#9B5DE5" stroke-width="4" fill="none"/>'
        mood_tag = "DÂN CHƠI HỆ TỈNH TÁO"

    return "".join([
        '<div style="text-align:center; background:#131B2E; border:1px solid ' + aura + '; border-radius:18px; padding:12px;">',
        '<svg viewBox="0 0 100 95" width="95" height="90">',
        f'<circle cx="50" cy="52" r="36" fill="#1E293B" stroke="{aura}" stroke-width="3"/>',
        '<circle cx="50" cy="54" r="26" fill="#FDE68A"/>',
        '<path d="M 24 46 Q 50 22 76 46 Q 72 28 50 28 Q 28 28 24 46" fill="#1E1B4B"/>',
        eyes,
        mouth,
        accessory,
        '</svg>',
        f'<div style="font-family:JetBrains Mono,monospace; font-size:11px; font-weight:800; color:{aura}; margin-top:4px;">{mood_tag}</div>',
        '</div>'
    ])

# --- DỮ LIỆU MÔ HÌNH KINH DOANH & BIẾN CỐ GEN Z ---
BUSINESS_CATALOG = [
    {"id": "coffee", "name": "☕ Xe Cà Phê Take-Away", "cost": 30_000_000, "income": 4_500_000, "stress": 4, "tag": "Khởi nghiệp Vốn Nhỏ", "desc": "Bán sáng trước cổng văn phòng, hoàn vốn cực nhanh."},
    {"id": "shop", "name": "📦 Shop E-Com & Affiliate", "cost": 75_000_000, "income": 12_000_000, "stress": 7, "tag": "Bắt Trend Thời Đại", "desc": "Livestream chốt đơn tự động, dòng tiền tăng mạnh."},
    {"id": "airbnb", "name": "🏢 Căn Hộ Studio Cho Thuê", "cost": 160_000_000, "income": 26_000_000, "stress": 5, "tag": "Trùm Dòng Tiền", "desc": "Thuê nguyên căn rồi cho thuê lại, tiền về đều mỗi tháng."},
]

EVENTS_POOL = [
    {
        "title": "📱 Cơn sốt iPhone Titan mới ra mắt",
        "desc": "Cửa hàng tung deal trả góp 0% (phí chuyển đổi 2 triệu), tổng thiệt hại 28 triệu. Cả phòng làm việc ai cũng đã lên đời.",
        "options": [
            {"label": "Chốt đơn flex cho bằng bạn bè (-28M, -15 Stress)", "cash": -28_000_000, "stress": -15, "iq": 0, "salary": 0},
            {"label": "Giữ cái đầu lạnh, dùng tiếp máy cũ (+6 IQ, +5 Stress)", "cash": 0, "stress": 5, "iq": 6, "salary": 0},
        ]
    },
    {
        "title": "🍻 Chiến hữu rủ góp vốn mở Pub Chill",
        "desc": "Bạn thân rủ góp 40 triệu mở quán bia rooftop, cam kết 'x2 tài khoản sau 3 tháng, không ngon không lấy tiền'.",
        "options": [
            {"label": "All-in tình bạn! (-40M, 45% nhận lại 85M / 55% mất trắng)", "special": "gamble_friend"},
            {"label": "Say No, giữ tiền đánh chứng chỉ quỹ (+6 IQ)", "cash": 0, "stress": 0, "iq": 6, "salary": 0},
        ]
    },
    {
        "title": "💼 Sếp giao kèo dự án triệu đô",
        "desc": "Công ty có dự án gấp. Nhận làm lead sẽ được thưởng nóng 15 triệu và tăng lương cứng 2.5 triệu/tháng, nhưng cày đêm hơi căng.",
        "options": [
            {"label": "Nhận kèo cày cuốc! (+15M, +2.5M lương/tháng, +20 Stress)", "cash": 15_000_000, "stress": 20, "iq": 5, "salary": 2_500_000},
            {"label": "Từ chối để bảo vệ sức khỏe tinh thần (-12 Stress)", "cash": 0, "stress": -12, "iq": 0, "salary": 0},
        ]
    },
    {
        "title": "🎓 Bootcamp Đầu Tư & Vĩ Mô Thực Chiến",
        "desc": "Khóa học đọc vị dòng tiền cá mập và chu kỳ lãi suất (học phí 10 triệu).",
        "options": [
            {"label": "Đầu tư vào não (-10M, +20 IQ, +1M lương/tháng)", "cash": -10_000_000, "stress": 4, "iq": 20, "salary": 1_000_000},
            {"label": "Xem video miễn phí trên mạng (+5 IQ)", "cash": 0, "stress": 0, "iq": 5, "salary": 0},
        ]
    },
    {
        "title": "🛵 Xe hỏng giữa trời mưa tầm tã",
        "desc": "Chiếc xe đi làm bỗng dưng tắt máy giữa ngã tư giờ tan tầm.",
        "options": [
            {"label": "Vào hãng thay đồ zin (-6M, +4 Stress)", "cash": -6_000_000, "stress": 4, "iq": 0, "salary": 0},
            {"label": "Sửa tạm tiệm vỉa hè (-2M, +14 Stress vì hay chết máy)", "cash": -2_000_000, "stress": 14, "iq": 0, "salary": 0},
        ]
    }
]

ECONOMY_STATES = {
    "🚀 Bùng nổ": {"gold": (-0.02, 0.04), "stock": (0.05, 0.15), "crypto": (0.10, 0.48)},
    "🌤️ Ổn định": {"gold": (0.00, 0.03), "stock": (0.01, 0.06), "crypto": (-0.12, 0.18)},
    "🔥 Lạm phát": {"gold": (0.06, 0.14), "stock": (-0.06, 0.03), "crypto": (-0.22, 0.15)},
    "⛈️ Suy thoái": {"gold": (0.04, 0.11), "stock": (-0.16, -0.04), "crypto": (-0.42, -0.06)},
}

# --- KHỞI TẠO & LOGIC GAME ---
def generate_next_cycle_and_rumor(iq):
    next_eco = random.choice(list(ECONOMY_STATES.keys()))
    accuracy = min(0.95, 0.52 + iq * 0.0043)
    is_true = random.random() < accuracy
    displayed_eco = next_eco if is_true else random.choice([k for k in ECONOMY_STATES.keys() if k != next_eco])

    rumors = {
        "🚀 Bùng nổ": "Tín hiệu vũ trụ: Cá mập đang gom mạnh Quỹ VN30 và Crypto, sóng tăng trưởng sắp nổ!",
        "🌤️ Ổn định": "Bản tin vĩ mô: Dòng tiền đi ngang, thị trường tích lũy êm đềm chưa có biến động sốc.",
        "🔥 Lạm phát": "Báo động đỏ: Giá cả leo thang phi mã, giới đầu tư đang trú ẩn ồ ạt vào Vàng!",
        "⛈️ Suy thoái": "Tin mật hành lang: Thanh khoản thắt chặt, tài sản rủi ro có nguy cơ sập hầm tháng tới!",
    }
    return next_eco, rumors[displayed_eco], int(accuracy * 100)

def init_game():
    st.session_state.month = 1
    st.session_state.max_months = 36
    st.session_state.cash = 50_000_000
    st.session_state.savings = 0
    st.session_state.salary = 15_000_000
    st.session_state.expenses = 9_000_000
    st.session_state.stress = 20
    st.session_state.iq = 15
    st.session_state.economy = "🌤️ Ổn định"
    st.session_state.survived_recession = False

    st.session_state.assets = {
        "gold": {"name": "🥇 Vàng Miếng 9999", "price": 8_000_000, "units": 0.0, "cost_basis": 0.0, "last_chg": 0.0, "risk": "Thấp • Trú ẩn lạm phát"},
        "stock": {"name": "📈 Quỹ ETF VN30", "price": 1_000_000, "units": 0.0, "cost_basis": 0.0, "last_chg": 0.0, "risk": "Trung bình • Tăng trưởng đều"},
        "crypto": {"name": "🪙 Altcoin / Meme", "price": 5_000_000, "units": 0.0, "cost_basis": 0.0, "last_chg": 0.0, "risk": "Siêu cao • Dễ x2 hoặc chia đôi"},
    }
    st.session_state.businesses = {"coffee": 0, "shop": 0, "airbnb": 0}
    st.session_state.current_event = None
    st.session_state.game_over = False
    st.session_state.end_reason = ""
    st.session_state.logs = ["🌃 Chào mừng cư dân mới đến FIN-CITY 2077! Vốn khởi điểm: 50M."]

    next_eco, rumor, acc = generate_next_cycle_and_rumor(st.session_state.iq)
    st.session_state.next_economy = next_eco
    st.session_state.rumor = rumor
    st.session_state.rumor_acc = acc

    st.session_state.history = [{
        "Tháng": 1,
        "Tổng tài sản (M)": 50.0,
        "Tiền mặt & Tiết kiệm (M)": 50.0,
        "Đầu tư & Kinh doanh (M)": 0.0
    }]

if "month" not in st.session_state:
    init_game()

def calc_metrics():
    inv_val = sum(a["units"] * a["price"] for a in st.session_state.assets.values())
    biz_val = sum(st.session_state.businesses[b["id"]] * b["cost"] * 0.85 for b in BUSINESS_CATALOG)
    passive_income = sum(st.session_state.businesses[b["id"]] * b["income"] for b in BUSINESS_CATALOG) + (st.session_state.savings * 0.005)
    net_worth = st.session_state.cash + st.session_state.savings + inv_val + biz_val
    return net_worth, inv_val, biz_val, passive_income

def get_unlocked_badges(net_worth, passive_income):
    return [
        ("☕ Chủ Tịch Xe Đẩy", st.session_state.businesses["coffee"] >= 1),
        ("📦 Trùm Chốt Đơn", st.session_state.businesses["shop"] >= 1),
        ("💎 Diamond Hands", st.session_state.survived_recession),
        ("🧠 Não To Hệ Chiến", st.session_state.iq >= 60),
        ("👑 Tự Do Tài Chính", passive_income >= st.session_state.expenses),
        ("🚀 Triệu Phú FIN-CITY", net_worth >= 300_000_000),
    ]

def advance_month():
    prev_eco = st.session_state.economy
    eco = st.session_state.next_economy
    st.session_state.economy = eco
    ranges = ECONOMY_STATES[eco]

    inv_before = sum(a["units"] * a["price"] for a in st.session_state.assets.values())
    if prev_eco == "⛈️ Suy thoái" and inv_before > 0:
        st.session_state.survived_recession = True

    for key, asset in st.session_state.assets.items():
        low, high = ranges[key]
        pct = random.uniform(low, high)
        asset["price"] = max(100_000, asset["price"] * (1 + pct))
        asset["last_chg"] = pct * 100

    interest = st.session_state.savings * 0.005
    st.session_state.savings += interest

    biz_income = sum(st.session_state.businesses[b["id"]] * b["income"] for b in BUSINESS_CATALOG)
    biz_stress = sum(st.session_state.businesses[b["id"]] * b["stress"] for b in BUSINESS_CATALOG)

    living_cost = st.session_state.expenses * (1.15 if eco == "🔥 Lạm phát" else 1.0)
    net_cashflow = st.session_state.salary + biz_income - living_cost
    st.session_state.cash += net_cashflow

    net_worth, inv_val, biz_val, passive_income = calc_metrics()
    crypto_val = st.session_state.assets["crypto"]["units"] * st.session_state.assets["crypto"]["price"]
    crypto_ratio = (crypto_val / net_worth) if net_worth > 0 else 0
    crypto_stress = 12 if crypto_ratio > 0.35 else (5 if crypto_ratio > 0.1 else 0)

    st.session_state.stress = max(0, min(100, st.session_state.stress + biz_stress + crypto_stress - 3))
    st.session_state.logs.insert(0, f"📅 Tháng {st.session_state.month + 1} [{eco}]: Dòng tiền ròng {fmt_vnd(net_cashflow)} | Lãi tiết kiệm +{fmt_vnd(interest)}")

    if st.session_state.stress >= 100:
        st.session_state.cash -= 15_000_000
        st.session_state.stress = 45
        st.session_state.logs.insert(0, "🏥 BURNOUT! Stress chạm 100%, bạn phải nhập viện hồi sức mất 15M!")

    if st.session_state.cash < 0:
        deficit = -st.session_state.cash
        if st.session_state.savings >= deficit:
            st.session_state.savings -= deficit
            st.session_state.cash = 0
            st.session_state.logs.insert(0, f"⚠️ Hụt tiền mặt! Tự động rút {fmt_vnd(deficit)} từ Quỹ Dự Phòng.")
        else:
            st.session_state.cash += st.session_state.savings
            st.session_state.savings = 0
            for key, asset in st.session_state.assets.items():
                if st.session_state.cash >= 0:
                    break
                val = asset["units"] * asset["price"]
                if val > 0:
                    st.session_state.cash += val * 0.95
                    asset["units"] = 0.0
                    asset["cost_basis"] = 0.0
                    st.session_state.logs.insert(0, f"🚨 BÁN THÁO {asset['name']} (phí phạt 5%) để trả chi phí sinh hoạt!")

    st.session_state.month += 1
    net_worth, inv_val, biz_val, passive_income = calc_metrics()

    st.session_state.history.append({
        "Tháng": st.session_state.month,
        "Tổng tài sản (M)": round(net_worth / 1_000_000, 2),
        "Tiền mặt & Tiết kiệm (M)": round((st.session_state.cash + st.session_state.savings) / 1_000_000, 2),
        "Đầu tư & Kinh doanh (M)": round((inv_val + biz_val) / 1_000_000, 2),
    })

    if st.session_state.cash < 0 or net_worth <= 0:
        st.session_state.game_over = True
        st.session_state.end_reason = "bankrupt"
        return
    if st.session_state.month >= st.session_state.max_months:
        st.session_state.game_over = True
        st.session_state.end_reason = "completed"
        return

    next_eco, rumor, acc = generate_next_cycle_and_rumor(st.session_state.iq)
    st.session_state.next_economy = next_eco
    st.session_state.rumor = rumor
    st.session_state.rumor_acc = acc

    if random.random() < 0.45:
        st.session_state.current_event = random.choice(EVENTS_POOL)

# --- BĂNG CHẠY THỜI SỰ VŨ TRỤ ---
net_worth, inv_val, biz_val, passive_income = calc_metrics()
ticker_text = (
    f"📡 LIVE FIN-CITY NEWS • THÁNG {st.session_state.month}/36 • "
    f"CHU KỲ: {st.session_state.economy} • "
    f"TIN HÀNH LANG (ĐỘ CHÍNH XÁC {st.session_state.rumor_acc}%): {st.session_state.rumor} • "
    f"TỰ DO TÀI CHÍNH: {min(100, int((passive_income / st.session_state.expenses) * 100))}% • "
    f"LƯU Ý: ĐỪNG ĐỂ STRESS CHẠM 100%!"
)
st.markdown(f'<div class="ticker-wrap"><div class="ticker-move">{ticker_text}</div></div>', unsafe_allow_html=True)

# --- MÀN HÌNH TỔNG KẾT: THẺ CĂN CƯỚC CƯ DÂN FIN-CITY ---
if st.session_state.game_over:
    if st.session_state.end_reason == "completed":
        st.balloons()

    if st.session_state.end_reason == "bankrupt":
        rank_title = "💥 TÂN BINH CHÁY TÚI"
        rank_color = "#FF2A85"
        summary = "Bạn đã hết sạch thanh khoản giữa cơn bão thị trường. Bài học xương máu: Luôn thủ sẵn Quỹ Dự Phòng 3-6 tháng chi tiêu trước khi xuống tiền!"
        end_npc = "npc_warn"
    elif passive_income >= st.session_state.expenses and net_worth >= 350_000_000:
        rank_title = "👑 TÀI PHIỆT FIN-CITY 2077"
        rank_color = "#FEE440"
        summary = "Đỉnh nóc kịch trần! Thu nhập thụ động đã gánh toàn bộ chi phí sống. Bạn chính thức nghỉ hưu sớm và làm chủ cuộc chơi!"
        end_npc = "npc_rich"
    elif net_worth >= 220_000_000:
        rank_title = "🦁 CHIẾN THẦN LÃI KÉP"
        rank_color = "#00F5D4"
        summary = "Tài sản nhân lên cực ấn tượng! Lần tới hãy mở thêm các cơ sở kinh doanh để đẩy thu nhập thụ động vượt chi tiêu nhé."
        end_npc = "npc_rich"
    else:
        rank_title = "🛡️ NGƯỜI SỐNG SÓT HỆ AN TOÀN"
        rank_color = "#00BBF9"
        summary = "Bạn đã vượt qua 36 tháng mà không bị thị trường quật ngã, nhưng vẫn hơi rén trước các cơ hội lớn. Thử chơi lại với chiến thuật táo bạo hơn!"
        end_npc = "npc_hi"

    badges = get_unlocked_badges(net_worth, passive_income)
    badges_html = "".join([
        f'<span class="badge-chip">{b[0]}</span>' if b[1] else f'<span class="badge-locked">🔒 {b[0]}</span>'
        for b in badges
    ])
    end_npc_img = load_npc_image_html(end_npc)

    passport_html = "".join([
        f'<div style="background: linear-gradient(135deg, #131B2E 0%, #1E1B4B 100%); border: 2px solid {rank_color}; border-radius: 24px; padding: 26px; box-shadow: 0 0 35px rgba(0, 245, 212, 0.2); margin-bottom: 20px;">',
        '<div style="display:flex; justify-content:space-between; align-items:center; gap:18px; flex-wrap:wrap;">',
        f'<div><div style="color:#94A3B8; font-size:12px; letter-spacing:2px;">FIN-CITY CITIZEN PASSPORT • CHỤP MÀN HÌNH ĐỂ FLEX</div>',
        f'<div style="font-size:30px; font-weight:800; color:{rank_color}; margin:6px 0;">{rank_title}</div>',
        f'<div style="color:#E2E8F0; max-width:660px; font-size:15px;">{summary}</div></div>',
        f'<div>{end_npc_img}</div>',
        '</div>',
        '<hr style="border-color: rgba(255,255,255,0.1); margin: 16px 0;">',
        f'<div><b style="color:#94A3B8; font-size:13px;">HUY HIỆU ĐÃ MỞ KHÓA:</b><br>{badges_html}</div>',
        '</div>'
    ])
    st.markdown(passport_html, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💎 Tổng Tài Sản", fmt_tr(net_worth))
    c2.metric("📈 Tăng Trưởng Vốn", f"{((net_worth - 50_000_000)/50_000_000)*100:+.1f}%")
    c3.metric("💸 Thu Nhập Thụ Động", f"{fmt_tr(passive_income)}/tháng")
    c4.metric("🧠 IQ Tài Chính", f"{st.session_state.iq}/100")

    df_hist = pd.DataFrame(st.session_state.history)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_hist["Tháng"], y=df_hist["Tổng tài sản (M)"], mode="lines+markers", name="Tổng tài sản (M)", fill="tozeroy", line=dict(color="#00F5D4", width=3)))
    fig.update_layout(
        title="Biểu đồ Tăng Trưởng Tài Sản 36 Tháng",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(19,27,46,0.6)",
        font=dict(color="#F8FAFC"),
        height=360
    )
    st.plotly_chart(fig, use_container_width=True)

    if st.button("🚀 CHƠI LƯỢT MỚI & THỬ CHIẾN THUẬT KHÁC", type="primary", use_container_width=True):
        init_game()
        st.rerun()
    st.stop()

# --- NPC MÈO FIN HƯỚNG DẪN & TƯƠNG TÁC ---
render_npc_guide(net_worth)

# --- HUD TRUNG TÂM: THẾ GIỚI THÀNH PHỐ + AVATAR + CHỈ SỐ ---
col_world, col_hud = st.columns([1.45, 1])

with col_world:
    st.markdown(render_city_svg(st.session_state.economy, st.session_state.businesses), unsafe_allow_html=True)

with col_hud:
    h_left, h_right = st.columns([1, 1.35])
    with h_left:
        st.markdown(render_avatar_svg(st.session_state.stress, net_worth, st.session_state.cash), unsafe_allow_html=True)
        if st.button("🔄 Reset Game", use_container_width=True):
            init_game()
            st.rerun()
    with h_right:
        st.markdown(f"**⏳ Thời gian:** `Tháng {st.session_state.month} / {st.session_state.max_months}`")
        st.progress(st.session_state.month / st.session_state.max_months)

        freedom_pct = min(100, int((passive_income / st.session_state.expenses) * 100))
        st.markdown(f"**🎯 Tự Do Tài Chính:** `{freedom_pct}%` ({fmt_tr(passive_income)}/{fmt_tr(st.session_state.expenses)})")
        st.progress(freedom_pct / 100)

        st.markdown(f"**🧠 IQ Tài chính:** `{st.session_state.iq}/100` | **😓 Stress:** `{st.session_state.stress}/100`")
        st.progress(st.session_state.stress / 100)

# --- 4 CHỈ SỐ TÀI CHÍNH CHÍNH ---
m1, m2, m3, m4 = st.columns(4)
m1.metric("💎 Tổng Tài Sản", fmt_tr(net_worth))
m2.metric("💵 Tiền Mặt Sẵn Sàng", fmt_tr(st.session_state.cash))
m3.metric("🏦 Quỹ Dự Phòng (6%/năm)", fmt_tr(st.session_state.savings))
m4.metric("🚀 Danh Mục Đầu Tư & KD", fmt_tr(inv_val + biz_val))

# --- HỘP TIN HÀNH LANG & NÚT QUA THÁNG / XỬ LÝ BIẾN CỐ ---
st.markdown(
    f'<div class="rumor-card">🔮 <b>Tín hiệu Vũ trụ tháng tới</b> (Độ uy tín theo IQ: <b>{st.session_state.rumor_acc}%</b>): {st.session_state.rumor}</div>',
    unsafe_allow_html=True
)

if st.session_state.current_event is not None:
    ev = st.session_state.current_event
    st.markdown(f'<div class="event-card"><h4>⚡ BIẾN CỐ ĐỘT XUẤT: {ev["title"]}</h4><p style="margin:0;">{ev["desc"]}</p></div>', unsafe_allow_html=True)
    ev_cols = st.columns(len(ev["options"]))
    for idx, opt in enumerate(ev["options"]):
        if ev_cols[idx].button(opt["label"], key=f"ev_{idx}", use_container_width=True, type="primary" if idx == 0 else "secondary"):
            if opt.get("special") == "gamble_friend":
                st.session_state.cash -= 40_000_000
                if random.random() < 0.45:
                    st.session_state.cash += 85_000_000
                    st.session_state.logs.insert(0, "🎉 Pub chill đông nghẹt khách! Bạn thu về 85M (lãi ròng 45M).")
                else:
                    st.session_state.logs.insert(0, "💀 Quán vắng khách phải sang nhượng gấp! Bạn bay màu 40M.")
            else:
                st.session_state.cash += opt["cash"]
                st.session_state.stress = max(0, min(100, st.session_state.stress + opt["stress"]))
                st.session_state.iq = min(100, st.session_state.iq + opt["iq"])
                st.session_state.salary += opt["salary"]
                st.session_state.logs.insert(0, f"⚡ Đã chốt phương án: {ev['title']}")
            st.session_state.current_event = None
            st.rerun()
else:
    if st.button(f"⏭️ QUA THÁNG {st.session_state.month + 1} (NHẬN LƯƠNG +{fmt_tr(st.session_state.salary)} & DÒNG TIỀN)", type="primary", use_container_width=True):
        advance_month()
        st.rerun()

# --- BẢN ĐỒ ĐIỀU HƯỚNG CÁC KHU VỰC TRONG THẾ GIỚI ---
district = st.radio(
    "Chọn khu vực khám phá:",
    [
        "📈 Sàn Giao Dịch Neon",
        "🏗️ Khu Khởi Nghiệp",
        "🧘 Học Viện & Chữa Lành",
        "🏆 Thành Tựu & Biểu Đồ"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

if district == "📈 Sàn Giao Dịch Neon":
    with st.container(border=True):
        st.subheader("🏦 Két Sắt Dự Phòng (Lãi 0.5%/tháng • An toàn tuyệt đối)")
        sc1, sc2, sc3, sc4 = st.columns([2, 1, 1, 1])
        sav_amt = sc1.number_input("Số tiền gửi / rút (VNĐ)", min_value=0, value=5_000_000, step=1_000_000, key="sav_input")
        if sc2.button("📥 Nạp Két", use_container_width=True):
            if sav_amt <= st.session_state.cash:
                st.session_state.cash -= sav_amt
                st.session_state.savings += sav_amt
                st.rerun()
            else:
                st.toast("❌ Không đủ tiền mặt!", icon="⚠️")
        if sc3.button("📤 Rút Két", use_container_width=True):
            if sav_amt <= st.session_state.savings:
                st.session_state.savings -= sav_amt
                st.session_state.cash += sav_amt
                st.rerun()
            else:
                st.toast("❌ Số dư két không đủ!", icon="⚠️")
        if sc4.button("💥 Rút Hết", use_container_width=True):
            st.session_state.cash += st.session_state.savings
            st.session_state.savings = 0
            st.rerun()

    cols = st.columns(3)
    for idx, (key, asset) in enumerate(st.session_state.assets.items()):
        with cols[idx]:
            with st.container(border=True):
                st.subheader(asset["name"])
                st.caption(f"⚡ {asset['risk']}")
                st.metric(
                    "Thị giá hiện tại",
                    fmt_vnd(asset["price"]),
                    delta=f"{asset['last_chg']:+.1f}% tháng qua" if st.session_state.month > 1 else None
                )
                cur_val = asset["units"] * asset["price"]
                pnl = cur_val - asset["cost_basis"]
                st.write(f"Đang nắm giữ: **{fmt_vnd(cur_val)}**")
                if asset["cost_basis"] > 0:
                    st.caption(f"Tạm tính: **{pnl:+,.0f} đ** ({(pnl/asset['cost_basis'])*100:+.1f}%)")
                else:
                    st.caption("Chưa vào lệnh mã này")

                trade_amt = st.number_input("Vốn vào/ra (VNĐ)", min_value=0, value=10_000_000, step=2_000_000, key=f"amt_{key}")
                b1, b2, b3 = st.columns(3)
                if b1.button("🟢 Mua", key=f"buy_{key}", use_container_width=True, type="primary"):
                    if trade_amt > 0 and trade_amt <= st.session_state.cash:
                        asset["units"] += trade_amt / asset["price"]
                        asset["cost_basis"] += trade_amt
                        st.session_state.cash -= trade_amt
                        st.rerun()
                    else:
                        st.toast("❌ Ví tiền mặt không đủ!", icon="⚠️")
                if b2.button("🔴 Bán", key=f"sell_{key}", use_container_width=True):
                    if trade_amt > 0 and cur_val >= trade_amt:
                        ratio = trade_amt / cur_val
                        asset["units"] *= (1 - ratio)
                        asset["cost_basis"] *= (1 - ratio)
                        st.session_state.cash += trade_amt
                        st.rerun()
                    else:
                        st.toast("❌ Không đủ tài sản để bán!", icon="⚠️")
                if b3.button("⚡ Chốt Hết", key=f"sellall_{key}", use_container_width=True):
                    if cur_val > 0:
                        st.session_state.cash += cur_val
                        asset["units"] = 0.0
                        asset["cost_basis"] = 0.0
                        st.rerun()

elif district == "🏗️ Khu Khởi Nghiệp":
    st.info("🏙️ Mỗi cơ sở bạn xây dựng sẽ **hiển thị trực tiếp trên bản đồ thành phố** phía trên và bơm dòng tiền thụ động mỗi tháng!")
    b_cols = st.columns(3)
    for idx, biz in enumerate(BUSINESS_CATALOG):
        with b_cols[idx]:
            with st.container(border=True):
                owned = st.session_state.businesses[biz["id"]]
                st.caption(f"🏷️ {biz['tag']}")
                st.subheader(biz["name"])
                st.write(biz["desc"])
                st.markdown(f"- 💰 Vốn xây dựng: **{fmt_vnd(biz['cost'])}**\n- 💵 Dòng tiền: **+{fmt_vnd(biz['income'])}/tháng**\n- 😓 Áp lực vận hành: **+{biz['stress']} Stress/tháng**\n- 🏢 Đang sở hữu: **{owned}** cơ sở")
                if st.button(f"🏗️ Xây Mới ({fmt_tr(biz['cost'])})", key=f"open_{biz['id']}", use_container_width=True, type="primary"):
                    if st.session_state.cash >= biz["cost"]:
                        st.session_state.cash -= biz["cost"]
                        st.session_state.businesses[biz["id"]] += 1
                        st.session_state.logs.insert(0, f"🏗️ Đã xây thêm 1 {biz['name']} trên bản đồ thành phố!")
                        st.rerun()
                    else:
                        st.toast("❌ Chưa đủ tiền mặt để mở cơ sở này!", icon="⚠️")

elif district == "🧘 Học Viện & Chữa Lành":
    u1, u2 = st.columns(2)
    with u1:
        with st.container(border=True):
            st.subheader("🧠 Học Viện Tài Chính & AI")
            st.write("Nâng cấp kỹ năng đọc vị thị trường (**+10 IQ**) và tăng thu nhập chính (**+1.5M lương/tháng**).")
            st.write("Học phí: **8,000,000 đ** | Stress: **+6**")
            if st.button("📚 Đăng Ký Khóa Học (-8M)", use_container_width=True, type="primary"):
                if st.session_state.cash >= 8_000_000:
                    st.session_state.cash -= 8_000_000
                    st.session_state.iq = min(100, st.session_state.iq + 10)
                    st.session_state.salary += 1_500_000
                    st.session_state.stress = min(100, st.session_state.stress + 6)
                    st.session_state.logs.insert(0, "🧠 Nâng cấp bản thân thành công: +10 IQ & +1.5M lương tháng!")
                    st.rerun()
                else:
                    st.toast("❌ Không đủ 8M tiền mặt!", icon="⚠️")
    with u2:
        with st.container(border=True):
            st.subheader("🏝️ Trạm Chữa Lành & Glamping")
            st.write("Xả hơi cuối tuần giúp giảm ngay **-25 Stress**, tránh nguy cơ nhập viện vì Burnout.")
            st.write("Chi phí: **5,000,000 đ**")
            if st.button("🍹 Đi Chill Ngay (-5M)", use_container_width=True):
                if st.session_state.cash >= 5_000_000:
                    st.session_state.cash -= 5_000_000
                    st.session_state.stress = max(0, st.session_state.stress - 25)
                    st.session_state.logs.insert(0, "🏝️ Chuyến đi chữa lành giúp bạn hồi phục -25 Stress!")
                    st.rerun()
                else:
                    st.toast("❌ Không đủ 5M tiền mặt!", icon="⚠️")

elif district == "🏆 Thành Tựu & Biểu Đồ":
    with st.container(border=True):
        st.subheader("🎖️ Bộ Sưu Tập Huy Hiệu Cư Dân")
        badges = get_unlocked_badges(net_worth, passive_income)
        badges_html = "".join([
            f'<span class="badge-chip">{b[0]}</span>' if b[1] else f'<span class="badge-locked">🔒 {b[0]}</span>'
            for b in badges
        ])
        st.markdown(badges_html, unsafe_allow_html=True)

    df_hist = pd.DataFrame(st.session_state.history)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_hist["Tháng"], y=df_hist["Tổng tài sản (M)"], mode="lines+markers", name="Tổng tài sản", line=dict(color="#00F5D4", width=3)))
    fig.add_trace(go.Scatter(x=df_hist["Tháng"], y=df_hist["Đầu tư & Kinh doanh (M)"], mode="lines", name="Đầu tư & Kinh doanh", line=dict(color="#FF2A85", dash="dot", width=2.5)))
    fig.update_layout(
        title="Biểu đồ Tăng Trưởng Tài Sản (Triệu VNĐ)",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(19,27,46,0.6)",
        font=dict(color="#F8FAFC"),
        height=320
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📜 Nhật Ký Giao Dịch & Biến Cố")
    for log in st.session_state.logs[:10]:
        st.write(log)
