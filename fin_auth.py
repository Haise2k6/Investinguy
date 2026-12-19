import os
import re
import html
import streamlit as st
from supabase import create_client

INTERNAL_EMAIL_DOMAIN = "fincity2077.app"

AUTH_PAGE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=JetBrains+Mono:wght@600;700&family=Nunito:wght@600;700;800&display=swap');

/* Ẩn thanh header/footer mặc định chỉ khi ở trang đăng nhập */
#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
}

/* Nền tím đen Cyberpunk cho trang đăng nhập */
.stApp {
    background-color: #070019 !important;
    background-image:
        radial-gradient(circle at 18% 42%, rgba(217, 70, 239, 0.20), transparent 36%),
        radial-gradient(circle at 82% 48%, rgba(6, 182, 212, 0.16), transparent 34%),
        radial-gradient(circle at 50% 100%, rgba(126, 34, 206, 0.24), transparent 42%) !important;
    overflow-x: hidden !important;
}

.block-container {
    position: relative;
    z-index: 2;
    max-width: 1180px !important;
    padding-top: 1.4rem !important;
    padding-bottom: 1.8rem !important;
}

/* Các dải chấm đèn rơi phía sau */
.fin-dot-trails {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
}
.fin-dot-col {
    position: absolute;
    top: 62px;
    width: 6px;
    background-repeat: repeat-y;
    background-size: 6px 18px;
    -webkit-mask-image: linear-gradient(to bottom, transparent 0%, #000 18%, #000 72%, transparent 100%);
    mask-image: linear-gradient(to bottom, transparent 0%, #000 18%, #000 72%, transparent 100%);
    opacity: 0.72;
}
.fin-dot-col.cyan {
    background-image: radial-gradient(circle, #00e5ff 2.1px, transparent 2.4px);
    filter: drop-shadow(0 0 6px rgba(0, 229, 255, 0.7));
}
.fin-dot-col.pink {
    background-image: radial-gradient(circle, #d946ef 1.9px, transparent 2.2px);
    filter: drop-shadow(0 0 6px rgba(217, 70, 239, 0.65));
}

/* Thanh HUD trên cùng */
.fin-auth-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    padding: 10px 22px;
    margin-bottom: 24px;
    border-bottom: 1px solid rgba(192, 132, 252, 0.28);
    background: linear-gradient(90deg, rgba(16, 4, 42, 0.85), rgba(32, 6, 68, 0.72), rgba(16, 4, 42, 0.85));
    border-radius: 12px;
    font-family: 'Chakra Petch', sans-serif;
}
.fin-nav-links {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 22px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.2px;
    color: #38BDF8;
    text-transform: uppercase;
}
.fin-nav-brand {
    color: #F5D0FE;
    font-size: 13.5px;
    letter-spacing: 1.6px;
}
.fin-nav-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: #FFFFFF;
    color: #2E1065;
    padding: 5px 15px;
    border-radius: 999px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    box-shadow: 0 0 14px rgba(0, 229, 255, 0.35);
    white-space: nowrap;
}
.fin-live-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 8px #10B981;
}

/* Hiệu ứng nổi nhẹ cho máy game SVG bên trái */
.fin-console-stage {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding-top: 6px;
}
.fin-console-float {
    width: 100%;
    max-width: 560px;
    animation: finFloat 4.6s ease-in-out infinite;
    transform-origin: center center;
}
@keyframes finFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
}
.fin-hero-arc-wrap {
    width: 100%;
    max-width: 560px;
    margin-top: -18px;
    position: relative;
    text-align: center;
}
.fin-hero-tagline {
    margin-top: -42px;
    padding: 0 28px;
    font-family: 'Nunito', sans-serif;
    font-size: 12.5px;
    line-height: 1.45;
    color: #E9D5FF;
    opacity: 0.92;
}

/* Thẻ đăng nhập tím gradient viền đôi hồng-xanh */
[data-testid="stForm"] {
    border: 2.5px solid transparent !important;
    border-radius: 22px !important;
    padding: 28px 26px 24px 26px !important;
    background-image:
        linear-gradient(165deg, rgba(108, 12, 152, 0.94) 0%, rgba(58, 9, 110, 0.96) 55%, rgba(28, 6, 70, 0.98) 100%),
        linear-gradient(125deg, #ff2bd6 0%, #8b5cf6 50%, #00e5ff 100%) !important;
    background-origin: border-box !important;
    background-clip: padding-box, border-box !important;
    box-shadow:
        -10px 0 32px rgba(255, 43, 214, 0.28),
        10px 0 32px rgba(0, 229, 255, 0.24),
        0 20px 50px rgba(0, 0, 0, 0.58) !important;
}

.fin-card-title {
    text-align: center;
    font-family: 'Chakra Petch', sans-serif;
    font-size: 26px;
    font-weight: 700;
    letter-spacing: 2.5px;
    color: #FFFFFF;
    margin: 2px 0 4px 0;
    text-shadow: 0 0 16px rgba(0, 229, 255, 0.4);
}
.fin-card-sub {
    text-align: center;
    font-family: 'Nunito', sans-serif;
    font-size: 12px;
    color: #E9D5FF;
    opacity: 0.85;
    margin-bottom: 16px;
}

/* Nhãn + ô nhập dạng viên thuốc trắng */
[data-testid="stForm"] [data-testid="stTextInput"] label p {
    color: #F3E8FF !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    margin-bottom: 2px !important;
}
[data-testid="stForm"] [data-baseweb="input"] {
    background: #FFFFFF !important;
    border: 2px solid rgba(255, 255, 255, 0.9) !important;
    border-radius: 999px !important;
    min-height: 44px !important;
    padding-left: 8px !important;
    padding-right: 10px !important;
    box-shadow: 0 4px 16px rgba(10, 0, 32, 0.38), 0 0 0 1px rgba(0, 229, 255, 0.25) !important;
    transition: box-shadow 0.2s ease, border-color 0.2s ease !important;
}
[data-testid="stForm"] [data-baseweb="input"]:focus-within {
    border-color: #00E5FF !important;
    box-shadow: 0 0 0 3px rgba(0, 229, 255, 0.35), 0 0 20px rgba(255, 43, 214, 0.38) !important;
}
[data-testid="stForm"] [data-baseweb="base-input"] {
    background: transparent !important;
}
[data-testid="stForm"] input {
    background-color: transparent !important;
    color: #1B0F3B !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    caret-color: #7E22CE !important;
    padding-left: 34px !important;
    background-repeat: no-repeat !important;
    background-position: 8px center !important;
    background-size: 18px 18px !important;
}
[data-testid="stForm"] input[type="text"] {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236d28d9' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='8' r='4'/%3E%3Cpath d='M4 20c0-4 3.6-7 8-7s8 3 8 7'/%3E%3C/svg%3E") !important;
}
[data-testid="stForm"] input[type="password"] {
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='18' height='18' viewBox='0 0 24 24' fill='none' stroke='%236d28d9' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='4' y='11' width='16' height='10' rx='2'/%3E%3Cpath d='M8 11V7a4 4 0 0 1 8 0v4'/%3E%3C/svg%3E") !important;
}
[data-testid="stForm"] input::placeholder {
    color: #8470A8 !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}
[data-testid="stForm"] input:-webkit-autofill {
    -webkit-text-fill-color: #1B0F3B !important;
    -webkit-box-shadow: 0 0 0 1000px #FFFFFF inset !important;
}
[data-testid="stForm"] [data-baseweb="input"] button {
    color: #6D28D9 !important;
    background: transparent !important;
    border: none !important;
}
[data-testid="stForm"] [data-baseweb="input"] button svg {
    fill: #6D28D9 !important;
}

/* Nút submit phát sáng hình viên thuốc */
[data-testid="stFormSubmitButton"] {
    display: flex !important;
    justify-content: center !important;
    margin-top: 10px !important;
}
[data-testid="stFormSubmitButton"] button {
    width: 80% !important;
    min-height: 44px !important;
    border-radius: 999px !important;
    border: 2px solid #00E5FF !important;
    background: linear-gradient(90deg, #A21CAF 0%, #5B21B6 48%, #0284C7 100%) !important;
    color: #FFFFFF !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    letter-spacing: 1.6px !important;
    text-transform: uppercase !important;
    box-shadow: 0 0 20px rgba(0, 229, 255, 0.45), 0 0 12px rgba(217, 70, 239, 0.45) !important;
    transition: transform 0.16s ease, box-shadow 0.2s ease !important;
}
[data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-2px) !important;
    border-color: #FFFFFF !important;
    box-shadow: 0 0 28px rgba(0, 229, 255, 0.72), 0 0 18px rgba(255, 43, 214, 0.65) !important;
}

.fin-card-footer {
    text-align: center;
    font-family: 'Nunito', sans-serif;
    font-size: 11px;
    color: #DDD6FE;
    opacity: 0.78;
    margin-top: 10px;
}

/* Nút chuyển chế độ Đăng nhập / Đăng ký dưới thẻ */
[data-testid="stButton"] {
    display: flex !important;
    justify-content: center !important;
}
[data-testid="stButton"] button {
    background: transparent !important;
    border: 1px solid rgba(56, 189, 248, 0.45) !important;
    border-radius: 999px !important;
    color: #67E8F9 !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    padding: 5px 18px !important;
    margin-top: 4px !important;
    transition: all 0.18s ease !important;
}
[data-testid="stButton"] button:hover {
    border-color: #FF2BD6 !important;
    color: #FFFFFF !important;
    background: rgba(162, 28, 175, 0.25) !important;
    box-shadow: 0 0 14px rgba(255, 43, 214, 0.35) !important;
}

/* Logo nhỏ góc dưới phải */
.fin-brand-mark {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    gap: 8px;
    margin-top: 22px;
    font-family: 'Chakra Petch', sans-serif;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 1.5px;
    color: #E2E8F0;
}
.fin-brand-plus {
    color: #00E5FF;
    font-size: 20px;
    line-height: 1;
    text-shadow: 0 0 10px rgba(0, 229, 255, 0.85);
}

/* Giữ các thông báo lỗi/cảnh báo sắc nét */
div[data-testid="stAlert"] {
    border-radius: 14px !important;
    margin-top: 8px !important;
}

@media (max-width: 900px) {
    .fin-nav-links {
        gap: 12px;
        font-size: 10.5px;
    }
    .fin-brand-mark {
        justify-content: center;
    }
    .fin-hero-tagline {
        margin-top: -28px;
    }
}
</style>
"""


def _clean_html(raw_html):
    """Xóa thụt lề đầu dòng để Streamlit luôn render HTML/SVG chuẩn."""
    return "\n".join(line.strip() for line in raw_html.strip().splitlines() if line.strip())


def _render_auth_backdrop_and_nav():
    """Vẽ dải chấm sáng rơi phía sau và thanh điều hướng chủ đề FIN-CITY 2077."""
    backdrop_html = """
    <div class="fin-dot-trails">
        <div class="fin-dot-col cyan" style="left:3%; height:44vh;"></div>
        <div class="fin-dot-col pink" style="left:8%; height:64vh; top:90px;"></div>
        <div class="fin-dot-col cyan" style="left:16%; height:26vh; top:70px;"></div>
        <div class="fin-dot-col pink" style="left:28%; height:28vh; top:68px;"></div>
        <div class="fin-dot-col cyan" style="left:39%; height:30vh; top:66px;"></div>
        <div class="fin-dot-col pink" style="left:49%; height:52vh; top:78px;"></div>
        <div class="fin-dot-col cyan" style="left:55%; height:70vh; top:84px;"></div>
        <div class="fin-dot-col pink" style="left:60%; height:42vh; top:110px;"></div>
        <div class="fin-dot-col cyan" style="left:93%; height:68vh; top:72px;"></div>
        <div class="fin-dot-col pink" style="left:97%; height:40vh; top:140px;"></div>
    </div>
    <div class="fin-auth-nav">
        <div class="fin-nav-links">
            <span class="fin-nav-brand">FIN-CITY 2077</span>
            <span>CRYPTO</span>
            <span>CHỨNG KHOÁN</span>
            <span>BẤT ĐỘNG SẢN</span>
            <span>VÀNG</span>
            <span>TIẾT KIỆM</span>
        </div>
        <div class="fin-nav-pill"><span class="fin-live-dot"></span>SERVER ONLINE</div>
    </div>
    """
    st.markdown(_clean_html(backdrop_html), unsafe_allow_html=True)


def _render_console_artwork():
    """Vẽ máy game cầm tay Cyberpunk SVG + vòm phát sáng + slogan bên trái."""
    artwork_html = """
    <div class="fin-console-stage">
        <div class="fin-console-float">
            <svg viewBox="0 0 560 320" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="FIN-CITY 2077 Console">
                <defs>
                    <linearGradient id="fcShellGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#5B0E91"/>
                        <stop offset="52%" stop-color="#350A6E"/>
                        <stop offset="100%" stop-color="#1E084B"/>
                    </linearGradient>
                    <linearGradient id="fcRimGrad" x1="0%" y1="0%" x2="100%" y2="15%">
                        <stop offset="0%" stop-color="#FF2BD6"/>
                        <stop offset="52%" stop-color="#A855F7"/>
                        <stop offset="100%" stop-color="#00E5FF"/>
                    </linearGradient>
                    <linearGradient id="fcScreenBg" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#25094E"/>
                        <stop offset="50%" stop-color="#12042E"/>
                        <stop offset="100%" stop-color="#061229"/>
                    </linearGradient>
                    <linearGradient id="fcScreenRim" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="#C026D3"/>
                        <stop offset="100%" stop-color="#00E5FF"/>
                    </linearGradient>
                    <linearGradient id="fcChartFill" x1="0%" y1="0%" x2="0%" y2="100%">
                        <stop offset="0%" stop-color="#00E5FF" stop-opacity="0.35"/>
                        <stop offset="100%" stop-color="#00E5FF" stop-opacity="0.0"/>
                    </linearGradient>
                    <linearGradient id="fcTrigL" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="#C026D3"/>
                        <stop offset="100%" stop-color="#6D28D9"/>
                    </linearGradient>
                    <linearGradient id="fcTrigR" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="#6D28D9"/>
                        <stop offset="100%" stop-color="#0891B2"/>
                    </linearGradient>
                    <filter id="fcNeonGlow" x="-15%" y="-15%" width="130%" height="130%">
                        <feDropShadow dx="0" dy="0" stdDeviation="6" flood-color="#C026D3" flood-opacity="0.55"/>
                        <feDropShadow dx="4" dy="10" stdDeviation="10" flood-color="#000000" flood-opacity="0.7"/>
                    </filter>
                </defs>
                <ellipse cx="278" cy="296" rx="198" ry="18" fill="#03000B" opacity="0.78"/>
                <g transform="translate(280,158) rotate(-8) translate(-220,-122)">
                    <rect x="42" y="-12" width="66" height="22" rx="9" fill="url(#fcTrigL)" stroke="#FF3DF0" stroke-width="1.5"/>
                    <rect x="332" y="-12" width="66" height="22" rx="9" fill="url(#fcTrigR)" stroke="#00E5FF" stroke-width="1.5"/>
                    <rect x="0" y="0" width="440" height="244" rx="28" fill="url(#fcShellGrad)" stroke="url(#fcRimGrad)" stroke-width="4" filter="url(#fcNeonGlow)"/>
                    <rect x="10" y="10" width="420" height="224" rx="21" fill="none" stroke="rgba(255,255,255,0.14)" stroke-width="1.4"/>
                    <g fill="#12042B" opacity="0.88">
                        <circle cx="30" cy="30" r="2.1"/><circle cx="39" cy="30" r="2.1"/><circle cx="48" cy="30" r="2.1"/><circle cx="57" cy="30" r="2.1"/><circle cx="66" cy="30" r="2.1"/><circle cx="75" cy="30" r="2.1"/>
                        <circle cx="30" cy="39" r="2.1"/><circle cx="39" cy="39" r="2.1"/><circle cx="48" cy="39" r="2.1"/><circle cx="57" cy="39" r="2.1"/><circle cx="66" cy="39" r="2.1"/><circle cx="75" cy="39" r="2.1"/>
                        <circle cx="30" cy="48" r="2.1"/><circle cx="39" cy="48" r="2.1"/><circle cx="48" cy="48" r="2.1"/><circle cx="57" cy="48" r="2.1"/><circle cx="66" cy="48" r="2.1"/><circle cx="75" cy="48" r="2.1"/>
                        <circle cx="365" cy="30" r="2.1"/><circle cx="374" cy="30" r="2.1"/><circle cx="383" cy="30" r="2.1"/><circle cx="392" cy="30" r="2.1"/><circle cx="401" cy="30" r="2.1"/><circle cx="410" cy="30" r="2.1"/>
                        <circle cx="365" cy="39" r="2.1"/><circle cx="374" cy="39" r="2.1"/><circle cx="383" cy="39" r="2.1"/><circle cx="392" cy="39" r="2.1"/><circle cx="401" cy="39" r="2.1"/><circle cx="410" cy="39" r="2.1"/>
                        <circle cx="365" cy="48" r="2.1"/><circle cx="374" cy="48" r="2.1"/><circle cx="383" cy="48" r="2.1"/><circle cx="392" cy="48" r="2.1"/><circle cx="401" cy="48" r="2.1"/><circle cx="410" cy="48" r="2.1"/>
                    </g>
                    <rect x="92" y="24" width="256" height="196" rx="14" fill="#070116" stroke="url(#fcScreenRim)" stroke-width="3"/>
                    <rect x="97" y="29" width="246" height="186" rx="10" fill="url(#fcScreenBg)"/>
                    <g stroke="#38BDF8" stroke-opacity="0.14" stroke-width="1">
                        <line x1="97" y1="68" x2="343" y2="68"/><line x1="97" y1="106" x2="343" y2="106"/><line x1="97" y1="144" x2="343" y2="144"/><line x1="97" y1="182" x2="343" y2="182"/>
                        <line x1="146" y1="29" x2="146" y2="215"/><line x1="195" y1="29" x2="195" y2="215"/><line x1="244" y1="29" x2="244" y2="215"/><line x1="293" y1="29" x2="293" y2="215"/>
                    </g>
                    <circle cx="114" cy="46" r="4" fill="#10B981"/>
                    <text x="124" y="50" font-family="Chakra Petch, sans-serif" font-size="11" font-weight="700" fill="#E0F2FE" letter-spacing="1.2">FIN-CITY 2077</text>
                    <text x="328" y="50" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#00E5FF">MARKET LIVE</text>
                    <path d="M 108 168 L 138 154 L 166 160 L 198 124 L 228 134 L 264 96 L 296 108 L 330 74 L 330 180 L 108 180 Z" fill="url(#fcChartFill)"/>
                    <polyline points="108,168 138,154 166,160 198,124 228,134 264,96 296,108 330,74" fill="none" stroke="#00F5D4" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
                    <circle cx="330" cy="74" r="4.5" fill="#FF2BD6" stroke="#FFFFFF" stroke-width="1.5"/>
                    <rect x="110" y="186" width="106" height="20" rx="6" fill="rgba(16,185,129,0.18)" stroke="rgba(16,185,129,0.55)" stroke-width="1"/>
                    <text x="163" y="199" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#6EE7B7">5 KÊNH ĐẦU TƯ</text>
                    <rect x="224" y="186" width="106" height="20" rx="6" fill="rgba(217,70,239,0.18)" stroke="rgba(217,70,239,0.55)" stroke-width="1"/>
                    <text x="277" y="199" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#F5D0FE">CYBER ARENA</text>
                    <polygon points="104,29 196,29 138,215 97,215" fill="#FFFFFF" opacity="0.045"/>
                    <g transform="translate(49,122)">
                        <circle cx="0" cy="0" r="33" fill="#180537" stroke="#A855F7" stroke-width="2"/>
                        <path d="M -8 -10 L 0 -25 L 8 -10 Z" fill="#3B0764" stroke="#E879F9" stroke-width="1.4"/>
                        <path d="M -8 10 L 0 25 L 8 10 Z" fill="#3B0764" stroke="#38BDF8" stroke-width="1.4"/>
                        <path d="M -10 -8 L -25 0 L -10 8 Z" fill="#3B0764" stroke="#E879F9" stroke-width="1.4"/>
                        <path d="M 10 -8 L 25 0 L 10 8 Z" fill="#3B0764" stroke="#38BDF8" stroke-width="1.4"/>
                        <circle cx="0" cy="0" r="9.5" fill="#2E1065" stroke="#00E5FF" stroke-width="1.5"/>
                    </g>
                    <rect x="29" y="182" width="38" height="9" rx="4.5" fill="#1B0642" stroke="#D946EF" stroke-width="1.3"/>
                    <rect x="29" y="199" width="38" height="9" rx="4.5" fill="#1B0642" stroke="#38BDF8" stroke-width="1.3"/>
                    <rect x="362" y="92" width="54" height="13" rx="6.5" fill="#1B0642" stroke="#00E5FF" stroke-width="1.4"/>
                    <rect x="362" y="114" width="54" height="13" rx="6.5" fill="#1B0642" stroke="#A855F7" stroke-width="1.4"/>
                    <rect x="362" y="136" width="54" height="13" rx="6.5" fill="#1B0642" stroke="#FF2BD6" stroke-width="1.4"/>
                    <circle cx="375" cy="188" r="12.5" fill="#270859" stroke="#FF2BD6" stroke-width="2"/>
                    <circle cx="406" cy="178" r="12.5" fill="#270859" stroke="#00E5FF" stroke-width="2"/>
                </g>
            </svg>
        </div>
        <div class="fin-hero-arc-wrap">
            <svg viewBox="0 0 560 92" width="100%" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <linearGradient id="fcArcStroke" x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stop-color="#FF2BD6"/>
                        <stop offset="50%" stop-color="#8B5CF6"/>
                        <stop offset="100%" stop-color="#00E5FF"/>
                    </linearGradient>
                    <linearGradient id="fcArcFill" x1="0%" y1="0%" x2="0%" y2="100%">
                        <stop offset="0%" stop-color="#6B21A8" stop-opacity="0.72"/>
                        <stop offset="100%" stop-color="#1E0542" stop-opacity="0.1"/>
                    </linearGradient>
                </defs>
                <path d="M 8 84 Q 280 -8 552 84 L 552 92 L 8 92 Z" fill="url(#fcArcFill)"/>
                <path d="M 8 84 Q 280 -8 552 84" fill="none" stroke="url(#fcArcStroke)" stroke-width="4"/>
            </svg>
            <div class="fin-hero-tagline">
                Đấu trường tài chính tương lai — nơi bản lĩnh phân bổ vốn được thử thách và bứt phá qua từng vòng thị trường.
            </div>
        </div>
    </div>
    """
    st.markdown(_clean_html(artwork_html), unsafe_allow_html=True)


def get_secret(name):
    """Lấy biến cấu hình từ Streamlit Secrets hoặc biến môi trường."""
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, "")


def _get_supabase_client():
    """Khởi tạo kết nối Supabase cho từng lượt xử lý."""
    url = str(get_secret("SUPABASE_URL")).strip().rstrip("/")
    key = str(get_secret("SUPABASE_KEY")).strip()
    if not url or not key:
        return None
    return create_client(url, key)


def _get_authed_client():
    """Khởi tạo client đã gắn phiên đăng nhập hiện tại của người chơi."""
    client = _get_supabase_client()
    access_token = st.session_state.get("sb_access_token")
    refresh_token = st.session_state.get("sb_refresh_token")
    if not client or not access_token or not refresh_token:
        return None
    try:
        session_res = client.auth.set_session(access_token, refresh_token)
        if session_res and session_res.session:
            st.session_state.sb_access_token = session_res.session.access_token
            st.session_state.sb_refresh_token = session_res.session.refresh_token
        return client
    except Exception:
        return None


def _normalize_username(raw_username):
    """Chuẩn hóa tên đăng nhập về chữ thường, bỏ khoảng trắng thừa."""
    return raw_username.strip().lower()


def _is_valid_username(username):
    """Chỉ cho phép chữ không dấu, số, dấu chấm, gạch dưới/ngang (3-24 ký tự)."""
    return bool(re.fullmatch(r"[a-z0-9._-]{3,24}", username))


def _username_to_email(username):
    """Ánh xạ tên đăng nhập sang email nội bộ để Supabase Auth quản lý mật khẩu an toàn."""
    return f"{username}@{INTERNAL_EMAIL_DOMAIN}"


def _translate_auth_error(err_text):
    """Chuyển thông báo lỗi Supabase sang tiếng Việt dễ hiểu."""
    low = err_text.lower()
    if "invalid path" in low:
        return "Sai định dạng SUPABASE_URL trong Streamlit Secrets (chỉ giữ https://<ma-du-an>.supabase.co, không thêm đuôi phía sau)."
    if "invalid login credentials" in low:
        return "Tên đăng nhập hoặc mật khẩu chưa chính xác."
    if "email not confirmed" in low:
        return "Tài khoản chưa được kích hoạt tự động. Bạn nhớ tắt mục Confirm email trong Sign In / Providers trên Supabase nhé."
    if "already registered" in low or "user already exists" in low:
        return "Tên đăng nhập này đã có người dùng rồi. Bạn chọn tên khác hoặc bấm chuyển sang Đăng nhập nhé!"
    if "invalid format" in low or "unable to validate email" in low:
        return "Tên đăng nhập chưa hợp lệ (chỉ dùng chữ không dấu, số, dấu chấm, gạch dưới/ngang, dài 3–24 ký tự)."
    if "password" in low and "6" in low:
        return "Mật khẩu cần có tối thiểu 6 ký tự."
    if "rate limit" in low or "too many" in low:
        return "Bạn thao tác hơi nhanh, đợi khoảng 30 giây rồi thử lại nhé."
    return f"Lỗi hệ thống xác thực: {err_text[:140]}"


def _save_session_and_profile(client, user, session, username="", fallback_name=""):
    """Lưu phiên đăng nhập và đồng bộ tên hiển thị từ bảng profiles."""
    resolved_username = (
        username
        or (user.user_metadata or {}).get("username", "")
        or (user.email.split("@")[0] if user.email else "")
    )
    player_name = (
        fallback_name.strip()
        or (user.user_metadata or {}).get("player_name", "")
        or resolved_username
    )

    st.session_state.sb_user = {
        "id": user.id,
        "username": resolved_username,
    }
    st.session_state.sb_access_token = session.access_token
    st.session_state.sb_refresh_token = session.refresh_token

    try:
        res = (
            client.table("profiles")
            .select("player_name, fin_coins")
            .eq("id", user.id)
            .execute()
        )
        if res.data:
            row = res.data[0]
            player_name = row.get("player_name") or player_name
            if row.get("fin_coins") is not None:
                st.session_state.fin_coins = int(row["fin_coins"])
        else:
            client.table("profiles").insert(
                {
                    "id": user.id,
                    "email": user.email,
                    "username": resolved_username,
                    "player_name": player_name,
                }
            ).execute()
    except Exception:
        pass

    st.session_state.player_name = player_name


def logout_user():
    """Đăng xuất khỏi Supabase và xóa trạng thái tài khoản trong session."""
    client = _get_authed_client()
    if client:
        try:
            client.auth.sign_out()
        except Exception:
            pass
    for key in ["sb_user", "sb_access_token", "sb_refresh_token"]:
        st.session_state.pop(key, None)


def update_player_name_in_db(new_name):
    """Cập nhật tên hiển thị người chơi trực tiếp lên bảng profiles của Supabase."""
    clean_name = new_name.strip()
    if len(clean_name) < 2:
        return False, "Tên người chơi cần có ít nhất 2 ký tự."
    user = st.session_state.get("sb_user")
    client = _get_authed_client()
    if not user or not client:
        return False, "Phiên đăng nhập hết hạn, vui lòng đăng nhập lại."
    try:
        client.table("profiles").update({"player_name": clean_name}).eq("id", user["id"]).execute()
        st.session_state.player_name = clean_name
        return True, "Đã cập nhật tên người chơi lên Supabase!"
    except Exception as e:
        return False, f"Không thể cập nhật: {str(e)[:120]}"


def render_auth_gate():
    """
    Cổng đăng nhập/đăng ký Cyberpunk bằng Tên đăng nhập + Mật khẩu.
    Trả về True nếu đã đăng nhập, False nếu cần hiện màn hình đăng nhập.
    """
    if st.session_state.get("sb_user") and st.session_state.get("sb_access_token"):
        return True

    st.markdown(AUTH_PAGE_CSS, unsafe_allow_html=True)
    _render_auth_backdrop_and_nav()

    client = _get_supabase_client()
    if client is None:
        st.error("Chưa cấu hình `SUPABASE_URL` và `SUPABASE_KEY` trong Streamlit Secrets.")
        return False

    if "fin_auth_mode" not in st.session_state:
        st.session_state.fin_auth_mode = "login"

    left_col, right_col = st.columns([1.32, 0.96], gap="large")

    with left_col:
        _render_console_artwork()

    with right_col:
        mode = st.session_state.fin_auth_mode

        if mode == "login":
            with st.form("fin_login_form"):
                st.markdown(
                    '<div class="fin-card-title">WELCOME</div>'
                    '<div class="fin-card-sub">Đăng nhập bằng tài khoản nhà đầu tư</div>',
                    unsafe_allow_html=True,
                )
                login_user = st.text_input("Tên đăng nhập", placeholder="Ví dụ: camap2077")
                login_pass = st.text_input("Mật khẩu", type="password", placeholder="Nhập mật khẩu")
                submitted_login = st.form_submit_button("LOG IN", use_container_width=True)
                st.markdown(
                    '<div class="fin-card-footer">Không cần Gmail • Dữ liệu mã hóa qua Supabase Auth</div>',
                    unsafe_allow_html=True,
                )

            if st.button("Chưa có tài khoản? Đăng ký ngay", key="btn_go_register"):
                st.session_state.fin_auth_mode = "register"
                st.rerun()

            if submitted_login:
                username = _normalize_username(login_user)
                if not username or not login_pass:
                    st.warning("Bạn nhập đầy đủ tên đăng nhập và mật khẩu nhé.")
                elif not _is_valid_username(username):
                    st.warning("Tên đăng nhập viết liền không dấu (chỉ gồm chữ, số, `.`, `_`, `-`, dài 3–24 ký tự).")
                else:
                    try:
                        res = client.auth.sign_in_with_password(
                            {"email": _username_to_email(username), "password": login_pass}
                        )
                        if res.user and res.session:
                            _save_session_and_profile(client, res.user, res.session, username=username)
                            st.rerun()
                        else:
                            st.error("Không nhận được phiên đăng nhập từ Supabase.")
                    except Exception as e:
                        st.error(_translate_auth_error(str(e)))
        else:
            with st.form("fin_register_form"):
                st.markdown(
                    '<div class="fin-card-title">TẠO TÀI KHOẢN</div>'
                    '<div class="fin-card-sub">Chỉ cần tên đăng nhập & mật khẩu</div>',
                    unsafe_allow_html=True,
                )
                reg_user = st.text_input("Tên đăng nhập", placeholder="Viết liền không dấu: camap2077")
                reg_display = st.text_input("Tên hiển thị (tùy chọn)", placeholder="Ví dụ: Cá Mập Quận 1")
                reg_pass = st.text_input("Mật khẩu", type="password", placeholder="Tối thiểu 6 ký tự")
                reg_pass_cf = st.text_input("Nhập lại mật khẩu", type="password", placeholder="Xác nhận mật khẩu")
                submitted_reg = st.form_submit_button("ĐĂNG KÝ NGAY", use_container_width=True)
                st.markdown(
                    '<div class="fin-card-footer">Sẵn sàng khởi động tại FIN-CITY 2077</div>',
                    unsafe_allow_html=True,
                )

            if st.button("Đã có tài khoản? Quay lại Đăng nhập", key="btn_go_login"):
                st.session_state.fin_auth_mode = "login"
                st.rerun()

            if submitted_reg:
                username = _normalize_username(reg_user)
                display_name = reg_display.strip() or username
                if not username or not reg_pass:
                    st.warning("Bạn vui lòng điền tên đăng nhập và mật khẩu.")
                elif not _is_valid_username(username):
                    st.warning("Tên đăng nhập viết liền không dấu (chỉ gồm chữ, số, `.`, `_`, `-`, dài 3–24 ký tự).")
                elif reg_pass != reg_pass_cf:
                    st.error("Hai lần nhập mật khẩu chưa khớp nhau.")
                elif len(reg_pass) < 6:
                    st.warning("Mật khẩu cần tối thiểu 6 ký tự.")
                else:
                    try:
                        res = client.auth.sign_up(
                            {
                                "email": _username_to_email(username),
                                "password": reg_pass,
                                "options": {
                                    "data": {
                                        "username": username,
                                        "player_name": display_name,
                                    }
                                },
                            }
                        )
                        if res.user and res.session:
                            _save_session_and_profile(
                                client,
                                res.user,
                                res.session,
                                username=username,
                                fallback_name=display_name,
                            )
                            st.success("Tạo tài khoản thành công! Đang đưa bạn vào thành phố...")
                            st.rerun()
                        elif res.user:
                            st.warning("Đã tạo tài khoản nhưng Supabase đang bật Confirm email — bạn vào Sign In / Providers tắt mục đó nhé.")
                        else:
                            st.error("Không thể tạo tài khoản, vui lòng thử lại.")
                    except Exception as e:
                        st.error(_translate_auth_error(str(e)))

        st.markdown(
            '<div class="fin-brand-mark"><span class="fin-brand-plus">✚</span><span>FIN-CITY 2077</span></div>',
            unsafe_allow_html=True,
        )

    return False


def render_user_bar():
    """Thanh tài khoản gọn gàng hiển thị tên người chơi, @username, đổi tên và nút Đăng xuất."""
    user = st.session_state.get("sb_user")
    if not user:
        return

    safe_name = html.escape(str(st.session_state.get("player_name", "Nhà Đầu Tư")))
    safe_username = html.escape(str(user.get("username", "")))

    c_info, c_edit, c_out = st.columns([3.5, 1.4, 0.9])
    with c_info:
        bar_html = f"""
        <div style="background:#0B1222; border:1px solid rgba(56,189,248,0.35); border-radius:10px;
                    padding:7px 12px; font-size:12.5px; color:#E2E8F0;">
            👤 <b style="color:#38BDF8;">{safe_name}</b>
            <span style="color:#64748B;"> • @{safe_username}</span>
        </div>
        """
        st.markdown(_clean_html(bar_html), unsafe_allow_html=True)
    with c_edit:
        with st.popover("Đổi tên", use_container_width=True):
            new_name = st.text_input("Tên hiển thị mới", value=st.session_state.get("player_name", ""))
            if st.button("Lưu lên DB", type="primary", use_container_width=True, key="btn_save_pname"):
                ok, msg = update_player_name_in_db(new_name)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
    with c_out:
        if st.button("Thoát", use_container_width=True, key="btn_sb_logout"):
            logout_user()
            st.rerun()
