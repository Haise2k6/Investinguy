import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
import random
import base64
import json
from pathlib import Path

# --- CẤU HÌNH TRANG ---
st.set_page_config(
    page_title="FIN-CITY 2077 | 3D Cyberpunk Edition",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CSS GLASSMORPHISM, CYBER-HUD BUTTONS & RESPONSIVE MOBILE ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600;800&family=Nunito:wght@600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
    background-color: #050811;
    color: #F8FAFC;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    background: transparent !important;
}

header[data-testid="stHeader"] {
    background: transparent !important;
    height: 2.2rem !important;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 2;
    padding-top: 0.6rem !important;
    padding-bottom: 2rem !important;
}

div[data-testid="stMetric"] {
    background: rgba(11, 17, 32, 0.85) !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1.5px solid rgba(56, 189, 248, 0.38);
    border-radius: 16px;
    padding: 11px 14px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.48);
}
div[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 800 !important;
    color: #38BDF8 !important;
    font-size: 1.22rem !important;
}
div[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(9, 14, 28, 0.86) !important;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1.5px solid rgba(56, 189, 248, 0.3) !important;
    border-radius: 18px !important;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.52);
}

/* ==========================================================================
   HỆ THỐNG NÚT BẤM 3D CYBER-HUD & ARCADE NEON
   ========================================================================== */
@keyframes cyberShimmer {
    0% { left: -120%; }
    35% { left: 140%; }
    100% { left: 140%; }
}

.stButton > button {
    position: relative !important;
    overflow: hidden !important;
    border-radius: 14px !important;
    font-family: 'Nunito', sans-serif !important;
    font-weight: 800 !important;
    font-size: 14px !important;
    letter-spacing: 0.3px !important;
    min-height: 44px !important;
    padding: 8px 12px !important;
    color: #F0F9FF !important;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.55) !important;
    background: linear-gradient(180deg, rgba(14, 116, 144, 0.82) 0%, rgba(15, 23, 42, 0.96) 100%) !important;
    border: 1.5px solid #38BDF8 !important;
    box-shadow:
        0 4px 0 #0369A1,
        0 7px 18px rgba(56, 189, 248, 0.30),
        inset 0 1px 0 rgba(186, 230, 253, 0.50) !important;
    transition: transform 0.14s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.16s ease, background 0.16s ease, border-color 0.16s ease !important;
    margin-bottom: 4px !important;
}

.stButton > button:hover:not(:disabled) {
    transform: translateY(-2px) !important;
    color: #FFFFFF !important;
    background: linear-gradient(180deg, rgba(2, 132, 199, 0.94) 0%, rgba(30, 41, 59, 0.98) 100%) !important;
    border-color: #7DD3FC !important;
    box-shadow:
        0 6px 0 #0284C7,
        0 0 24px rgba(56, 189, 248, 0.60),
        inset 0 1px 0 rgba(255, 255, 255, 0.70) !important;
}

.stButton > button:active:not(:disabled) {
    transform: translateY(3px) !important;
    box-shadow:
        0 1px 0 #0369A1,
        0 3px 8px rgba(56, 189, 248, 0.35),
        inset 0 1px 0 rgba(186, 230, 253, 0.35) !important;
}

.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {
    background: linear-gradient(180deg, #FBBF24 0%, #F59E0B 46%, #EA580C 100%) !important;
    color: #FFFFFF !important;
    font-weight: 900 !important;
    text-shadow: 0 1.5px 2px rgba(124, 45, 18, 0.75) !important;
    border: 1.5px solid #FDE68A !important;
    box-shadow:
        0 4px 0 #9A3412,
        0 8px 22px rgba(245, 158, 11, 0.48),
        inset 0 1.5px 0 rgba(255, 255, 255, 0.72) !important;
}

.stButton > button[kind="primary"]::after,
.stButton > button[data-testid="baseButton-primary"]::after {
    content: "";
    position: absolute;
    top: 0;
    left: -120%;
    width: 65%;
    height: 100%;
    background: linear-gradient(
        115deg,
        rgba(255, 255, 255, 0) 0%,
        rgba(255, 255, 255, 0.42) 50%,
        rgba(255, 255, 255, 0) 100%
    );
    transform: skewX(-22deg);
    animation: cyberShimmer 3.6s infinite ease-in-out;
    pointer-events: none;
}

.stButton > button[kind="primary"]:hover:not(:disabled),
.stButton > button[data-testid="baseButton-primary"]:hover:not(:disabled) {
    transform: translateY(-2px) !important;
    background: linear-gradient(180deg, #FDE047 0%, #F59E0B 50%, #F97316 100%) !important;
    border-color: #FEF9C3 !important;
    box-shadow:
        0 6px 0 #9A3412,
        0 0 28px rgba(251, 191, 36, 0.78),
        inset 0 1.5px 0 rgba(255, 255, 255, 0.85) !important;
}

.stButton > button[kind="primary"]:active:not(:disabled),
.stButton > button[data-testid="baseButton-primary"]:active:not(:disabled) {
    transform: translateY(3px) !important;
    box-shadow:
        0 1px 0 #9A3412,
        0 3px 10px rgba(245, 158, 11, 0.45) !important;
}

.stButton > button:disabled {
    background: rgba(15, 23, 42, 0.72) !important;
    color: #94A3B8 !important;
    text-shadow: none !important;
    border: 1.5px dashed rgba(148, 163, 184, 0.45) !important;
    box-shadow: none !important;
    opacity: 0.85 !important;
    cursor: not-allowed !important;
}
.stButton > button:disabled::after {
    display: none !important;
}

div[data-testid="stTextInput"] input {
    background: rgba(15, 23, 42, 0.94) !important;
    color: #F8FAFC !important;
    border: 2px solid #38BDF8 !important;
    border-radius: 14px !important;
    font-size: 15.5px !important;
    font-weight: 800 !important;
    padding: 10px 14px !important;
    text-align: center;
    box-shadow: 0 0 16px rgba(56, 189, 248, 0.22) !important;
}

.top-status-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    background: rgba(11, 17, 32, 0.88);
    backdrop-filter: blur(12px);
    border: 1.5px solid rgba(56, 189, 248, 0.38);
    border-radius: 14px;
    padding: 8px 14px;
    margin-bottom: 8px;
    font-size: 13.5px;
    flex-wrap: wrap;
}
.seed-badge {
    font-family: 'JetBrains Mono', monospace;
    background: rgba(30, 27, 75, 0.9);
    border: 1px solid #A855F7;
    color: #E9D5FF;
    padding: 2px 9px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 800;
}
.coin-pill {
    background: rgba(120, 53, 15, 0.88);
    border: 1.5px solid #F59E0B;
    color: #FDE047;
    font-weight: 800;
    padding: 3px 11px;
    border-radius: 999px;
    font-size: 13px;
    box-shadow: 0 0 12px rgba(245, 158, 11, 0.3);
}

.news-banner {
    background: rgba(14, 24, 48, 0.90);
    backdrop-filter: blur(12px);
    border: 1.5px solid #38BDF8;
    border-radius: 15px;
    padding: 12px 15px;
    margin: 8px 0 8px 0;
    font-size: 14.5px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.38);
}

.rumor-banner {
    background: rgba(35, 17, 56, 0.90);
    backdrop-filter: blur(12px);
    border: 1.5px dashed #C084FC;
    border-radius: 14px;
    padding: 10px 14px;
    margin: 0 0 12px 0;
    font-size: 14px;
    color: #F3E8FF;
}

.intel-banner {
    background: rgba(49, 16, 66, 0.94);
    backdrop-filter: blur(12px);
    border: 1.5px solid #F472B6;
    border-radius: 14px;
    padding: 11px 14px;
    margin-bottom: 12px;
    color: #FCE7F3;
    font-size: 14px;
}

.fomo-card {
    background: linear-gradient(135deg, rgba(69, 10, 10, 0.94) 0%, rgba(49, 16, 66, 0.94) 100%);
    border: 2px solid #FB7185;
    border-radius: 20px;
    padding: 18px;
    margin: 8px 0 14px 0;
    box-shadow: 0 0 32px rgba(244, 63, 94, 0.42);
}

.archetype-box {
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.94) 0%, rgba(30, 27, 75, 0.94) 100%);
    border: 2px solid #A855F7;
    border-radius: 18px;
    padding: 16px;
    margin: 8px 0;
}

.lose-banner {
    background: rgba(69, 10, 10, 0.92);
    backdrop-filter: blur(12px);
    border: 2px solid #F87171;
    border-radius: 20px;
    padding: 18px;
    text-align: center;
    margin: 10px 0;
    box-shadow: 0 10px 30px rgba(239, 68, 68, 0.35);
}

.win-banner {
    background: rgba(6, 78, 59, 0.92);
    backdrop-filter: blur(12px);
    border: 2px solid #FBBF24;
    border-radius: 20px;
    padding: 18px;
    text-align: center;
    margin: 10px 0;
    box-shadow: 0 10px 35px rgba(251, 191, 36, 0.35);
}

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
        padding-top: 0.35rem !important;
    }
    h3 {
        font-size: 1.18rem !important;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.10rem !important;
    }
    .stButton > button {
        font-size: 13px !important;
        padding: 7px 8px !important;
    }
}
</style>
""", unsafe_allow_html=True)

# --- HÀM FORMAT TIỀN TỆ ---
def fmt_vnd(val):
    return f"{val:,.0f} đ"

def fmt_tr(val):
    return f"{val / 1_000_000:,.2f} triệu"

def trigger_sfx(event_name):
    st.session_state.sfx_counter += 1
    st.session_state.sfx_event = f"{event_name}_{st.session_state.sfx_counter}"

def normalize_seed_code(raw_code):
    cleaned = "".join(ch for ch in (raw_code or "").upper().strip() if ch.isalnum() or ch == "-")
    if not cleaned:
        return f"FIN-{random.randint(1000, 9999)}"
    if not cleaned.startswith("FIN-"):
        cleaned = f"FIN-{cleaned}"
    return cleaned[:14]

# --- BỘ TỔNG HỢP ÂM THANH CYBERPUNK TÍCH HỢP ---
def render_cyber_sound_engine(sound_enabled=True, sfx_event=None):
    payload = json.dumps({
        "enabled": bool(sound_enabled),
        "event": sfx_event or ""
    })

    template = """
    <!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"></head>
    <body>
    <script>
        try {
            if (window.frameElement) {
                window.frameElement.style.cssText =
                    "position: fixed; width: 0; height: 0; border: none; pointer-events: none; opacity: 0;";
            }
        } catch (e) {}

        const CFG = __PAYLOAD__;
        const host = (() => {
            try { return window.parent || window; } catch (e) { return window; }
        })();

        host.__finSoundEnabled = CFG.enabled;

        function getAudioCtx() {
            const AC = host.AudioContext || host.webkitAudioContext || window.AudioContext || window.webkitAudioContext;
            if (!AC) return null;
            if (!host.__finAudioCtx) {
                host.__finAudioCtx = new AC();
            }
            if (host.__finAudioCtx.state === "suspended") {
                host.__finAudioCtx.resume().catch(() => {});
            }
            return host.__finAudioCtx;
        }

        function playTone(ctx, freqStart, freqEnd, duration, type = "sine", gainVal = 0.08, delay = 0) {
            const now = ctx.currentTime + delay;
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freqStart, now);
            if (freqEnd !== freqStart) {
                osc.frequency.exponentialRampToValueAtTime(Math.max(20, freqEnd), now + duration);
            }
            gain.gain.setValueAtTime(0.0001, now);
            gain.gain.linearRampToValueAtTime(gainVal, now + 0.012);
            gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);

            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now);
            osc.stop(now + duration + 0.02);
        }

        function playSfx(name) {
            if (!host.__finSoundEnabled) return;
            const ctx = getAudioCtx();
            if (!ctx) return;

            if (name === "click") {
                playTone(ctx, 760, 1180, 0.055, "sine", 0.065, 0);
            } else if (name === "primary_click") {
                playTone(ctx, 523.25, 783.99, 0.09, "triangle", 0.09, 0);
            } else if (name === "confirm") {
                playTone(ctx, 523.25, 523.25, 0.09, "triangle", 0.08, 0.00);
                playTone(ctx, 659.25, 659.25, 0.09, "triangle", 0.08, 0.07);
                playTone(ctx, 783.99, 1046.5, 0.16, "sine", 0.09, 0.14);
            } else if (name === "coin") {
                playTone(ctx, 987.77, 987.77, 0.08, "sine", 0.085, 0.00);
                playTone(ctx, 1318.51, 1318.51, 0.22, "sine", 0.095, 0.075);
            } else if (name === "card") {
                playTone(ctx, 360, 920, 0.18, "sawtooth", 0.055, 0.00);
                playTone(ctx, 880, 1320, 0.16, "sine", 0.08, 0.10);
            } else if (name === "siren") {
                playTone(ctx, 680, 920, 0.16, "sawtooth", 0.07, 0.00);
                playTone(ctx, 920, 620, 0.18, "sawtooth", 0.07, 0.16);
                playTone(ctx, 680, 980, 0.20, "sawtooth", 0.075, 0.34);
            } else if (name === "win") {
                playTone(ctx, 523.25, 523.25, 0.10, "triangle", 0.09, 0.00);
                playTone(ctx, 659.25, 659.25, 0.10, "triangle", 0.09, 0.09);
                playTone(ctx, 783.99, 783.99, 0.10, "triangle", 0.09, 0.18);
                playTone(ctx, 1046.5, 1046.5, 0.28, "sine", 0.11, 0.27);
            } else if (name === "lose") {
                playTone(ctx, 349.23, 311.13, 0.16, "sawtooth", 0.065, 0.00);
                playTone(ctx, 293.66, 220.00, 0.28, "triangle", 0.08, 0.15);
            } else if (name === "victory") {
                const notes = [523.25, 659.25, 783.99, 1046.5, 783.99, 1046.5];
                const times = [0.00, 0.10, 0.20, 0.30, 0.44, 0.56];
                notes.forEach((n, idx) => {
                    playTone(ctx, n, n, idx === 5 ? 0.36 : 0.11, "triangle", 0.10, times[idx]);
                });
            } else if (name === "gameover") {
                playTone(ctx, 329.63, 293.66, 0.18, "sawtooth", 0.06, 0.00);
                playTone(ctx, 261.63, 220.00, 0.20, "sawtooth", 0.06, 0.18);
                playTone(ctx, 196.00, 146.83, 0.38, "triangle", 0.08, 0.36);
            }
        }

        try {
            const pDoc = host.document;
            if (pDoc && !host.__finClickBound) {
                host.__finClickBound = true;
                pDoc.addEventListener("pointerdown", (e) => {
                    getAudioCtx();
                    if (!host.__finSoundEnabled) return;
                    const btn = e.target.closest("button");
                    if (btn && !btn.disabled) {
                        const isPrimary = btn.getAttribute("kind") === "primary" ||
                            btn.getAttribute("data-testid") === "baseButton-primary";
                        playSfx(isPrimary ? "primary_click" : "click");
                    }
                }, true);
            }
        } catch (e) {}

        if (CFG.enabled && CFG.event && host.__finLastSfx !== CFG.event) {
            host.__finLastSfx = CFG.event;
            const baseName = CFG.event.split("_")[0];
            setTimeout(() => playSfx(baseName), 40);
        }
    </script>
    </body>
    </html>
    """
    html_code = template.replace("__PAYLOAD__", payload)
    components.html(html_code, height=0)

# --- DỮ LIỆU PHỤ KIỆN CỬA HÀNG CHO MÈO FIN ---
SHOP_ACCESSORIES = [
    {
        "id": "tophat",
        "name": "🎩 Mũ Chóp Phố Wall",
        "price": 15,
        "slot": "head",
        "desc": "Biểu tượng của giới tài phiệt cổ điển, tăng thần thái tự tin cho Mèo Fin."
    },
    {
        "id": "vr_visor",
        "name": "🥽 Kính Cyber-VR Neon",
        "price": 35,
        "slot": "eyes",
        "desc": "Kính thực tế ảo quét biểu đồ nến 24/7 đậm chất đô thị 2077."
    },
    {
        "id": "briefcase",
        "name": "💼 Cặp Táp Quỹ Đầu Tư",
        "price": 45,
        "slot": "hand",
        "desc": "Chiếc cặp chứa đầy hợp đồng triệu đô và bí kíp phân bổ vốn."
    },
    {
        "id": "crown",
        "name": "👑 Vương Miện Cá Mập",
        "price": 60,
        "slot": "head",
        "desc": "Vương miện vàng ròng chỉ dành cho những nhà đầu tư bản lĩnh nhất."
    },
    {
        "id": "jetpack",
        "name": "🚀 Tên Lửa Phản Lực",
        "price": 80,
        "slot": "back",
        "desc": "Động cơ đẩy neon giúp tài khoản và Mèo Fin bay thẳng lên mặt trăng!"
    }
]

# --- BẢNG XẾP HẠNG CÁ MẬP DÙNG CHUNG QUA CACHE ---
@st.cache_resource
def get_global_leaderboard():
    return [
        {"name": "Warren Mèofett", "archetype": "🛡️ Hệ Pháo Đài Phòng Thủ", "diff": "🟡 Trung bình", "profit": 58_500_000, "roi": 58.5},
        {"name": "Sói Già Phố Fin", "archetype": "🦈 Hệ Chiến Thần All-In", "diff": "🔴 Khó", "profit": 94_000_000, "roi": 94.0},
        {"name": "Nữ Hoàng Trái Phiếu", "archetype": "⚖️ Hệ Kiến Trúc Sư Cân Bằng", "diff": "🟢 Dễ", "profit": 34_200_000, "roi": 34.2},
        {"name": "Elon Meowsk", "archetype": "🚀 Hệ Thợ Săn Kỳ Lân", "diff": "🎓 Sinh Viên", "profit": 13_200_000, "roi": 88.0},
        {"name": "Cá Mập Quận 1", "archetype": "🏄 Hệ Thánh Lướt Sóng", "diff": "💳 Trả Nợ", "profit": 45_600_000, "roi": 76.0},
    ]

def record_to_leaderboard(player_name, archetype_title, diff_name, profit, roi_pct):
    board = get_global_leaderboard()
    short_diff = diff_name.split("•")[0].strip()
    existing = next((x for x in board if x["name"].lower() == player_name.lower() and x["diff"] == short_diff), None)
    if existing:
        if roi_pct > existing["roi"]:
            existing["profit"] = profit
            existing["roi"] = round(roi_pct, 1)
            existing["archetype"] = archetype_title
    else:
        board.append({
            "name": player_name,
            "archetype": archetype_title,
            "diff": short_diff,
            "profit": profit,
            "roi": round(roi_pct, 1)
        })
    board.sort(key=lambda x: x["roi"], reverse=True)
    del board[12:]

# --- HÀM PHÂN TÍCH "HỆ ĐẦU TƯ" DỰA TRÊN LỊCH SỬ PHÂN BỔ ---
def analyze_investment_archetype(alloc_history):
    if not alloc_history:
        return {
            "title": "⚖️ Hệ Kiến Trúc Sư Cân Bằng",
            "tagline": "Công thủ toàn diện, giữ nhịp độ ổn định qua từng biến động.",
            "strength": "Kiểm soát tâm lý tốt, không để danh mục rơi vào trạng thái quá cực đoan.",
            "advice": "Có thể tận dụng thẻ Đòn Bẩy x1.5 ở những vòng có tin vĩ mô thuận lợi để bứt phá nhanh hơn."
        }

    n = len(alloc_history)
    avg_safe = sum(r["bonds"] + r["gold"] for r in alloc_history) / n
    avg_risky = sum(r["tech"] + r["crypto"] for r in alloc_history) / n
    avg_tech_stocks = sum(r["tech"] + r["stocks"] for r in alloc_history) / n
    max_single = max(max(r.values()) for r in alloc_history)

    if n > 1:
        shifts = []
        for i in range(1, n):
            diff_sum = sum(abs(alloc_history[i][k] - alloc_history[i - 1][k]) for k in alloc_history[i]) / 2.0
            shifts.append(diff_sum)
        avg_shift = sum(shifts) / len(shifts)
    else:
        avg_shift = 0.0

    if max_single >= 65 or avg_risky >= 55:
        return {
            "title": "🦈 Hệ Chiến Thần All-In",
            "tagline": "Tim thép gan vàng — dám đặt cược lớn vào cơ hội bứt phá!",
            "strength": "Khả năng nhân tài khoản cực nhanh khi bắt đúng sóng Crypto và Startup.",
            "advice": "Luôn thủ sẵn Thẻ Bảo Hiểm Vốn để tránh cú sập bất ngờ làm bay thành quả."
        }
    elif avg_safe >= 65:
        return {
            "title": "🛡️ Hệ Pháo Đài Phòng Thủ",
            "tagline": "Ưu tiên bảo toàn từng đồng vốn — vững vàng trước mọi cơn bão!",
            "strength": "Hầu như không bao giờ bị chia tài khoản, tăng trưởng đều đặn và chắc chắn.",
            "advice": "Ở các mức độ Khó hoặc Kịch Bản Nợ Nần, hãy mạnh dạn trích 25–35% sang VN30 hoặc Tech để kịp chạm mốc."
        }
    elif avg_shift >= 32:
        return {
            "title": "🏄 Hệ Thánh Lướt Sóng Tin Tức",
            "tagline": "Phản xạ cực nhạy bén theo từng bản tin vĩ mô và lọc nhiễu tin đồn!",
            "strength": "Linh hoạt đảo chiều danh mục giữa tài sản trú ẩn và tăng trưởng đúng thời điểm.",
            "advice": "Kết hợp cùng Thẻ Tin Tình Báo sẽ biến bạn thành tay lướt sóng bất khả chiến bại."
        }
    elif avg_tech_stocks >= 55:
        return {
            "title": "🚀 Hệ Thợ Săn Kỳ Lân Công Nghệ",
            "tagline": "Đặt niềm tin vào sức mạnh tăng trưởng của doanh nghiệp và công nghệ!",
            "strength": "Tỷ suất sinh lời cao hơn nhóm phòng thủ nhưng vẫn kiểm soát rủi ro tốt hơn Crypto.",
            "advice": "Chú ý những vòng có tin lạm phát tăng nóng để tạm trú ẩn bớt sang Vàng SJC."
        }
    else:
        return {
            "title": "⚖️ Hệ Kiến Trúc Sư Cân Bằng",
            "tagline": "Phân bổ chuẩn mực giữa An Toàn, Tăng Trưởng và Bứt Phá!",
            "strength": "Danh mục đa dạng hóa tối ưu giúp giảm thiểu rủi ro hệ thống.",
            "advice": "Bạn có tố chất của một nhà quản lý quỹ chuyên nghiệp — hãy thử thách bạn bè bằng Mã Trận Đấu!"
        }

# --- ĐỌC TOÀN BỘ BỘ BIỂU CẢM MÈO FIN TỪ THƯ MỤC ASSETS ---
def load_all_npc_sprites():
    assets_dir = Path(__file__).parent / "assets"
    mood_keys = ["npc_hi", "npc_cheer", "npc_sad", "npc_rich"]
    sprites = {}
    for key in mood_keys:
        for ext in [".png", ".PNG", ".jpg", ".jpeg", ".webp"]:
            img_path = assets_dir / f"{key}{ext}"
            if img_path.exists():
                mime = "image/jpeg" if ext.lower() in [".jpg", ".jpeg"] else "image/png"
                b64 = base64.b64encode(img_path.read_bytes()).decode()
                sprites[key] = f"data:{mime};base64,{b64}"
                break
        if key not in sprites:
            sprites[key] = ""
    if not sprites["npc_sad"]:
        for ext in [".png", ".PNG", ".jpg", ".jpeg"]:
            fallback = assets_dir / f"npc_warn{ext}"
            if fallback.exists():
                b64 = base64.b64encode(fallback.read_bytes()).decode()
                sprites["npc_sad"] = f"data:image/png;base64,{b64}"
                break
    return sprites

# --- COMPONENT 1: NỀN ĐÔ THỊ CYBERPUNK 3D BIẾN HÌNH THEO KHẨU VỊ RỦI RO ---
def render_fullscreen_cyberpunk_city(mood_state="neutral", growth_ratio=1.0, risk_appetite="balanced"):
    payload = json.dumps({
        "mood": mood_state,
        "growth": max(0.7, min(2.2, float(growth_ratio))),
        "risk": risk_appetite
    })

    template = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        html, body {
            width: 100%;
            height: 100%;
            overflow: hidden;
            background: #050811;
        }
        canvas {
            display: block;
            width: 100vw;
            height: 100vh;
        }
    </style>
    </head>
    <body>
    <canvas id="bg-canvas"></canvas>
    <script>
        try {
            if (window.frameElement) {
                window.frameElement.style.cssText =
                    "position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; border: none;";
            }
        } catch (e) {}

        const DATA = __PAYLOAD__;
        const isMobile = window.innerWidth < 680;
        const isBear = (DATA.mood === "bear" || DATA.mood === "lose");
        const isBull = (DATA.mood === "bull" || DATA.mood === "win");
        const isSafeRisk = (DATA.risk === "safe");
        const isHighRisk = (DATA.risk === "risky");

        const canvas = document.getElementById("bg-canvas");
        const scene = new THREE.Scene();

        let skyHex = 0x060b19;
        if (isBear) skyHex = 0x16060b;
        else if (isBull) skyHex = 0x06161d;
        else if (isSafeRisk) skyHex = 0x120e06;
        else if (isHighRisk) skyHex = 0x11061c;

        scene.background = new THREE.Color(skyHex);
        scene.fog = new THREE.FogExp2(skyHex, isHighRisk ? 0.015 : 0.018);

        const camera = new THREE.PerspectiveCamera(isMobile ? 60 : 52, window.innerWidth / window.innerHeight, 0.1, 180);
        camera.position.set(0, 11, 28);
        camera.lookAt(0, 6, -15);

        const renderer = new THREE.WebGLRenderer({ canvas, antialias: !isMobile });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, isMobile ? 1.5 : 2));

        const ambient = new THREE.AmbientLight(0xffffff, 0.45);
        scene.add(ambient);

        const c1 = isBear ? 0xf43f5e : (isSafeRisk ? 0xfbbf24 : (isHighRisk ? 0xd946ef : 0x00f5d4));
        const c2 = isBull ? 0xfbbf24 : (isSafeRisk ? 0xf59e0b : (isHighRisk ? 0x00f5d4 : 0xd946ef));

        const neonCyan = new THREE.PointLight(c1, isHighRisk ? 3.1 : 2.5, 95);
        neonCyan.position.set(-14, 18, 10);
        scene.add(neonCyan);

        const neonMagenta = new THREE.PointLight(c2, isHighRisk ? 3.0 : 2.4, 95);
        neonMagenta.position.set(16, 20, -10);
        scene.add(neonMagenta);

        const gridMain = isBear ? 0xe11d48 : (isSafeRisk ? 0xd97706 : (isHighRisk ? 0xc026d3 : 0x0284c7));
        const gridHelper = new THREE.GridHelper(140, isMobile ? 45 : 70, gridMain, 0x111c33);
        scene.add(gridHelper);

        const roadGeo = new THREE.PlaneGeometry(10, 140);
        const roadMat = new THREE.MeshBasicMaterial({
            color: isBear ? 0x2a0811 : (isSafeRisk ? 0x1f1608 : 0x091326),
            side: THREE.DoubleSide
        });
        const road = new THREE.Mesh(roadGeo, roadMat);
        road.rotation.x = -Math.PI / 2;
        road.position.y = 0.02;
        scene.add(road);

        const cityGroup = new THREE.Group();
        scene.add(cityGroup);

        let palette = [0x38bdf8, 0xa855f7, 0x00f5d4, 0xf43f5e];
        if (isBear) palette = [0xf43f5e, 0xfb923c, 0x991b1b];
        else if (isSafeRisk) palette = [0xfbbf24, 0xf59e0b, 0xfde047, 0x34d399];
        else if (isHighRisk) palette = [0xe879f9, 0x00f5d4, 0xf43f5e, 0x38bdf8];
        else if (isBull) palette = [0xfbbf24, 0x34d399, 0x38bdf8];

        const buildingTotal = isMobile ? 40 : 64;
        for (let i = 0; i < buildingTotal; i++) {
            const side = (i % 2 === 0) ? -1 : 1;
            const laneOffset = 8.5 + (i % 4) * 5.2 + Math.random() * 2.2;
            const bx = side * laneOffset;
            const bz = 22 - Math.floor(i / 2) * 4.5;

            const bw = (isSafeRisk ? 2.6 : 2.1) + (i % 3) * 0.85;
            const bd = (isSafeRisk ? 2.6 : 2.1) + ((i + 1) % 3) * 0.85;
            const bh = (5 + ((i * 13) % 16)) * DATA.growth;

            const bGeo = new THREE.BoxGeometry(bw, bh, bd);
            const bMat = new THREE.MeshStandardMaterial({
                color: isSafeRisk ? 0x141008 : 0x090f1e,
                roughness: 0.35,
                metalness: 0.78
            });
            const building = new THREE.Mesh(bGeo, bMat);
            building.position.set(bx, bh / 2, bz);

            const accentColor = palette[i % palette.length];
            const edges = new THREE.EdgesGeometry(bGeo);
            const lineMat = new THREE.LineBasicMaterial({
                color: accentColor,
                transparent: true,
                opacity: isHighRisk ? 0.85 : 0.65
            });
            building.add(new THREE.LineSegments(edges, lineMat));

            if (bh > 8) {
                const stripGeo = new THREE.BoxGeometry(bw * 1.02, 0.25, bd * 1.02);
                const stripMat = new THREE.MeshBasicMaterial({ color: accentColor });
                const strip = new THREE.Mesh(stripGeo, stripMat);
                strip.position.y = bh * 0.28;
                building.add(strip);
            }

            cityGroup.add(building);
        }

        const flyers = [];
        const flyerCount = isHighRisk ? (isMobile ? 16 : 28) : (isSafeRisk ? 6 : (isMobile ? 10 : 16));
        const flyerSpeedMult = isHighRisk ? 2.1 : (isSafeRisk ? 0.55 : 1.0);

        for (let i = 0; i < flyerCount; i++) {
            const fGeo = isHighRisk ? new THREE.BoxGeometry(0.45, 0.22, 3.6) : new THREE.BoxGeometry(0.35, 0.16, 2.4);
            const fColor = palette[i % palette.length];
            const fMat = new THREE.MeshBasicMaterial({ color: fColor });
            const flyer = new THREE.Mesh(fGeo, fMat);

            const dir = (i % 2 === 0) ? 1 : -1;
            flyer.position.set(
                (Math.random() - 0.5) * 28,
                3 + Math.random() * 16,
                (Math.random() - 0.5) * 90
            );
            flyers.push({ mesh: flyer, speed: (0.28 + Math.random() * 0.35) * flyerSpeedMult * dir });
            scene.add(flyer);
        }

        const partCount = isMobile ? 160 : 320;
        const partGeo = new THREE.BufferGeometry();
        const pos = new Float32Array(partCount * 3);
        for (let i = 0; i < partCount * 3; i += 3) {
            pos[i] = (Math.random() - 0.5) * 60;
            pos[i + 1] = Math.random() * 28;
            pos[i + 2] = (Math.random() - 0.5) * 75;
        }
        partGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
        const partMat = new THREE.PointsMaterial({
            color: isBear ? 0xf87171 : (isSafeRisk ? 0xfbbf24 : (isHighRisk ? 0xe879f9 : 0x38bdf8)),
            size: isHighRisk ? 0.28 : 0.20,
            transparent: true,
            opacity: 0.85
        });
        const particles = new THREE.Points(partGeo, partMat);
        scene.add(particles);

        let targetMouseX = 0, targetMouseY = 0;
        const handleMove = (e) => {
            const w = window.parent ? window.parent.innerWidth : window.innerWidth;
            const h = window.parent ? window.parent.innerHeight : window.innerHeight;
            targetMouseX = (e.clientX / w - 0.5) * 2;
            targetMouseY = (e.clientY / h - 0.5) * 2;
        };
        try {
            window.parent.addEventListener("mousemove", handleMove);
        } catch (e) {
            window.addEventListener("mousemove", handleMove);
        }

        window.addEventListener("resize", () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });

        let clock = 0;
        function animate() {
            requestAnimationFrame(animate);
            clock += isHighRisk ? 0.022 : 0.01;

            if (isHighRisk) {
                neonCyan.intensity = 2.6 + Math.sin(clock * 4) * 0.9;
                neonMagenta.intensity = 2.6 + Math.cos(clock * 4) * 0.9;
            }

            const camTargetX = targetMouseX * 4.2 + Math.sin(clock * 0.6) * (isHighRisk ? 1.8 : 1.1);
            const camTargetY = 11 - targetMouseY * 2.5;
            camera.position.x += (camTargetX - camera.position.x) * 0.04;
            camera.position.y += (camTargetY - camera.position.y) * 0.04;
            camera.lookAt(0, 6.5, -18);

            flyers.forEach(f => {
                f.mesh.position.z += f.speed;
                if (f.mesh.position.z > 35) f.mesh.position.z = -65;
                if (f.mesh.position.z < -65) f.mesh.position.z = 35;
            });

            const arr = particles.geometry.attributes.position.array;
            const pSpeed = isHighRisk ? 0.11 : (isSafeRisk ? 0.025 : 0.05);
            for (let i = 1; i < arr.length; i += 3) {
                if (isBear) {
                    arr[i] -= 0.14;
                    if (arr[i] < 0) arr[i] = 28;
                } else {
                    arr[i] += pSpeed;
                    if (arr[i] > 28) arr[i] = 0;
                }
            }
            particles.geometry.attributes.position.needsUpdate = true;

            renderer.render(scene, camera);
        }
        animate();
    </script>
    </body>
    </html>
    """
    html_code = template.replace("__PAYLOAD__", payload)
    components.html(html_code, height=0)

# --- COMPONENT 2: MÈO FIN RESPONSIVE + TIẾNG KÊU MEOW TỔNG HỢP ---
def render_interactive_meo_fin(npc_mood, player_name, message_html, equipped_items=None, sound_enabled=True, dialogue_id="dlg_0"):
    sprites = load_all_npc_sprites()
    safe_name = player_name if player_name else "Bạn"
    equipped_items = equipped_items or []

    mood_reactions = {
        "npc_hi": f"Chào <span class='hl-orange'>{safe_name}</span>! Mèo Fin đã sẵn sàng cùng bạn chinh phục phố tài chính!",
        "npc_cheer": f"Cố lên <span class='hl-orange'>{safe_name}</span> ơi!! Tin vào chiến lược của mình, cú bứt phá đang ở ngay phía trước!",
        "npc_sad": f"Huhu đừng buồn nha <span class='hl-orange'>{safe_name}</span>... Thị trường có lúc thăng trầm, vòng sau tụi mình làm lại!",
        "npc_rich": f"Đỉnh nóc kịch trần luôn <span class='hl-orange'>{safe_name}</span>! Phong thái của một bậc thầy đầu tư đích thực!"
    }

    payload = json.dumps({
        "mood": npc_mood if npc_mood in sprites else "npc_hi",
        "sprites": sprites,
        "equipped": equipped_items,
        "msg": message_html,
        "moodReactions": mood_reactions,
        "soundEnabled": bool(sound_enabled),
        "id": dialogue_id
    })

    template = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&display=swap');
        * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
        body {
            background: transparent;
            font-family: 'Nunito', sans-serif;
            overflow: hidden;
        }
        .playground {
            position: relative;
            width: 100%;
            min-height: 236px;
            max-width: 1180px;
            margin: 0 auto;
            padding-bottom: 10px;
        }
        #cat-actor {
            position: absolute;
            left: 16px;
            top: 8px;
            width: 152px;
            height: 170px;
            cursor: grab;
            z-index: 10;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: flex-end;
            touch-action: none;
        }
        #cat-actor:active {
            cursor: grabbing;
        }
        .cat-aura {
            position: absolute;
            bottom: 14px;
            width: 132px;
            height: 132px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(56,189,248,0.36) 0%, rgba(15,23,42,0) 72%);
            pointer-events: none;
        }
        #cat-visual-rig {
            position: relative;
            width: 146px;
            height: 148px;
            display: flex;
            align-items: center;
            justify-content: center;
            pointer-events: none;
        }
        .cat-img {
            width: 144px;
            height: 144px;
            object-fit: contain;
            filter: drop-shadow(0 8px 14px rgba(0,0,0,0.5));
            position: relative;
            z-index: 2;
        }
        .cat-fallback {
            font-size: 84px;
            position: relative;
            z-index: 2;
        }
        .acc-layer {
            position: absolute;
            pointer-events: none;
            filter: drop-shadow(0 4px 6px rgba(0,0,0,0.55));
        }
        .acc-head {
            top: -12px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 5;
        }
        .acc-eyes {
            top: 44px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 4;
        }
        .acc-hand {
            bottom: 22px;
            right: 4px;
            z-index: 5;
        }
        .acc-back {
            bottom: 24px;
            left: 2px;
            z-index: 1;
        }
        .cat-shadow {
            width: 82px;
            height: 13px;
            background: rgba(0, 0, 0, 0.55);
            border-radius: 50%;
            margin-top: -8px;
            filter: blur(2px);
            pointer-events: none;
        }
        .cat-controls {
            position: absolute;
            left: 12px;
            top: 184px;
            z-index: 12;
            display: flex;
            gap: 6px;
            flex-wrap: wrap;
        }
        .mini-btn {
            background: linear-gradient(180deg, rgba(14, 116, 144, 0.85) 0%, rgba(15, 23, 42, 0.96) 100%);
            border: 1.5px solid #38BDF8;
            color: #F0F9FF;
            font-family: 'Nunito', sans-serif;
            font-size: 11.5px;
            font-weight: 800;
            padding: 5px 11px;
            border-radius: 999px;
            cursor: pointer;
            box-shadow: 0 3px 0 #0369A1, 0 4px 12px rgba(56, 189, 248, 0.25);
            transition: transform 0.14s ease, box-shadow 0.14s ease, background 0.14s ease, border-color 0.14s ease;
        }
        .mini-btn:hover {
            background: linear-gradient(180deg, #0284C7 0%, #1E293B 100%);
            border-color: #7DD3FC;
            color: #FFFFFF;
            transform: translateY(-1.5px);
            box-shadow: 0 4px 0 #0284C7, 0 0 14px rgba(56, 189, 248, 0.55);
        }
        .mini-btn:active {
            transform: translateY(2px);
            box-shadow: 0 1px 0 #0369A1;
        }
        .mini-btn.active {
            background: linear-gradient(180deg, #FBBF24 0%, #D97706 100%);
            border-color: #FDE68A;
            color: #FFFFFF;
            box-shadow: 0 3px 0 #92400E, 0 0 14px rgba(245, 158, 11, 0.55);
        }
        #bubble-wrap {
            position: relative;
            margin-top: 22px;
            margin-left: 184px;
            margin-right: 10px;
            cursor: pointer;
            z-index: 5;
            transition: margin 0.35s ease;
        }
        .name-pill {
            position: absolute;
            top: -15px;
            left: 24px;
            background: linear-gradient(90deg, #92400E 0%, #B45309 100%);
            color: #FEF3C7;
            font-size: 13px;
            font-weight: 900;
            padding: 4px 16px;
            border-radius: 999px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.35);
            z-index: 2;
            border: 2px solid #FBBF24;
        }
        .speech-box {
            background: #FFFBEB;
            color: #451A03;
            border-radius: 26px;
            padding: 20px 24px 24px 24px;
            min-height: 118px;
            display: flex;
            align-items: center;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.45), inset 0 -4px 0 #FDE68A;
            border: 3px solid #FDE68A;
            position: relative;
        }
        .speech-text {
            font-size: 16.5px;
            font-weight: 800;
            line-height: 1.48;
            color: #451A03;
            word-break: break-word;
        }
        .hl-blue { color: #0284C7; font-weight: 900; }
        .hl-orange { color: #D97706; font-weight: 900; }
        .hl-red { color: #DC2626; font-weight: 900; }
        .hl-green { color: #059669; font-weight: 900; }
        .next-indicator {
            position: absolute;
            bottom: -11px;
            left: 50%;
            transform: translateX(-50%);
            width: 0;
            height: 0;
            border-left: 10px solid transparent;
            border-right: 10px solid transparent;
            border-top: 12px solid #F59E0B;
        }
        .skip-hint {
            position: absolute;
            right: 20px;
            bottom: 6px;
            font-size: 10.5px;
            color: #B45309;
            opacity: 0.78;
            font-weight: 700;
        }
        .emote-pop {
            position: absolute;
            font-size: 22px;
            pointer-events: none;
            z-index: 20;
        }

        @media (max-width: 640px) {
            .playground {
                display: flex;
                flex-direction: column;
                align-items: center;
                min-height: auto;
                padding: 4px 2px 12px 2px;
            }
            #cat-actor {
                position: relative;
                left: auto !important;
                top: auto !important;
                width: 118px;
                height: 124px;
                margin: 0 auto;
            }
            .cat-aura {
                width: 104px;
                height: 104px;
                bottom: 8px;
            }
            #cat-visual-rig {
                width: 112px;
                height: 114px;
            }
            .cat-img {
                width: 110px;
                height: 110px;
            }
            .cat-fallback {
                font-size: 66px;
            }
            .acc-head { top: -10px; transform: translateX(-50%) scale(0.8); }
            .acc-eyes { top: 33px; transform: translateX(-50%) scale(0.8); }
            .acc-hand { bottom: 16px; right: 2px; transform: scale(0.8); }
            .acc-back { bottom: 18px; left: 0px; transform: scale(0.8); }
            .cat-shadow {
                width: 64px;
                height: 10px;
                margin-top: -6px;
            }
            .cat-controls {
                position: relative;
                left: auto;
                top: auto;
                justify-content: center;
                margin: 6px 0 18px 0;
                gap: 5px;
                width: 100%;
            }
            .mini-btn {
                font-size: 11px;
                padding: 5px 9px;
            }
            #bubble-wrap {
                margin: 0 !important;
                width: 100%;
            }
            .name-pill {
                left: 50%;
                transform: translateX(-50%);
                font-size: 12.5px;
                padding: 3px 16px;
                white-space: nowrap;
            }
            .speech-box {
                border-radius: 22px;
                padding: 18px 16px 24px 16px;
                min-height: 92px;
            }
            .speech-text {
                font-size: 15px;
                line-height: 1.45;
                text-align: center;
                width: 100%;
            }
            .skip-hint {
                right: 14px;
                bottom: 5px;
                font-size: 10px;
            }
        }
    </style>
    </head>
    <body>
        <div class="playground" id="stage">
            <div id="cat-actor" title="Kéo thả Mèo Fin hoặc chạm để đổi biểu cảm!">
                <div class="cat-aura"></div>
                <div id="cat-visual-rig">
                    <div id="acc-back-slot" class="acc-layer acc-back"></div>
                    <div id="cat-sprite"></div>
                    <div id="acc-eyes-slot" class="acc-layer acc-eyes"></div>
                    <div id="acc-head-slot" class="acc-layer acc-head"></div>
                    <div id="acc-hand-slot" class="acc-layer acc-hand"></div>
                </div>
                <div class="cat-shadow"></div>
            </div>

            <div class="cat-controls">
                <button class="mini-btn" id="btn-patrol">🚶 Đi dạo</button>
                <button class="mini-btn mood-btn" data-mood="npc_hi">😊 Chào</button>
                <button class="mini-btn mood-btn" data-mood="npc_cheer">🔥 Cổ vũ</button>
                <button class="mini-btn mood-btn" data-mood="npc_sad">😢 Buồn</button>
                <button class="mini-btn mood-btn" data-mood="npc_rich">😎 Ngầu</button>
            </div>

            <div id="bubble-wrap" title="Chạm vào khung để hiện nhanh toàn bộ chữ">
                <div class="name-pill" id="speaker-badge">🐾 Mèo Fin</div>
                <div class="speech-box">
                    <div class="speech-text" id="speech-txt"></div>
                    <div class="skip-hint">Chạm để hiện nhanh ▸</div>
                    <div class="next-indicator" id="tri-node"></div>
                </div>
            </div>
        </div>

        <script>
            const DATA = __PAYLOAD__;
            const stage = document.getElementById("stage");
            const cat = document.getElementById("cat-actor");
            const rig = document.getElementById("cat-visual-rig");
            const spriteBox = document.getElementById("cat-sprite");
            const bubble = document.getElementById("bubble-wrap");
            const target = document.getElementById("speech-txt");
            const btnPatrol = document.getElementById("btn-patrol");
            const moodBtns = document.querySelectorAll(".mood-btn");

            function playMeowSound(moodKey) {
                if (!DATA.soundEnabled) return;
                try {
                    const host = window.parent || window;
                    const AC = host.AudioContext || host.webkitAudioContext || window.AudioContext || window.webkitAudioContext;
                    if (!AC) return;
                    if (!host.__finAudioCtx) host.__finAudioCtx = new AC();
                    const ctx = host.__finAudioCtx;
                    if (ctx.state === "suspended") ctx.resume().catch(() => {});

                    const now = ctx.currentTime;
                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();
                    osc.type = "triangle";

                    if (moodKey === "npc_sad") {
                        osc.frequency.setValueAtTime(520, now);
                        osc.frequency.exponentialRampToValueAtTime(340, now + 0.28);
                    } else if (moodKey === "npc_cheer" || moodKey === "npc_rich") {
                        osc.frequency.setValueAtTime(560, now);
                        osc.frequency.exponentialRampToValueAtTime(860, now + 0.11);
                        osc.frequency.exponentialRampToValueAtTime(640, now + 0.24);
                    } else {
                        osc.frequency.setValueAtTime(540, now);
                        osc.frequency.exponentialRampToValueAtTime(760, now + 0.10);
                        osc.frequency.exponentialRampToValueAtTime(490, now + 0.24);
                    }

                    gain.gain.setValueAtTime(0.0001, now);
                    gain.gain.linearRampToValueAtTime(0.08, now + 0.025);
                    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.27);

                    osc.connect(gain);
                    gain.connect(ctx.destination);
                    osc.start(now);
                    osc.stop(now + 0.29);
                } catch (e) {}
            }

            function isMobileView() {
                return window.innerWidth <= 640;
            }

            function syncFrameHeight() {
                try {
                    if (window.frameElement) {
                        const h = Math.max(stage.scrollHeight + 8, isMobileView() ? 275 : 238);
                        window.frameElement.style.height = h + "px";
                    }
                } catch (e) {}
            }

            function renderAccessories(items) {
                const headSlot = document.getElementById("acc-head-slot");
                const eyesSlot = document.getElementById("acc-eyes-slot");
                const handSlot = document.getElementById("acc-hand-slot");
                const backSlot = document.getElementById("acc-back-slot");

                headSlot.innerHTML = "";
                eyesSlot.innerHTML = "";
                handSlot.innerHTML = "";
                backSlot.innerHTML = "";

                if (items.includes("crown")) {
                    headSlot.innerHTML = `
                        <svg width="56" height="34" viewBox="0 0 56 34">
                            <polygon points="4,28 10,8 21,20 28,4 35,20 46,8 52,28" fill="#FBBF24" stroke="#92400E" stroke-width="2.5" stroke-linejoin="round"/>
                            <rect x="6" y="26" width="44" height="6" rx="2" fill="#F59E0B" stroke="#92400E" stroke-width="2"/>
                            <circle cx="28" cy="18" r="3" fill="#EF4444"/>
                            <circle cx="15" cy="21" r="2.2" fill="#38BDF8"/>
                            <circle cx="41" cy="21" r="2.2" fill="#38BDF8"/>
                        </svg>`;
                } else if (items.includes("tophat")) {
                    headSlot.innerHTML = `
                        <svg width="64" height="38" viewBox="0 0 64 38">
                            <ellipse cx="32" cy="31" rx="28" ry="5.5" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>
                            <rect x="16" y="6" width="32" height="25" rx="3" fill="#0F172A" stroke="#334155" stroke-width="2"/>
                            <rect x="16" y="23" width="32" height="5" fill="#F59E0B"/>
                        </svg>`;
                }

                if (items.includes("vr_visor")) {
                    eyesSlot.innerHTML = `
                        <svg width="74" height="26" viewBox="0 0 74 26">
                            <rect x="4" y="3" width="66" height="20" rx="8" fill="#0F172A" stroke="#38BDF8" stroke-width="2.5"/>
                            <rect x="9" y="7" width="56" height="12" rx="5" fill="url(#vrGrad)"/>
                            <defs>
                                <linearGradient id="vrGrad" x1="0" y1="0" x2="1" y2="0">
                                    <stop offset="0%" stop-color="#00F5D4"/>
                                    <stop offset="50%" stop-color="#38BDF8"/>
                                    <stop offset="100%" stop-color="#D946EF"/>
                                </linearGradient>
                            </defs>
                        </svg>`;
                }

                if (items.includes("briefcase")) {
                    handSlot.innerHTML = `
                        <svg width="36" height="32" viewBox="0 0 36 32">
                            <path d="M12,9 L12,5 C12,3.5 13.5,3 15,3 L21,3 C22.5,3 24,3.5 24,5 L24,9" fill="none" stroke="#FBBF24" stroke-width="2.5"/>
                            <rect x="3" y="9" width="30" height="20" rx="4" fill="#78350F" stroke="#FBBF24" stroke-width="2"/>
                            <rect x="15" y="15" width="6" height="5" rx="1" fill="#FBBF24"/>
                        </svg>`;
                }

                if (items.includes("jetpack")) {
                    backSlot.innerHTML = `
                        <svg width="42" height="58" viewBox="0 0 42 58">
                            <rect x="8" y="6" width="18" height="34" rx="7" fill="#334155" stroke="#38BDF8" stroke-width="2"/>
                            <polygon points="10,40 17,56 24,40" fill="#F97316"/>
                            <polygon points="13,40 17,50 21,40" fill="#FDE047"/>
                        </svg>`;
                }
            }

            renderAccessories(DATA.equipped);

            const transparentCache = {};
            function removeOuterWhiteBg(dataUrl, callback) {
                if (!dataUrl) { callback(""); return; }
                if (transparentCache[dataUrl]) { callback(transparentCache[dataUrl]); return; }

                const img = new Image();
                img.onload = () => {
                    const size = 280;
                    const cvs = document.createElement("canvas");
                    cvs.width = size;
                    cvs.height = size;
                    const ctx = cvs.getContext("2d");
                    ctx.drawImage(img, 0, 0, size, size);

                    const imgData = ctx.getImageData(0, 0, size, size);
                    const d = imgData.data;
                    const visited = new Uint8Array(size * size);
                    const queue = new Int32Array(size * size);
                    let head = 0, tail = 0;

                    function isBgWhite(idx) {
                        const p = idx * 4;
                        return d[p] >= 232 && d[p + 1] >= 232 && d[p + 2] >= 232;
                    }

                    function pushIfBg(x, y) {
                        if (x < 0 || x >= size || y < 0 || y >= size) return;
                        const idx = y * size + x;
                        if (!visited[idx] && isBgWhite(idx)) {
                            visited[idx] = 1;
                            queue[tail++] = idx;
                        }
                    }

                    for (let x = 0; x < size; x++) {
                        pushIfBg(x, 0);
                        pushIfBg(x, size - 1);
                    }
                    for (let y = 0; y < size; y++) {
                        pushIfBg(0, y);
                        pushIfBg(size - 1, y);
                    }

                    while (head < tail) {
                        const idx = queue[head++];
                        d[idx * 4 + 3] = 0;
                        const x = idx % size;
                        const y = (idx / size) | 0;
                        pushIfBg(x - 1, y);
                        pushIfBg(x + 1, y);
                        pushIfBg(x, y - 1);
                        pushIfBg(x, y + 1);
                    }

                    for (let y = 1; y < size - 1; y++) {
                        for (let x = 1; x < size - 1; x++) {
                            const idx = y * size + x;
                            if (!visited[idx]) {
                                const hasTransparentNeighbor =
                                    visited[idx - 1] || visited[idx + 1] ||
                                    visited[idx - size] || visited[idx + size];
                                if (hasTransparentNeighbor) {
                                    const p = idx * 4;
                                    const brightness = (d[p] + d[p + 1] + d[p + 2]) / 3;
                                    if (brightness > 195) {
                                        d[p + 3] = Math.max(0, Math.min(255, (255 - brightness) * 3.5));
                                    }
                                }
                            }
                        }
                    }

                    ctx.putImageData(imgData, 0, 0);
                    const cleanUrl = cvs.toDataURL("image/png");
                    transparentCache[dataUrl] = cleanUrl;
                    callback(cleanUrl);
                };
                img.src = dataUrl;
            }

            let currentMood = DATA.mood;
            function setCatSprite(moodKey) {
                currentMood = moodKey;
                moodBtns.forEach(b => b.classList.toggle("active", b.dataset.mood === moodKey));

                const rawSrc = DATA.sprites[moodKey] || DATA.sprites["npc_hi"] || "";
                const emojiMap = { npc_hi: "🐱", npc_cheer: "🦁", npc_sad: "😿", npc_rich: "😎" };

                if (!rawSrc) {
                    spriteBox.innerHTML = `<div class="cat-fallback">${emojiMap[moodKey] || "🐱"}</div>`;
                    syncFrameHeight();
                    return;
                }
                removeOuterWhiteBg(rawSrc, (cleanSrc) => {
                    spriteBox.innerHTML = `<img src="${cleanSrc}" class="cat-img" draggable="false" alt="Mèo Fin"/>`;
                    syncFrameHeight();
                });
            }

            setCatSprite(currentMood);

            let activeTimer = null;
            let currentFullHtml = DATA.msg;
            let isTyping = false;

            function playTypewriter(htmlStr) {
                if (activeTimer) clearInterval(activeTimer);
                currentFullHtml = htmlStr;
                const tokens = htmlStr.match(/(<[^>]+>|[^<])/g) || [];
                let idx = 0, out = "";
                isTyping = true;
                target.innerHTML = "";
                syncFrameHeight();

                activeTimer = setInterval(() => {
                    if (idx >= tokens.length) {
                        clearInterval(activeTimer);
                        isTyping = false;
                        syncFrameHeight();
                        return;
                    }
                    out += tokens[idx++];
                    while (idx < tokens.length && tokens[idx].startsWith("<")) {
                        out += tokens[idx++];
                    }
                    target.innerHTML = out;
                    if (idx % 8 === 0) syncFrameHeight();
                }, 16);
            }

            playTypewriter(DATA.msg);

            bubble.addEventListener("click", () => {
                if (isTyping) {
                    clearInterval(activeTimer);
                    target.innerHTML = currentFullHtml;
                    isTyping = false;
                    syncFrameHeight();
                }
            });

            if (window.gsap) {
                gsap.from("#bubble-wrap", { scale: 0.95, opacity: 0, duration: 0.35, ease: "back.out(1.6)" });
                gsap.to("#cat-visual-rig", { y: -5, scaleY: 1.02, duration: 1.05, repeat: -1, yoyo: true, ease: "sine.inOut" });
                gsap.to("#tri-node", { y: 4, duration: 0.55, repeat: -1, yoyo: true, ease: "sine.inOut" });
            }

            function updateBubbleSide(catX) {
                if (isMobileView()) {
                    bubble.style.marginLeft = "0px";
                    bubble.style.marginRight = "0px";
                    return;
                }
                const stageW = stage.clientWidth;
                if (catX > stageW * 0.46) {
                    bubble.style.marginLeft = "10px";
                    bubble.style.marginRight = "184px";
                } else {
                    bubble.style.marginLeft = "184px";
                    bubble.style.marginRight = "10px";
                }
            }

            function spawnEmotes(x, y, moodKey) {
                const iconSets = {
                    npc_hi: ["🐾", "✨", "💛"],
                    npc_cheer: ["🔥", "⭐", "🚀", "💪"],
                    npc_sad: ["💧", "💔", "🥺"],
                    npc_rich: ["💰", "💎", "👑", "✨"]
                };
                const icons = iconSets[moodKey] || ["💛", "✨", "🐾"];
                for (let i = 0; i < 4; i++) {
                    const el = document.createElement("div");
                    el.className = "emote-pop";
                    el.textContent = icons[(Math.random() * icons.length) | 0];
                    el.style.left = (x + 42 + (Math.random() - 0.5) * 45) + "px";
                    el.style.top = (y + 15) + "px";
                    stage.appendChild(el);
                    if (window.gsap) {
                        gsap.to(el, {
                            y: -48 - Math.random() * 20,
                            x: (Math.random() - 0.5) * 50,
                            opacity: 0,
                            scale: 1.3,
                            duration: 0.85,
                            ease: "power2.out",
                            onComplete: () => el.remove()
                        });
                    } else {
                        setTimeout(() => el.remove(), 800);
                    }
                }
            }

            function triggerMoodSwitch(moodKey, updateSpeech = true) {
                setCatSprite(moodKey);
                playMeowSound(moodKey);
                spawnEmotes(cat.offsetLeft, cat.offsetTop, moodKey);
                if (window.gsap) {
                    if (moodKey === "npc_cheer" || moodKey === "npc_rich") {
                        gsap.fromTo("#cat-visual-rig",
                            { y: 0, scale: 1 },
                            { y: -18, scale: 1.08, duration: 0.45, ease: "back.out(2)", clearProps: "scale" }
                        );
                    } else if (moodKey === "npc_sad") {
                        gsap.fromTo("#cat-visual-rig",
                            { x: -6 },
                            { x: 0, duration: 0.4, ease: "elastic.out(1, 0.3)" }
                        );
                    } else {
                        gsap.fromTo("#cat-visual-rig",
                            { rotation: -8 },
                            { rotation: 0, duration: 0.45, ease: "elastic.out(1, 0.4)" }
                        );
                    }
                }
                if (updateSpeech && DATA.moodReactions[moodKey]) {
                    playTypewriter(DATA.moodReactions[moodKey]);
                }
            }

            moodBtns.forEach(btn => {
                btn.addEventListener("click", () => triggerMoodSwitch(btn.dataset.mood, true));
            });

            const moodCycle = ["npc_hi", "npc_cheer", "npc_rich", "npc_sad"];
            let isDragging = false;
            let movedDist = 0;
            let startX = 0, startY = 0, origLeft = 16, origTop = 8;
            let patrolActive = false;
            let patrolTimer = null;
            let patrolDir = 1;

            function stopPatrol() {
                patrolActive = false;
                btnPatrol.classList.remove("active");
                btnPatrol.textContent = "🚶 Đi dạo";
                if (patrolTimer) clearInterval(patrolTimer);
                if (isMobileView()) {
                    gsap.to("#cat-visual-rig", { x: 0, duration: 0.25 });
                }
            }

            function startPatrol() {
                patrolActive = true;
                btnPatrol.classList.add("active");
                btnPatrol.textContent = "🧍 Dừng";
                playMeowSound("npc_hi");
                let stepToggle = false;
                let mobileOffset = 0;

                patrolTimer = setInterval(() => {
                    if (isDragging) return;
                    stepToggle = !stepToggle;

                    if (isMobileView()) {
                        const maxSlide = Math.max(40, (stage.clientWidth / 2) - 65);
                        mobileOffset += patrolDir * 14;
                        if (mobileOffset >= maxSlide) {
                            mobileOffset = maxSlide;
                            patrolDir = -1;
                            rig.style.transform = "scaleX(-1)";
                        } else if (mobileOffset <= -maxSlide) {
                            mobileOffset = -maxSlide;
                            patrolDir = 1;
                            rig.style.transform = "scaleX(1)";
                        }
                        if (window.gsap) {
                            gsap.to("#cat-visual-rig", {
                                x: mobileOffset,
                                y: stepToggle ? -6 : 0,
                                duration: 0.26,
                                ease: "power1.out"
                            });
                        }
                        return;
                    }

                    const maxX = Math.max(20, stage.clientWidth - cat.offsetWidth - 16);
                    let nextX = cat.offsetLeft + patrolDir * 16;
                    if (nextX >= maxX) {
                        nextX = maxX;
                        patrolDir = -1;
                        rig.style.transform = "scaleX(-1)";
                    } else if (nextX <= 16) {
                        nextX = 16;
                        patrolDir = 1;
                        rig.style.transform = "scaleX(1)";
                    }
                    if (window.gsap) {
                        gsap.to(cat, {
                            left: nextX,
                            top: stepToggle ? 4 : 12,
                            duration: 0.26,
                            ease: "power1.out"
                        });
                    } else {
                        cat.style.left = nextX + "px";
                    }
                    updateBubbleSide(nextX);
                }, 280);
            }

            btnPatrol.addEventListener("click", () => {
                if (patrolActive) stopPatrol();
                else startPatrol();
            });

            function onPointerDown(clientX, clientY) {
                isDragging = true;
                movedDist = 0;
                startX = clientX;
                startY = clientY;
                origLeft = cat.offsetLeft;
                origTop = cat.offsetTop;
            }

            function onPointerMove(clientX, clientY) {
                if (!isDragging) return;
                const dx = clientX - startX;
                const dy = clientY - startY;
                movedDist = Math.hypot(dx, dy);

                if (dx > 2) rig.style.transform = "scaleX(1)";
                if (dx < -2) rig.style.transform = "scaleX(-1)";

                if (isMobileView()) {
                    const maxSlide = Math.max(40, (stage.clientWidth / 2) - 60);
                    const clampedX = Math.max(-maxSlide, Math.min(maxSlide, dx));
                    rig.style.marginLeft = clampedX + "px";
                    return;
                }

                const maxX = Math.max(10, stage.clientWidth - cat.offsetWidth - 10);
                const maxY = Math.max(4, 155 - cat.offsetHeight);
                const newLeft = Math.max(10, Math.min(maxX, origLeft + dx));
                const newTop = Math.max(2, Math.min(maxY, origTop + dy));

                cat.style.left = newLeft + "px";
                cat.style.top = newTop + "px";
                updateBubbleSide(newLeft);
            }

            function onPointerUp() {
                if (!isDragging) return;
                isDragging = false;
                if (isMobileView()) {
                    rig.style.marginLeft = "0px";
                }
                if (movedDist < 6) {
                    const nextIdx = (moodCycle.indexOf(currentMood) + 1) % moodCycle.length;
                    triggerMoodSwitch(moodCycle[nextIdx], true);
                } else {
                    spawnEmotes(cat.offsetLeft, cat.offsetTop, currentMood);
                }
            }

            cat.addEventListener("mousedown", (e) => {
                e.preventDefault();
                onPointerDown(e.clientX, e.clientY);
            });
            window.addEventListener("mousemove", (e) => onPointerMove(e.clientX, e.clientY));
            window.addEventListener("mouseup", onPointerUp);

            cat.addEventListener("touchstart", (e) => {
                const t = e.touches[0];
                onPointerDown(t.clientX, t.clientY);
            }, { passive: true });
            window.addEventListener("touchmove", (e) => {
                if (!isDragging) return;
                const t = e.touches[0];
                onPointerMove(t.clientX, t.clientY);
            }, { passive: true });
            window.addEventListener("touchend", onPointerUp);

            window.addEventListener("resize", () => {
                updateBubbleSide(cat.offsetLeft);
                syncFrameHeight();
            });
            setTimeout(syncFrameHeight, 120);
        </script>
    </body>
    </html>
    """
    html_code = template.replace("__PAYLOAD__", payload)
    components.html(html_code, height=290)

# --- DỮ LIỆU CHẾ ĐỘ CHƠI: 3 MỨC CHUẨN + 2 KỊCH BẢN NHẬP VAI ĐỜI THỰC ---
STANDARD_MODES = {
    "easy": {
        "name": "🟢 DỄ • Tập Sự Phố Wall",
        "capital": 100_000_000,
        "rounds": 8,
        "target_profit": 25_000_000,
        "desc": "8 vòng đầu tư • Vốn 100 triệu • Mục tiêu lãi +25 triệu. Thời gian rộng rãi để làm quen quy luật thị trường.",
        "win_title": "🌟 NHÀ ĐẦU TƯ TRIỂN VỌNG",
    },
    "medium": {
        "name": "🟡 TRUNG BÌNH • Chiến Lược Gia",
        "capital": 100_000_000,
        "rounds": 6,
        "target_profit": 40_000_000,
        "desc": "6 vòng đầu tư • Vốn 100 triệu • Mục tiêu lãi +40 triệu. Cần kết hợp danh mục an toàn và tăng trưởng hợp lý.",
        "win_title": "🦁 BẬC THẦY PHÂN BỔ VỐN",
    },
    "hard": {
        "name": "🔴 KHÓ • Cá Mập Tài Chính",
        "capital": 100_000_000,
        "rounds": 5,
        "target_profit": 65_000_000,
        "desc": "5 vòng đầu tư • Vốn 100 triệu • Mục tiêu lãi +65 triệu. Áp lực cực căng, đòi hỏi bắt sóng chính xác.",
        "win_title": "👑 HUYỀN THOẠI PHỐ TÀI CHÍNH",
    }
}

ROLEPLAY_MODES = {
    "student": {
        "name": "🎓 Sinh Viên Khởi Nghiệp",
        "capital": 15_000_000,
        "rounds": 7,
        "target_profit": 12_000_000,
        "desc": "Vốn tích cóp 15 triệu tiền làm thêm • 7 vòng • Mục tiêu lãi +12 triệu (+80% ROI) để mở shop riêng!",
        "win_title": "🚀 THỦ LĨNH STARTUP TRẺ",
    },
    "debt": {
        "name": "💳 Vượt Bão Nợ Nần",
        "capital": 60_000_000,
        "rounds": 6,
        "target_profit": 40_000_000,
        "desc": "Cầm 60 triệu vốn cuối cùng để gồng khoản nợ 40 triệu đáo hạn sau 6 vòng • Mục tiêu lãi +40 triệu để xóa sạch nợ!",
        "win_title": "🛡️ CHIẾN THẦN THOÁT NỢ",
    }
}

ALL_MODES = {**STANDARD_MODES, **ROLEPLAY_MODES}

# --- CẤU HÌNH 5 DANH MỤC ĐẦU TƯ ---
ASSETS_CONFIG = [
    {
        "key": "bonds",
        "name": "🏦 Trái phiếu & Tiết kiệm",
        "risk_tag": "Rủi ro Rất Thấp • An toàn",
        "win_prob": 0.92,
        "win_range": (0.03, 0.06),
        "lose_range": (-0.01, 0.00),
        "default_pct": 30,
        "desc": "Xác suất lãi 92% (+3% đến +6%/vòng). Gần như không lỗ nhưng lãi chậm."
    },
    {
        "key": "gold",
        "name": "🥇 Vàng SJC",
        "risk_tag": "Rủi ro Thấp – Trung bình",
        "win_prob": 0.68,
        "win_range": (0.05, 0.14),
        "lose_range": (-0.08, -0.02),
        "default_pct": 25,
        "desc": "Xác suất lãi 68% (+5% đến +14%). Kênh trú ẩn tốt khi thị trường biến động."
    },
    {
        "key": "stocks",
        "name": "📈 Cổ phiếu VN30",
        "risk_tag": "Rủi ro Trung bình",
        "win_prob": 0.58,
        "win_range": (0.10, 0.24),
        "lose_range": (-0.16, -0.06),
        "default_pct": 25,
        "desc": "Xác suất lãi 58% (+10% đến +24%). Tăng trưởng tốt nhưng vẫn có nhịp điều chỉnh."
    },
    {
        "key": "tech",
        "name": "🚀 Cổ phiếu Công nghệ / Startup",
        "risk_tag": "Rủi ro Cao",
        "win_prob": 0.44,
        "win_range": (0.22, 0.52),
        "lose_range": (-0.32, -0.12),
        "default_pct": 10,
        "desc": "Xác suất lãi 44% (+22% đến +52%). Thua nhiều hơn thắng nhưng lợi nhuận bứt phá."
    },
    {
        "key": "crypto",
        "name": "🪙 Crypto / Altcoin",
        "risk_tag": "Rủi ro Siêu Cao",
        "win_prob": 0.34,
        "win_range": (0.45, 1.15),
        "lose_range": (-0.55, -0.20),
        "default_pct": 10,
        "desc": "Xác suất lãi 34% (+45% đến +115%). Rất dễ chia tài khoản (-55%), nhưng trúng sóng sẽ x2 vốn!"
    }
]

MARKET_SCENARIOS = [
    {
        "headline": "📰 Ngân hàng Trung ương hạ lãi suất điều hành để kích thích tăng trưởng!",
        "hint": "Dòng tiền rẻ đang chảy mạnh vào Cổ phiếu Công nghệ, VN30 và Crypto.",
        "prob_shift": {"bonds": -0.05, "gold": 0.00, "stocks": 0.08, "tech": 0.12, "crypto": 0.12}
    },
    {
        "headline": "📰 Chỉ số lạm phát toàn cầu bất ngờ tăng nóng vượt dự báo!",
        "hint": "Nhà đầu tư có xu hướng rút khỏi tài sản rủi ro và tìm nơi trú ẩn ở Vàng.",
        "prob_shift": {"bonds": -0.04, "gold": 0.14, "stocks": -0.06, "tech": -0.10, "crypto": -0.10}
    },
    {
        "headline": "📰 Làn sóng AI & Blockchain bùng nổ với hàng loạt quỹ lớn giải ngân!",
        "hint": "Cổ phiếu Công nghệ và Crypto đang thu hút sự chú ý cực lớn trên thị trường.",
        "prob_shift": {"bonds": 0.00, "gold": -0.03, "stocks": 0.04, "tech": 0.14, "crypto": 0.15}
    },
    {
        "headline": "📰 Thị trường tài chính bước vào nhịp điều chỉnh kỹ thuật sau chuỗi tăng nóng.",
        "hint": "Biến động khó lường! Trái phiếu và Vàng giúp bảo toàn thành quả tốt hơn.",
        "prob_shift": {"bonds": 0.04, "gold": 0.08, "stocks": -0.08, "tech": -0.12, "crypto": -0.12}
    },
    {
        "headline": "📰 Kinh tế vĩ mô ổn định, các doanh nghiệp đầu ngành báo lãi quý tích cực.",
        "hint": "Cổ phiếu VN30 và Trái phiếu duy trì phong độ rất vững vàng.",
        "prob_shift": {"bonds": 0.03, "gold": 0.00, "stocks": 0.10, "tech": 0.04, "crypto": 0.00}
    }
]

FOMO_EVENTS = [
    {
        "title": "🚨 BIẾN ĐỘNG GIỮA PHIÊN: CÁ MẬP XẢ LỆNH QUÉT THANH KHOẢN!",
        "desc": "Thị trường bất ngờ rung lắc dữ dội ngay giữa phiên! Nhóm tài sản tăng trưởng (VN30, Tech, Crypto) đang giằng co cực mạnh.",
        "opt_a_label": "🔥 Gồng Lệnh & Bắt Đáy (Biến động rủi ro x1.45)",
        "opt_a_desc": "Chấp nhận rung lắc: Nếu kênh rủi ro lãi sẽ nhân 1.45 lần lợi nhuận, nhưng nếu lỗ cũng nặng thêm 45%!",
        "opt_b_label": "🛡️ Cắt Lỗ / Khóa An Toàn Giữa Phiên",
        "opt_b_desc": "Giảm 50% thiệt hại nếu thị trường sập, đổi lại nếu thị trường tăng mạnh chỉ hưởng 65% mức tăng.",
        "risk_mult_a": 1.45,
        "loss_damp_b": 0.50,
        "gain_damp_b": 0.65
    },
    {
        "title": "⚡ CƠN SỐT FOMO BÙNG NỔ TRÊN MẠNG XÃ HỘI FIN-CITY!",
        "desc": "Dòng tiền FOMO đang đổ xô vào nhóm Công nghệ và Crypto từng giây! Bạn quyết định hành động thế nào ngay lúc này?",
        "opt_a_label": "🚀 Đu Sóng FOMO Tối Đa (Biến động rủi ro x1.5)",
        "opt_a_desc": "Đẩy hết công suất theo đám đông: Trúng sóng sẽ bứt phá thần tốc, nhưng đảo chiều sẽ bị kẹt hàng!",
        "opt_b_label": "🧊 Giữ Cái Đầu Lạnh & Chốt Non Một Phần",
        "opt_b_desc": "Đứng ngoài cơn điên FOMO: Giảm một nửa biên độ lỗ nếu bẫy sập, và giữ mức tăng ổn định 70%.",
        "risk_mult_a": 1.50,
        "loss_damp_b": 0.50,
        "gain_damp_b": 0.70
    }
]

# --- BỘ SINH DỮ LIỆU VÒNG CHƠI THEO SEED CODE (ĐỒNG BỘ 100% GIỮA BẠN BÈ) ---
def generate_round_bundle(seed_code, round_num):
    rng = random.Random(f"{seed_code}_ROUND_{round_num}")
    scenario = rng.choice(MARKET_SCENARIOS)
    outcomes = {}
    for asset in ASSETS_CONFIG:
        k = asset["key"]
        eff_prob = max(0.10, min(0.96, asset["win_prob"] + scenario["prob_shift"].get(k, 0.0)))
        is_win = rng.random() < eff_prob
        ret_rate = rng.uniform(*asset["win_range"]) if is_win else rng.uniform(*asset["lose_range"])
        outcomes[k] = {
            "name": asset["name"],
            "is_win": is_win,
            "ret_rate": ret_rate
        }

    # Sinh Tin Đồn Thật - Giả (FIN-LEAK)
    rumor_target_key = rng.choice(["crypto", "tech", "stocks", "gold"])
    target_asset = next(a for a in ASSETS_CONFIG if a["key"] == rumor_target_key)
    actual_up = outcomes[rumor_target_key]["ret_rate"] > 0
    is_real_rumor = rng.choice([True, False])

    if is_real_rumor:
        if actual_up:
            rumor_text = f"Dữ liệu giao dịch ngầm ghi nhận các quỹ lớn vừa âm thầm gom mạnh <b>{target_asset['name']}</b> trước giờ đóng nến."
        else:
            rumor_text = f"Nguồn tin nội bộ tiết lộ nhiều cá mập đang rút thanh khoản khỏi <b>{target_asset['name']}</b> để phòng thủ."
    else:
        # Tin giả (Fake News / Bẫy úp bô) luôn nói ngược kết quả thực tế với giọng điệu kích động
        if not actual_up:
            rumor_text = f"🔥 TIN MẬT KHẨN: <b>{target_asset['name']}</b> sắp được bơm vốn x3 trong ít phút tới, cơ hội làm giàu không thể bỏ lỡ!"
        else:
            rumor_text = f"⚠️ TIN ĐỒN SỐC: <b>{target_asset['name']}</b> sắp bị siết giao dịch diện rộng, nhiều hội nhóm khuyên bán tháo gấp!"

    rumor_bundle = {
        "target_key": rumor_target_key,
        "target_name": target_asset["name"],
        "text": rumor_text,
        "is_real": is_real_rumor
    }

    fomo_event = rng.choice(FOMO_EVENTS)
    return scenario, outcomes, rumor_bundle, fomo_event

# --- HÀM ĐỒNG BỘ SESSION STATE AN TOÀN ---
def ensure_session_defaults():
    defaults = {
        "stage": "enter_name",
        "player_name": "Cư dân FIN-CITY",
        "intro_idx": 0,
        "world_mood": "neutral",
        "sound_enabled": True,
        "sfx_event": None,
        "sfx_counter": 0,
        "seed_code": "FIN-2077",
        "match_counter": 0,
        "fin_coins": 25,
        "owned_accessories": [],
        "equipped_accessories": [],
        "active_drawer": None,
        "diff_key": "medium",
        "diff_name": STANDARD_MODES["medium"]["name"],
        "initial_capital": 100_000_000,
        "current_capital": 100_000_000,
        "max_rounds": 6,
        "target_profit": 40_000_000,
        "current_round": 1,
        "last_round_results": None,
        "last_rumor_verdict": None,
        "npc_mood": "npc_hi",
        "npc_msg": "Chào mừng bạn trở lại <span class='hl-blue'>FIN-CITY 2077</span>! Hãy phân bổ tỷ trọng đầu tư bên dưới nhé!",
        "cards_used": {"shield": False, "intel": False, "leverage": False},
        "active_card": None,
        "intel_tip": None,
        "pending_allocations": None,
        "fomo_resolved_rounds": [],
        "alloc_history": [],
        "history": [{"Vòng": 0, "Tổng vốn (triệu)": 100.0, "Mục tiêu (triệu)": 140.0}]
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    if "scenario" not in st.session_state or "pre_rolled_outcomes" not in st.session_state or "current_rumor" not in st.session_state:
        scen, out, rum, fomo = generate_round_bundle(st.session_state.seed_code, st.session_state.current_round)
        st.session_state.scenario = scen
        st.session_state.pre_rolled_outcomes = out
        st.session_state.current_rumor = rum
        st.session_state.current_fomo = fomo

    for asset in ASSETS_CONFIG:
        ak = f"alloc_{asset['key']}"
        if ak not in st.session_state:
            st.session_state[ak] = asset["default_pct"]

ensure_session_defaults()

def start_new_game(diff_key, custom_seed=""):
    cfg = ALL_MODES[diff_key]
    p_name = st.session_state.player_name
    seed_code = normalize_seed_code(custom_seed)
    scen, out, rum, fomo = generate_round_bundle(seed_code, 1)

    st.session_state.match_counter += 1
    st.session_state.seed_code = seed_code
    st.session_state.diff_key = diff_key
    st.session_state.diff_name = cfg["name"]
    st.session_state.initial_capital = cfg["capital"]
    st.session_state.current_capital = cfg["capital"]
    st.session_state.max_rounds = cfg["rounds"]
    st.session_state.target_profit = cfg["target_profit"]
    st.session_state.current_round = 1
    st.session_state.scenario = scen
    st.session_state.pre_rolled_outcomes = out
    st.session_state.current_rumor = rum
    st.session_state.current_fomo = fomo
    st.session_state.last_round_results = None
    st.session_state.last_rumor_verdict = None
    st.session_state.world_mood = "neutral"
    st.session_state.npc_mood = "npc_cheer"
    st.session_state.cards_used = {"shield": False, "intel": False, "leverage": False}
    st.session_state.active_card = None
    st.session_state.intel_tip = None
    st.session_state.pending_allocations = None
    st.session_state.fomo_resolved_rounds = []
    st.session_state.alloc_history = []
    st.session_state.active_drawer = None
    st.session_state.npc_msg = (
        f"Tiến lên nào <span class='hl-orange'>{p_name}</span>! Mã trận đấu của bạn là <span class='hl-blue'>{seed_code}</span>. "
        f"Hãy cẩn thận với <span class='hl-red'>Tin Đồn Giả</span> và chinh phục mục tiêu lãi <span class='hl-green'>+{fmt_tr(cfg['target_profit'])}</span> nhé!"
    )
    st.session_state.history = [{
        "Vòng": 0,
        "Tổng vốn (triệu)": round(cfg["capital"] / 1_000_000, 2),
        "Mục tiêu (triệu)": round((cfg["capital"] + cfg["target_profit"]) / 1_000_000, 2)
    }]
    for asset in ASSETS_CONFIG:
        st.session_state[f"alloc_{asset['key']}"] = asset["default_pct"]
    trigger_sfx("confirm")
    st.session_state.stage = "playing"

def execute_round_settlement(allocations, fomo_choice=None):
    p_name = st.session_state.player_name
    cur_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    target_profit = st.session_state.target_profit

    st.session_state.alloc_history.append(dict(allocations))

    top_asset_key = max(allocations.keys(), key=lambda x: allocations[x])
    active_card = st.session_state.active_card
    outcomes = st.session_state.pre_rolled_outcomes
    fomo_cfg = st.session_state.current_fomo
    rumor = st.session_state.current_rumor

    round_results = []
    new_capital = 0.0
    risky_keys = {"stocks", "tech", "crypto"}

    for asset in ASSETS_CONFIG:
        k = asset["key"]
        pct = allocations[k]
        invested = cur_cap * (pct / 100.0)
        if invested <= 0:
            round_results.append({
                "Danh mục": asset["name"],
                "Tỷ trọng": "0%",
                "Vốn đặt": 0,
                "Biến động": 0.0,
                "Lời / Lỗ": 0
            })
            continue

        ret_rate = outcomes[k]["ret_rate"]
        tags = []

        if active_card == "leverage" and k == top_asset_key:
            ret_rate = ret_rate * 1.5
            tags.append("⚡x1.5")

        if fomo_choice == "A" and k in risky_keys:
            ret_rate = ret_rate * fomo_cfg["risk_mult_a"]
            tags.append("🔥Gồng FOMO")
        elif fomo_choice == "B" and k in risky_keys:
            if ret_rate < 0:
                ret_rate = ret_rate * fomo_cfg["loss_damp_b"]
            else:
                ret_rate = ret_rate * fomo_cfg["gain_damp_b"]
            tags.append("🧊Cắt/Chốt")

        end_val = max(0.0, invested * (1 + ret_rate))
        pnl = end_val - invested
        new_capital += end_val

        tag_suffix = f" ({' • '.join(tags)})" if tags else ""
        round_results.append({
            "Danh mục": asset["name"] + tag_suffix,
            "Tỷ trọng": f"{pct}%",
            "Vốn đặt": invested,
            "Biến động": ret_rate * 100,
            "Lời / Lỗ": pnl
        })

    shield_saved = 0.0
    if active_card == "shield":
        min_allowed_cap = cur_cap * 0.95
        if new_capital < min_allowed_cap:
            shield_saved = min_allowed_cap - new_capital
            new_capital = min_allowed_cap
            round_results.append({
                "Danh mục": "🛡️ Lá Chắn Bảo Hiểm Vốn",
                "Tỷ trọng": "Kích hoạt",
                "Vốn đặt": cur_cap,
                "Biến động": 0.0,
                "Lời / Lỗ": shield_saved
            })

    # Lưu kết quả đối chiếu Tin Đồn vòng này
    rumor_actual_rate = outcomes[rumor["target_key"]]["ret_rate"] * 100
    verdict_badge = "✅ TIN THẬT (ALPHA)" if rumor["is_real"] else "🚨 BẪY ÚP BÔ (FAKE NEWS)"
    st.session_state.last_rumor_verdict = (
        f"📡 Tin đồn về <b>{rumor['target_name']}</b>: <b>{verdict_badge}</b> "
        f"(Thực tế biến động: <b>{rumor_actual_rate:+.1f}%</b>)"
    )

    round_pnl = new_capital - cur_cap
    new_profit = new_capital - init_cap
    st.session_state.current_capital = new_capital
    st.session_state.last_round_results = round_results
    st.session_state.active_card = None
    st.session_state.intel_tip = None
    st.session_state.pending_allocations = None
    st.session_state.history.append({
        "Vòng": st.session_state.current_round,
        "Tổng vốn (triệu)": round(new_capital / 1_000_000, 2),
        "Mục tiêu (triệu)": round((init_cap + target_profit) / 1_000_000, 2)
    })

    if st.session_state.current_round >= st.session_state.max_rounds or new_capital <= init_cap * 0.05:
        trigger_sfx("victory" if new_profit >= target_profit else "gameover")
        st.session_state.stage = "gameover"
        st.rerun()
    else:
        st.session_state.current_round += 1
        next_scen, next_out, next_rum, next_fomo = generate_round_bundle(
            st.session_state.seed_code,
            st.session_state.current_round
        )
        st.session_state.scenario = next_scen
        st.session_state.pre_rolled_outcomes = next_out
        st.session_state.current_rumor = next_rum
        st.session_state.current_fomo = next_fomo
        st.session_state.stage = "playing"

        if shield_saved > 0:
            trigger_sfx("win")
            st.session_state.world_mood = "neutral"
            st.session_state.npc_mood = "npc_cheer"
            st.session_state.npc_msg = (
                f"Hú hồn chưa <span class='hl-orange'>{p_name}</span>! <span class='hl-blue'>Thẻ Bảo Hiểm Vốn</span> vừa cứu bạn khỏi cú sập nặng và hoàn lại "
                f"<span class='hl-green'>+{fmt_vnd(shield_saved)}</span>! Sẵn sàng cho vòng {st.session_state.current_round} nào!"
            )
        elif round_pnl >= 0:
            trigger_sfx("win")
            st.session_state.world_mood = "bull"
            if new_profit >= target_profit:
                st.session_state.npc_mood = "npc_rich"
                st.session_state.npc_msg = (
                    f"Đỉnh quá <span class='hl-orange'>{p_name}</span> ơi! Bạn đã vượt chỉ tiêu lãi (<span class='hl-green'>+{fmt_tr(new_profit)}</span>) rồi! "
                    f"Giữ vững phong độ trong các vòng còn lại để lập kỷ lục trên BXH Cá Mập nhé!"
                )
            else:
                st.session_state.npc_mood = "npc_cheer"
                st.session_state.npc_msg = (
                    f"Cố lên <span class='hl-orange'>{p_name}</span>! Vòng vừa rồi bạn lãi <span class='hl-green'>+{fmt_vnd(round_pnl)}</span>! "
                    f"Chỉ còn thiếu <span class='hl-blue'>{fmt_tr(target_profit - new_profit)}</span> nữa là chạm mốc chiến thắng ở vòng {st.session_state.current_round} rồi!"
                )
        else:
            trigger_sfx("lose")
            st.session_state.world_mood = "bear"
            st.session_state.npc_mood = "npc_sad"
            st.session_state.npc_msg = (
                f"Huhu <span class='hl-orange'>{p_name}</span> ơi... Thị trường vừa quay xe khiến bạn lỗ <span class='hl-red'>{fmt_vnd(round_pnl)}</span> ở vòng trước. "
                f"Đừng nản lòng nha, điều chỉnh lại tỷ trọng để lội ngược dòng ở vòng {st.session_state.current_round} nào!"
            )
        st.rerun()

# --- XÁC ĐỊNH KHẨU VỊ RỦI RO ĐỂ ĐÔ THỊ 3D BIẾN HÌNH THEO DANH MỤC ---
safe_alloc = st.session_state.get("alloc_bonds", 30) + st.session_state.get("alloc_gold", 25)
risky_alloc = st.session_state.get("alloc_tech", 10) + st.session_state.get("alloc_crypto", 10)
if st.session_state.stage in ("playing", "fomo_event"):
    if risky_alloc >= 50:
        current_risk_appetite = "risky"
    elif safe_alloc >= 60:
        current_risk_appetite = "safe"
    else:
        current_risk_appetite = "balanced"
else:
    current_risk_appetite = "balanced"

# --- LUÔN RENDER NỀN ĐÔ THỊ CYBERPUNK 3D & HỆ THỐNG ÂM THANH ---
growth_ratio = st.session_state.current_capital / max(1, st.session_state.initial_capital)
render_fullscreen_cyberpunk_city(
    mood_state=st.session_state.world_mood,
    growth_ratio=growth_ratio,
    risk_appetite=current_risk_appetite
)
render_cyber_sound_engine(
    sound_enabled=st.session_state.sound_enabled,
    sfx_event=st.session_state.sfx_event
)

# ==============================================================================
# THANH TIỆN ÍCH TRÊN CÙNG (CÓ NÚT BẬT / TẮT ÂM THANH + MÃ TRẬN ĐẤU)
# ==============================================================================
sound_btn_label = "🔊 Bật tiếng" if st.session_state.sound_enabled else "🔇 Tắt tiếng"

if st.session_state.stage == "enter_name":
    _, snd_col = st.columns([3.2, 1.1])
    with snd_col:
        if st.button(sound_btn_label, key="btn_snd_welcome", use_container_width=True):
            st.session_state.sound_enabled = not st.session_state.sound_enabled
            if st.session_state.sound_enabled:
                trigger_sfx("click")
            st.rerun()
else:
    eq_count = len(st.session_state.equipped_accessories)
    seed_html = (
        f" &nbsp;•&nbsp; <span class='seed-badge'>⚔️ {st.session_state.seed_code}</span>"
        if st.session_state.stage in ("playing", "fomo_event", "gameover") else ""
    )
    st.markdown(
        f"<div class='top-status-bar'>"
        f"<div>👤 <b>{st.session_state.player_name}</b> &nbsp;•&nbsp; 🐾 <b>{eq_count}</b>{seed_html}</div>"
        f"<div class='coin-pill'>🪙 Ví: {st.session_state.fin_coins} FC</div>"
        f"</div>",
        unsafe_allow_html=True
    )
    nav1, nav2, nav3 = st.columns(3)
    with nav1:
        if st.button(sound_btn_label, key="btn_snd_top", use_container_width=True):
            st.session_state.sound_enabled = not st.session_state.sound_enabled
            if st.session_state.sound_enabled:
                trigger_sfx("click")
            st.rerun()
    with nav2:
        shop_label = "✖️ Đóng Shop" if st.session_state.active_drawer == "shop" else "🛍️ Cửa hàng"
        if st.button(shop_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "shop" else "shop"
            st.rerun()
    with nav3:
        lb_label = "✖️ Đóng BXH" if st.session_state.active_drawer == "leaderboard" else "🏆 BXH"
        if st.button(lb_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "leaderboard" else "leaderboard"
            st.rerun()

# --- NGĂN KÉO CỬA HÀNG PHỤ KIỆN CHO MÈO FIN ---
if st.session_state.active_drawer == "shop":
    with st.container(border=True):
        st.subheader(f"🛍️ Cửa Hàng Phụ Kiện Mèo Fin ({st.session_state.fin_coins} 🪙 FC)")
        st.caption("Dùng FinCoin kiếm được từ lợi nhuận đầu tư để mua và trang bị phụ kiện trực tiếp lên Mèo Fin!")
        s_cols = st.columns(len(SHOP_ACCESSORIES))
        for idx, item in enumerate(SHOP_ACCESSORIES):
            with s_cols[idx]:
                with st.container(border=True):
                    st.markdown(f"**{item['name']}**")
                    st.caption(item["desc"])
                    owned = item["id"] in st.session_state.owned_accessories
                    equipped = item["id"] in st.session_state.equipped_accessories

                    if not owned:
                        can_buy = st.session_state.fin_coins >= item["price"]
                        if st.button(
                            f"Mua • {item['price']} 🪙",
                            key=f"buy_{item['id']}",
                            type="primary" if can_buy else "secondary",
                            disabled=not can_buy,
                            use_container_width=True
                        ):
                            st.session_state.fin_coins -= item["price"]
                            st.session_state.owned_accessories.append(item["id"])
                            for other in SHOP_ACCESSORIES:
                                if other["slot"] == item["slot"] and other["id"] in st.session_state.equipped_accessories:
                                    st.session_state.equipped_accessories.remove(other["id"])
                            st.session_state.equipped_accessories.append(item["id"])
                            trigger_sfx("coin")
                            st.rerun()
                    else:
                        if equipped:
                            if st.button("✅ Đang đeo (Tháo)", key=f"unequip_{item['id']}", use_container_width=True):
                                st.session_state.equipped_accessories.remove(item["id"])
                                st.rerun()
                        else:
                            if st.button("👕 Đeo ngay", key=f"equip_{item['id']}", type="primary", use_container_width=True):
                                for other in SHOP_ACCESSORIES:
                                    if other["slot"] == item["slot"] and other["id"] in st.session_state.equipped_accessories:
                                        st.session_state.equipped_accessories.remove(other["id"])
                                st.session_state.equipped_accessories.append(item["id"])
                                trigger_sfx("coin")
                                st.rerun()

# --- NGĂN KÉO BẢNG XẾP HẠNG CÁ MẬP ---
if st.session_state.active_drawer == "leaderboard":
    with st.container(border=True):
        st.subheader("🏆 Bảng Xếp Hạng Cá Mập Phố FIN-CITY")
        board = get_global_leaderboard()
        rows_display = []
        medals = ["🥇", "🥈", "🥉"]
        for i, entry in enumerate(board[:10]):
            rank_str = medals[i] if i < 3 else f"#{i + 1}"
            is_me = (entry["name"].lower() == st.session_state.player_name.lower())
            rows_display.append({
                "Hạng": rank_str,
                "Nhà Đầu Tư": f"⭐ {entry['name']} (Bạn)" if is_me else entry["name"],
                "Hệ Đầu Tư": entry["archetype"],
                "Chế Độ": entry["diff"],
                "Tiền Lãi": f"{entry['profit']:+,.0f} đ",
                "ROI (%)": f"{entry['roi']:+.1f}%"
            })
        st.dataframe(pd.DataFrame(rows_display), use_container_width=True, hide_index=True)

# ==============================================================================
# GIAI ĐOẠN 0: NHẬP TÊN NGƯỜI CHƠI TRƯỚC KHI VÀO LUẬT CHƠI
# ==============================================================================
if st.session_state.stage == "enter_name":
    render_interactive_meo_fin(
        "npc_hi",
        "Cư dân mới",
        "Xin chào lữ khách! Chào mừng đến với đô thị tài chính <span class='hl-blue'>FIN-CITY 2077</span>. Trước khi mình phổ biến luật chơi, hãy cho mình biết <span class='hl-orange'>tên (hoặc biệt danh)</span> của bạn nhé!",
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id="name_prompt"
    )

    _, mid_col, _ = st.columns([0.8, 2.2, 0.8])
    with mid_col:
        with st.container(border=True):
            st.markdown("<h3 style='text-align:center; margin-bottom:4px;'>🪪 ĐĂNG KÝ DANH TÍNH CƯ DÂN</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#94A3B8; font-size:13.5px; margin-bottom:10px;'>Mèo Fin sẽ đồng hành, cổ vũ và gọi tên bạn xuyên suốt thử thách</p>", unsafe_allow_html=True)

            default_input = "" if st.session_state.player_name == "Cư dân FIN-CITY" else st.session_state.player_name
            name_val = st.text_input(
                "Tên của bạn:",
                value=default_input,
                placeholder="Nhập tên của bạn (ví dụ: Minh Khôi, Cá Mập...)",
                label_visibility="collapsed"
            )

            if st.button("🚀 XÁC NHẬN TÊN & XEM LUẬT CHƠI", type="primary", use_container_width=True):
                clean_name = name_val.strip()
                if len(clean_name) == 0:
                    st.warning("⚠️ Bạn hãy nhập tên trước khi tiếp tục nhé!")
                else:
                    st.session_state.player_name = clean_name
                    st.session_state.intro_idx = 0
                    trigger_sfx("confirm")
                    st.session_state.stage = "intro"
                    st.rerun()

# ==============================================================================
# GIAI ĐOẠN 1: GIỚI THIỆU LUẬT CHƠI CÁ NHÂN HÓA THEO TÊN NGƯỜI CHƠI
# ==============================================================================
elif st.session_state.stage == "intro":
    p_name = st.session_state.player_name
    intro_dialogues = [
        (
            "npc_hi",
            f"Rất vui được gặp <span class='hl-orange'>{p_name}</span>! Mình là <span class='hl-blue'>Mèo Fin</span>. Bạn có thể chạm vào mình để đổi biểu cảm, bật <span class='hl-orange'>Đi dạo</span> hoặc vào <span class='hl-blue'>Cửa Hàng</span> sắm phụ kiện cho mình!"
        ),
        (
            "npc_cheer",
            f"Luật chơi dành cho <span class='hl-orange'>{p_name}</span>: Chia tỷ trọng vào 5 kênh đầu tư qua từng vòng. Hãy cảnh giác với <span class='hl-red'>Tin Đồn Giả (Bẫy Úp Bô)</span>, phản xạ nhanh trước <span class='hl-orange'>Cơn Sốt FOMO giữa phiên</span> và dùng <span class='hl-green'>3 Thẻ Quyền Năng</span> đúng lúc!"
        ),
        (
            "npc_rich",
            f"Bạn có thể chọn <span class='hl-blue'>Kịch Bản Đời Thực</span> (Sinh viên vốn 15 triệu hoặc Vượt bão nợ nần) và chia sẻ <span class='hl-orange'>Mã Trận Đấu (FIN-XXXX)</span> để so kèo cùng bạn bè trên cùng một thị trường nha <span class='hl-orange'>{p_name}</span>!"
        )
    ]

    mood, text = intro_dialogues[st.session_state.intro_idx]
    render_interactive_meo_fin(
        mood,
        p_name,
        text,
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id=f"intro_{st.session_state.intro_idx}"
    )

    _, c_btn1, c_btn2, _ = st.columns([0.8, 1.5, 1.5, 0.8])
    if st.session_state.intro_idx < len(intro_dialogues) - 1:
        if c_btn1.button("Tiếp theo ➡️", type="primary", use_container_width=True):
            st.session_state.intro_idx += 1
            st.rerun()
        if c_btn2.button("Bỏ qua luật chơi ⏭️", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()
    else:
        if c_btn1.button(f"🎯 Chọn Chế Độ Ngay, {p_name}!", type="primary", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()
        if c_btn2.button("✏️ Đổi lại tên", use_container_width=True):
            st.session_state.stage = "enter_name"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 2: CHỌN CHẾ ĐỘ (3 MỨC CHUẨN + 2 KỊCH BẢN ĐỜI THỰC + MÃ TRẬN ĐẤU)
# ==============================================================================
elif st.session_state.stage == "select_difficulty":
    p_name = st.session_state.player_name
    st.session_state.world_mood = "neutral"
    render_interactive_meo_fin(
        "npc_cheer",
        p_name,
        f"Nào <span class='hl-orange'>{p_name}</span>, hãy chọn <span class='hl-blue'>Mức Độ Chuẩn</span> hoặc thử sức với <span class='hl-green'>Kịch Bản Đời Thực</span> bên dưới! Nếu muốn so kèo với bạn bè, hãy nhập chung <span class='hl-orange'>Mã Trận Đấu</span> nhé!",
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id="select_diff"
    )

    with st.container(border=True):
        sc1, sc2 = st.columns([1.4, 1.6])
        with sc1:
            st.markdown("#### ⚔️ Mã Trận Đấu Thách Đấu (Seed Code)")
            st.caption("Để trống để tạo mã ngẫu nhiên, hoặc nhập mã của bạn bè (ví dụ: FIN-7749) để chơi cùng 1 thị trường y hệt nhau.")
        with sc2:
            custom_seed_input = st.text_input(
                "Mã trận đấu:",
                value="",
                placeholder="Nhập mã trận đấu (bỏ trống = tạo mã mới tự động)",
                label_visibility="collapsed"
            )

    st.subheader(f"🏆 Chế Độ Tiêu Chuẩn (Vốn 100 Triệu)")
    cols = st.columns(3)
    for idx, (key, cfg) in enumerate(STANDARD_MODES.items()):
        with cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {cfg['name']}")
                st.markdown(f"- 💰 **Vốn ban đầu:** `{fmt_vnd(cfg['capital'])}`")
                st.markdown(f"- 🔄 **Thời gian:** `{cfg['rounds']} vòng đầu tư`")
                st.markdown(f"- 🏆 **Tiền lãi yêu cầu:** `+{fmt_vnd(cfg['target_profit'])}`")
                st.caption(cfg["desc"])
                if st.button(f"Chơi {cfg['name'].split('•')[0].strip()}", key=f"btn_{key}", type="primary", use_container_width=True):
                    start_new_game(key, custom_seed_input)
                    st.rerun()

    st.subheader("🎭 Kịch Bản Nhập Vai Đời Thực")
    r_cols = st.columns(2)
    for idx, (key, cfg) in enumerate(ROLEPLAY_MODES.items()):
        with r_cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {cfg['name']}")
                st.markdown(f"- 💰 **Vốn khởi điểm:** `{fmt_vnd(cfg['capital'])}` &nbsp;•&nbsp; 🔄 `{cfg['rounds']} vòng`")
                st.markdown(f"- 🎯 **Mục tiêu lãi:** `+{fmt_vnd(cfg['target_profit'])}`")
                st.caption(cfg["desc"])
                if st.button(f"Nhập Vai: {cfg['name']}", key=f"btn_{key}", type="primary", use_container_width=True):
                    start_new_game(key, custom_seed_input)
                    st.rerun()

# ==============================================================================
# GIAI ĐOẠN 3A: SỰ KIỆN TÂM LÝ FOMO / CẮT LỖ KHẨN CẤP GIỮA PHIÊN
# ==============================================================================
elif st.session_state.stage == "fomo_event":
    p_name = st.session_state.player_name
    fomo = st.session_state.current_fomo
    pending_alloc = st.session_state.pending_allocations or {a["key"]: a["default_pct"] for a in ASSETS_CONFIG}

    render_interactive_meo_fin(
        "npc_sad",
        p_name,
        f"BÁO ĐỘNG ĐỎ <span class='hl-orange'>{p_name.upper()}</span> ƠI!! Thị trường vừa xuất hiện <span class='hl-red'>biến động bất ngờ ngay giữa phiên</span>! Quyết định của bạn lúc này sẽ xoay chuyển kết quả vòng {st.session_state.current_round}!",
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id=f"fomo_{st.session_state.current_round}"
    )

    st.markdown(
        f"""
        <div class="fomo-card">
            <div style="font-size:12.5px; letter-spacing:1.4px; color:#FDA4AF; font-weight:900;">⚡ TÌNH HUỐNG TÂM LÝ THỊ TRƯỜNG • VÒNG {st.session_state.current_round}</div>
            <div style="font-size:21px; font-weight:900; color:#FFFFFF; margin:6px 0;">{fomo['title']}</div>
            <div style="font-size:15px; color:#FFE4E6; line-height:1.5;">{fomo['desc']}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    fc1, fc2 = st.columns(2)
    with fc1:
        with st.container(border=True):
            st.markdown(f"#### {fomo['opt_a_label']}")
            st.caption(fomo["opt_a_desc"])
            if st.button("🔥 CHỌN GỒNG LỆNH / BẮT ĐÁY", key="btn_fomo_a", type="primary", use_container_width=True):
                st.session_state.fomo_resolved_rounds.append(st.session_state.current_round)
                execute_round_settlement(pending_alloc, fomo_choice="A")

    with fc2:
        with st.container(border=True):
            st.markdown(f"#### {fomo['opt_b_label']}")
            st.caption(fomo["opt_b_desc"])
            if st.button("🛡️ CHỌN CẮT LỖ / KHÓA AN TOÀN", key="btn_fomo_b", use_container_width=True):
                st.session_state.fomo_resolved_rounds.append(st.session_state.current_round)
                execute_round_settlement(pending_alloc, fomo_choice="B")

# ==============================================================================
# GIAI ĐOẠN 3B: ĐANG CHƠI — PHÂN BỔ VỐN + TIN ĐỒN + THẺ QUYỀN NĂNG
# ==============================================================================
elif st.session_state.stage == "playing":
    p_name = st.session_state.player_name
    render_interactive_meo_fin(
        st.session_state.npc_mood,
        p_name,
        st.session_state.npc_msg,
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id=f"round_{st.session_state.current_round}"
    )

    cur_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    cur_profit = cur_cap - init_cap
    target_profit = st.session_state.target_profit

    m1, m2 = st.columns(2)
    m1.metric("🔄 Vòng Hiện Tại", f"Vòng {st.session_state.current_round} / {st.session_state.max_rounds}")
    m2.metric(f"💰 Vốn Của {p_name}", fmt_tr(cur_cap))

    m3, m4 = st.columns(2)
    m3.metric(
        "📈 Tiền Lãi Tích Lũy",
        f"{cur_profit / 1_000_000:+,.2f} triệu",
        delta=f"Mục tiêu: +{target_profit / 1_000_000:,.1f} triệu"
    )
    progress_val = max(0.0, min(1.0, cur_profit / target_profit)) if target_profit > 0 else 1.0
    m4.metric("🎯 Hoàn Thành Chỉ Tiêu", f"{int(progress_val * 100)}%")

    # --- BẢN TIN VĨ MÔ & TIN ĐỒN HÀNH LANG THẬT - GIẢ ---
    scen = st.session_state.scenario
    rumor = st.session_state.current_rumor
    st.markdown(
        f"<div class='news-banner'><b>{scen['headline']}</b><br>"
        f"<span style='color:#CBD5E1;'>💡 Gợi ý vĩ mô: {scen['hint']}</span></div>",
        unsafe_allow_html=True
    )
    st.markdown(
        f"<div class='rumor-banner'><b>📡 TIN ĐỒN HÀNH LANG (FIN-LEAK):</b> {rumor['text']}<br>"
        f"<span style='font-size:12.5px; color:#D8B4FE;'>⚠️ Lưu ý: Tin đồn có thể là Alpha thật hoặc Bẫy Úp Bô — hãy đối chiếu với tin vĩ mô!</span></div>",
        unsafe_allow_html=True
    )

    if st.session_state.get("intel_tip"):
        st.markdown(f"<div class='intel-banner'>{st.session_state.intel_tip}</div>", unsafe_allow_html=True)

    # --- THANH BỘ 3 THẺ QUYỀN NĂNG CHIẾN THUẬT ---
    with st.container(border=True):
        st.markdown("#### 🃏 Bộ Thẻ Quyền Năng (Mỗi thẻ dùng 1 lần/trận)")
        tc1, tc2, tc3 = st.columns(3)

        with tc1:
            used_shield = st.session_state.cards_used.get("shield", False)
            is_active_shield = (st.session_state.active_card == "shield")
            st.markdown("**🛡️ Bảo Hiểm Vốn**")
            st.caption("Chặn mức lỗ tối đa cả danh mục vòng này không vượt quá -5%.")
            if is_active_shield:
                st.success("✨ ĐANG KÍCH HOẠT")
            elif used_shield:
                st.button("Đã sử dụng", key="btn_card_shield_used", disabled=True, use_container_width=True)
            else:
                if st.button("Dùng Bảo Hiểm 🛡️", key="btn_card_shield", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["shield"] = True
                    st.session_state.active_card = "shield"
                    trigger_sfx("card")
                    st.rerun()

        with tc2:
            used_intel = st.session_state.cards_used.get("intel", False)
            st.markdown("**🕵️ Tin Tình Báo**")
            st.caption("Bóc trần Tin Đồn thật/giả & tiết lộ kênh biến động mạnh nhất vòng này.")
            if used_intel:
                st.button("Đã sử dụng", key="btn_card_intel_used", disabled=True, use_container_width=True)
            else:
                if st.button("Dùng Tình Báo 🕵️", key="btn_card_intel", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["intel"] = True
                    outcomes = st.session_state.pre_rolled_outcomes
                    best_k = max(outcomes.keys(), key=lambda x: abs(outcomes[x]["ret_rate"]))
                    info = outcomes[best_k]
                    direction = "TĂNG MẠNH 📈" if info["ret_rate"] >= 0 else "GIẢM SÂU 📉"
                    rumor_status = "✅ TIN THẬT 100%" if rumor["is_real"] else "🚨 BẪY ÚP BÔ (FAKE NEWS) — ĐỪNG MẮC LỪA!"
                    st.session_state.intel_tip = (
                        f"🕵️ <b>MẬT BÁO ĐỘC QUYỀN TỪ MÈO FIN:</b><br>"
                        f"• Tin đồn vòng này là: <b>{rumor_status}</b><br>"
                        f"• Kênh biến động mạnh nhất: <b>{info['name']}</b> chắc chắn sẽ <b>{direction} ({info['ret_rate'] * 100:+.1f}%)</b>!"
                    )
                    trigger_sfx("card")
                    st.rerun()

        with tc3:
            used_lev = st.session_state.cards_used.get("leverage", False)
            is_active_lev = (st.session_state.active_card == "leverage")
            st.markdown("**⚡ Đòn Bẩy x1.5**")
            st.caption("Nhân 1.5 lần biến động (cả lời lẫn lỗ) của kênh tỷ trọng cao nhất.")
            if is_active_lev:
                st.success("⚡ ĐANG KÍCH HOẠT")
            elif used_lev:
                st.button("Đã sử dụng", key="btn_card_lev_used", disabled=True, use_container_width=True)
            else:
                if st.button("Dùng Đòn Bẩy ⚡", key="btn_card_lev", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["leverage"] = True
                    st.session_state.active_card = "leverage"
                    trigger_sfx("card")
                    st.rerun()

    col_left, col_right = st.columns([1.45, 1])

    with col_left:
        with st.container(border=True):
            risk_label_map = {
                "safe": "🛡️ Đô thị 3D: Chế độ Pháo Đài Vàng Kim",
                "balanced": "⚖️ Đô thị 3D: Chế độ Cân Bằng",
                "risky": "🔥 Đô thị 3D: Chế độ Cao Tốc Rủi Ro Cao"
            }
            st.subheader(f"⚖️ Phân Bổ Vốn Vòng {st.session_state.current_round} (Tổng = 100%)")
            st.caption(f"🏙️ {risk_label_map[current_risk_appetite]} • Mã trận: {st.session_state.seed_code}")

            q1, q2, q3 = st.columns(3)
            if q1.button("🛡️ An Toàn", use_container_width=True):
                st.session_state["alloc_bonds"] = 60
                st.session_state["alloc_gold"] = 40
                st.session_state["alloc_stocks"] = 0
                st.session_state["alloc_tech"] = 0
                st.session_state["alloc_crypto"] = 0
                st.rerun()
            if q2.button("⚖️ Cân Bằng", use_container_width=True):
                for a in ASSETS_CONFIG:
                    st.session_state[f"alloc_{a['key']}"] = 20
                st.rerun()
            if q3.button("🔥 Mạo Hiểm", use_container_width=True):
                st.session_state["alloc_bonds"] = 0
                st.session_state["alloc_gold"] = 0
                st.session_state["alloc_stocks"] = 20
                st.session_state["alloc_tech"] = 40
                st.session_state["alloc_crypto"] = 40
                st.rerun()

            st.divider()

            total_pct = 0
            allocations = {}
            for asset in ASSETS_CONFIG:
                k = asset["key"]
                st.markdown(f"**{asset['name']}** `{asset['risk_tag']}`")
                st.caption(asset["desc"])
                pct = st.slider(
                    f"Tỷ trọng {asset['name']} (%)",
                    min_value=0,
                    max_value=100,
                    step=5,
                    key=f"alloc_{k}",
                    label_visibility="collapsed"
                )
                alloc_money = cur_cap * (pct / 100.0)
                st.markdown(f"Tỷ trọng: **{pct}%** (`{fmt_vnd(alloc_money)}`)")
                st.markdown("<hr style='margin: 8px 0; border-color: rgba(148,163,184,0.18);'>", unsafe_allow_html=True)
                total_pct += pct
                allocations[k] = pct

            if total_pct == 100:
                st.success(f"✅ Tổng tỷ trọng: **{total_pct}%** — Sẵn sàng chốt lệnh!")
            elif total_pct < 100:
                st.warning(f"⚠️ Tổng tỷ trọng đang là **{total_pct}%** (Còn thiếu **{100 - total_pct}%**).")
            else:
                st.error(f"❌ Tổng tỷ trọng vượt mức **{total_pct}%** (Thừa **{total_pct - 100}%**, hãy giảm bớt).")

            if st.button(
                f"🎲 CHỐT DANH MỤC VÒNG {st.session_state.current_round}",
                type="primary",
                use_container_width=True,
                disabled=(total_pct != 100)
            ):
                cur_r = st.session_state.current_round
                # Kích hoạt sự kiện tâm lý FOMO / Cắt lỗ ở Vòng 2 và Vòng 4
                if cur_r in (2, 4) and cur_r not in st.session_state.fomo_resolved_rounds:
                    st.session_state.pending_allocations = dict(allocations)
                    trigger_sfx("siren")
                    st.session_state.stage = "fomo_event"
                    st.rerun()
                else:
                    execute_round_settlement(allocations, fomo_choice=None)

    with col_right:
        if st.session_state.last_round_results is not None:
            with st.container(border=True):
                st.subheader(f"🧾 Kết Quả Vòng {st.session_state.current_round - 1}")
                if st.session_state.get("last_rumor_verdict"):
                    st.markdown(f"<div style='font-size:13.5px; margin-bottom:8px; color:#E9D5FF;'>{st.session_state.last_rumor_verdict}</div>", unsafe_allow_html=True)
                for r in st.session_state.last_round_results:
                    if r["Vốn đặt"] > 0:
                        color = "#34D399" if r["Lời / Lỗ"] >= 0 else "#F87171"
                        pct_txt = f"{r['Biến động']:+.1f}% " if r["Biến động"] != 0 else ""
                        st.markdown(
                            f"**{r['Danh mục']}** ({r['Tỷ trọng']}): "
                            f"<span style='color:{color}; font-weight:800;'>{pct_txt}({r['Lời / Lỗ']:+,.0f} đ)</span>",
                            unsafe_allow_html=True
                        )

        with st.container(border=True):
            st.subheader("📊 Hành Trình Vốn & Mục Tiêu")
            df_hist = pd.DataFrame(st.session_state.history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Tổng vốn (triệu)"],
                mode="lines+markers",
                name=f"Vốn của {p_name}",
                line=dict(color="#38BDF8", width=3.5),
                marker=dict(size=8)
            ))
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Mục tiêu (triệu)"],
                mode="lines",
                name="Mốc thắng",
                line=dict(color="#FBBF24", dash="dash", width=2.5)
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15,23,42,0.45)",
                font=dict(color="#F8FAFC"),
                height=230,
                margin=dict(l=8, r=8, t=8, b=8),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig, use_container_width=True)

        if st.button("🔄 Đổi chế độ / Nhập mã trận đấu khác", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 4: TỔNG KẾT — DANH HIỆU + MÃ THÁCH ĐẤU + HỆ ĐẦU TƯ + BXH CÁ MẬP
# ==============================================================================
elif st.session_state.stage == "gameover":
    p_name = st.session_state.player_name
    final_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    final_profit = final_cap - init_cap
    roi_pct = (final_profit / max(1, init_cap)) * 100.0
    target_profit = st.session_state.target_profit
    diff_cfg = ALL_MODES[st.session_state.diff_key]
    is_victory = final_profit >= target_profit

    archetype = analyze_investment_archetype(st.session_state.alloc_history)
    match_token = f"{st.session_state.match_counter}_{st.session_state.seed_code}"
    if st.session_state.get("reward_granted_token") != match_token:
        earned_fc = max(5, int(max(0, roi_pct) * 0.75) + (25 if is_victory else 5))
        st.session_state.fin_coins += earned_fc
        st.session_state.last_earned_fc = earned_fc
        st.session_state.reward_granted_token = match_token
        record_to_leaderboard(p_name, archetype["title"], diff_cfg["name"], final_profit, roi_pct)

    earned_fc = st.session_state.get("last_earned_fc", 10)

    if is_victory:
        st.session_state.world_mood = "win"
        st.balloons()
        earned_title = "💎 ĐẾ VƯƠNG ĐẦU TƯ PHỐ FIN-CITY" if final_profit >= target_profit * 1.6 else diff_cfg["win_title"]

        render_interactive_meo_fin(
            "npc_rich",
            p_name,
            f"CHÚC MỪNG <span class='hl-orange'>{p_name.upper()}</span>! Bạn lãi <span class='hl-green'>+{fmt_tr(final_profit)}</span> ({roi_pct:+.1f}%), "
            f"nhận thưởng <span class='hl-orange'>+{earned_fc} 🪙 FinCoin</span>! Gửi mã <span class='hl-blue'>{st.session_state.seed_code}</span> cho bạn bè xem ai thắng được bạn nhé!",
            equipped_items=st.session_state.equipped_accessories,
            sound_enabled=st.session_state.sound_enabled,
            dialogue_id="win_dlg"
        )

        st.markdown(
            f"""
            <div class="win-banner">
                <div style="font-size:13px; letter-spacing:1.5px; color:#A7F3D0; font-weight:800;">🏆 CHỨNG NHẬN DANH HIỆU • {p_name.upper()}</div>
                <div style="font-size:24px; font-weight:900; color:#FBBF24; margin:6px 0;">{earned_title}</div>
                <div style="font-size:14.5px; color:#F8FAFC;">
                    Tổng vốn: <b>{fmt_vnd(final_cap)}</b> • Lãi: <b>+{fmt_vnd(final_profit)} ({roi_pct:+.1f}%)</b> • Thưởng: <b style="color:#FDE047;">+{earned_fc} 🪙 FC</b>
                </div>
                <div style="margin-top:8px; font-size:13.5px; color:#E9D5FF;">
                    ⚔️ Mã Trận Đấu Thách Đấu Bạn Bè: <span class="seed-badge">{st.session_state.seed_code}</span> ({diff_cfg['name']})
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.session_state.world_mood = "lose"
        shortfall = target_profit - final_profit
        render_interactive_meo_fin(
            "npc_sad",
            p_name,
            f"Tiếc quá <span class='hl-orange'>{p_name}</span> ơi... Bạn còn thiếu <span class='hl-red'>{fmt_tr(shortfall)}</span> so với mục tiêu, "
            f"nhưng mình vẫn tặng bạn <span class='hl-orange'>+{earned_fc} 🪙 FinCoin</span> khích lệ! Bạn có thể bấm <span class='hl-blue'>Đấu Lại Đúng Mã Này</span> để phục thù nhé!",
            equipped_items=st.session_state.equipped_accessories,
            sound_enabled=st.session_state.sound_enabled,
            dialogue_id="lose_dlg"
        )

        st.markdown(
            f"""
            <div class="lose-banner">
                <div style="font-size:22px; font-weight:900; color:#FCA5A5;">💥 {p_name.upper()} CHƯA ĐẠT MỤC TIÊU</div>
                <p style="font-size:14.5px; color:#FEE2E2; margin-top:6px;">
                    Yêu cầu: <b>+{fmt_vnd(target_profit)}</b> • Kết quả: <b>{final_profit:+,.0f} đ ({roi_pct:+.1f}%)</b> • Thưởng khích lệ: <b style="color:#FDE047;">+{earned_fc} 🪙 FC</b>
                </p>
                <div style="margin-top:6px; font-size:13.5px; color:#E9D5FF;">
                    ⚔️ Mã Trận Đấu: <span class="seed-badge">{st.session_state.seed_code}</span> ({diff_cfg['name']})
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    col_arch, col_lb = st.columns([1.05, 1.25])

    with col_arch:
        st.markdown(
            f"""
            <div class="archetype-box">
                <div style="font-size:12px; letter-spacing:1.2px; color:#D8B4FE; font-weight:800;">🧬 HỒ SƠ TÍNH CÁCH TÀI CHÍNH</div>
                <div style="font-size:21px; font-weight:900; color:#FBBF24; margin:5px 0;">{archetype['title']}</div>
                <div style="font-size:14px; color:#E2E8F0; font-style:italic; margin-bottom:8px;">"{archetype['tagline']}"</div>
                <div style="font-size:13.5px; color:#CBD5E1; line-height:1.5;">
                    ✅ <b>Điểm mạnh:</b> {archetype['strength']}<br>
                    💡 <b>Lời khuyên từ Mèo Fin:</b> {archetype['advice']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):
            st.subheader(f"📈 Biểu Đồ Vốn Của {p_name}")
            df_hist = pd.DataFrame(st.session_state.history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Tổng vốn (triệu)"],
                mode="lines+markers",
                name=f"Vốn của {p_name}",
                line=dict(color="#34D399" if is_victory else "#F87171", width=3.5)
            ))
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Mục tiêu (triệu)"],
                mode="lines",
                name="Mục tiêu yêu cầu",
                line=dict(color="#FBBF24", dash="dash", width=2.5)
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15,23,42,0.45)",
                font=dict(color="#F8FAFC"),
                height=205,
                margin=dict(l=8, r=8, t=8, b=8)
            )
            st.plotly_chart(fig, use_container_width=True)

    with col_lb:
        with st.container(border=True):
            st.subheader("🏆 Bảng Xếp Hạng Cá Mập (Top ROI %)")
            board = get_global_leaderboard()
            medals = ["🥇", "🥈", "🥉"]
            lb_rows = []
            for i, entry in enumerate(board[:8]):
                rank_str = medals[i] if i < 3 else f"#{i + 1}"
                is_me = (entry["name"].lower() == p_name.lower())
                lb_rows.append({
                    "Hạng": rank_str,
                    "Nhà Đầu Tư": f"⭐ {entry['name']}" if is_me else entry["name"],
                    "Hệ Đầu Tư": entry["archetype"],
                    "Chế Độ": entry["diff"],
                    "ROI": f"{entry['roi']:+.1f}%"
                })
            st.dataframe(pd.DataFrame(lb_rows), use_container_width=True, hide_index=True, height=330)

    b1, b2, b3 = st.columns([1.3, 1.3, 1.1])
    if b1.button("🔁 CHƠI TRẬN MỚI (MÃ MỚI)", type="primary", use_container_width=True):
        start_new_game(st.session_state.diff_key, "")
        st.rerun()
    if b2.button(f"⚔️ ĐẤU LẠI MÃ {st.session_state.seed_code}", use_container_width=True):
        start_new_game(st.session_state.diff_key, st.session_state.seed_code)
        st.rerun()
    if b3.button("🎯 ĐỔI CHẾ ĐỘ / NHẬP MÃ", use_container_width=True):
        st.session_state.stage = "select_difficulty"
        st.rerun()
