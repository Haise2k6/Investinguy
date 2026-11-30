import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
import random
import base64
from pathlib import Path

# --- CẤU HÌNH TRANG ---
st.set_page_config(
    page_title="FIN-CITY 2077 | Thử Thách Phân Bổ Vốn",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CSS TỔNG THỂ ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600;800&family=Nunito:wght@600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
    background-color: #0B1120;
    color: #F8FAFC;
}

.stApp {
    background: radial-gradient(circle at 20% 0%, #1E293B 0%, #0B1120 65%);
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* Thẻ chỉ số HUD */
div[data-testid="stMetric"] {
    background: #131C31;
    border: 1.5px solid rgba(56, 189, 248, 0.28);
    border-radius: 18px;
    padding: 14px 18px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
}
div[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 800 !important;
    color: #38BDF8 !important;
    font-size: 1.45rem !important;
}
div[data-testid="stMetricLabel"] {
    color: #94A3B8 !important;
    font-weight: 700 !important;
}

/* Khung thẻ nội dung */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #111827 !important;
    border: 1px solid rgba(148, 163, 184, 0.2) !important;
    border-radius: 20px !important;
}

/* Nút bấm nổi bật */
.stButton > button {
    border-radius: 14px !important;
    font-family: 'Nunito', sans-serif !important;
    font-weight: 800 !important;
    font-size: 15px !important;
    padding: 10px 18px !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(56, 189, 248, 0.35);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #F59E0B 0%, #EA580C 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
}

/* Hộp bản tin thị trường */
.news-banner {
    background: linear-gradient(135deg, rgba(14, 165, 233, 0.14) 0%, rgba(99, 102, 241, 0.14) 100%);
    border: 1.5px solid #38BDF8;
    border-radius: 16px;
    padding: 14px 18px;
    margin: 8px 0 14px 0;
    font-size: 15px;
}

/* Khung thua cuộc / chơi lại */
.lose-banner {
    background: linear-gradient(135deg, #450A0A 0%, #7F1D1D 100%);
    border: 2px solid #F87171;
    border-radius: 22px;
    padding: 24px;
    text-align: center;
    margin: 14px 0;
    box-shadow: 0 10px 30px rgba(239, 68, 68, 0.3);
}

/* Khung chiến thắng / danh hiệu */
.win-banner {
    background: linear-gradient(135deg, #064E3B 0%, #1E3A8A 100%);
    border: 2px solid #FBBF24;
    border-radius: 22px;
    padding: 24px;
    text-align: center;
    margin: 14px 0;
    box-shadow: 0 10px 35px rgba(251, 191, 36, 0.3);
}
</style>
""", unsafe_allow_html=True)

# --- HÀM FORMAT TIỀN TỆ ---
def fmt_vnd(val):
    return f"{val:,.0f} đ"

def fmt_tr(val):
    return f"{val / 1_000_000:,.2f} triệu"

# --- ĐỌC ẢNH MÈO FIN TỪ THƯ MỤC ASSETS ---
def get_npc_base64(base_name):
    assets_dir = Path(__file__).parent / "assets"
    for ext in [".png", ".PNG", ".jpg", ".jpeg", ".webp"]:
        img_path = assets_dir / f"{base_name}{ext}"
        if img_path.exists():
            mime = "image/jpeg" if ext.lower() in [".jpg", ".jpeg"] else "image/png"
            b64 = base64.b64encode(img_path.read_bytes()).decode()
            return f"data:{mime};base64,{b64}"
    return ""

# --- COMPONENT HỘP THOẠI KIỂU ANIMAL CROSSING + CHẠY CHỮ ---
def render_ac_dialogue(npc_mood, speaker_name, message_html, dialogue_id="dlg_0"):
    img_src = get_npc_base64(npc_mood)
    if img_src:
        avatar_html = f'<img src="{img_src}" class="cat-avatar" alt="{speaker_name}"/>'
    else:
        avatar_html = '<div class="cat-fallback">🐱</div>'

    safe_msg = message_html.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")

    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background: transparent;
            font-family: 'Nunito', sans-serif;
            overflow: hidden;
            padding: 8px 6px 14px 6px;
        }}
        .stage {{
            display: flex;
            align-items: center;
            gap: 18px;
            max-width: 1100px;
            margin: 0 auto;
        }}
        @keyframes catBob {{
            0%, 100% {{ transform: translateY(0px) rotate(0deg); }}
            50% {{ transform: translateY(-7px) rotate(1.5deg); }}
        }}
        .cat-wrap {{
            flex-shrink: 0;
            width: 128px;
            height: 128px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: radial-gradient(circle, rgba(56,189,248,0.22) 0%, rgba(15,23,42,0) 72%);
            border-radius: 50%;
        }}
        .cat-avatar {{
            width: 120px;
            height: 120px;
            object-fit: contain;
            animation: catBob 2.4s ease-in-out infinite;
            filter: drop-shadow(0 8px 14px rgba(0,0,0,0.45));
        }}
        .cat-fallback {{
            font-size: 76px;
            animation: catBob 2.4s ease-in-out infinite;
        }}
        .bubble-container {{
            position: relative;
            flex: 1;
            margin-top: 12px;
            cursor: pointer;
        }}
        .name-pill {{
            position: absolute;
            top: -15px;
            left: 26px;
            background: #92400E;
            color: #FEF3C7;
            font-size: 14px;
            font-weight: 900;
            padding: 4px 18px;
            border-radius: 999px;
            letter-spacing: 0.4px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.25);
            z-index: 2;
            border: 2px solid #F59E0B;
        }}
        .speech-box {{
            background: #FFFBEB;
            color: #451A03;
            border-radius: 34px;
            padding: 24px 30px 22px 30px;
            min-height: 108px;
            display: flex;
            align-items: center;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35), inset 0 -4px 0 #FDE68A;
            border: 3px solid #FDE68A;
            position: relative;
        }}
        .speech-text {{
            font-size: 18px;
            font-weight: 800;
            line-height: 1.5;
            color: #451A03;
        }}
        .hl-blue {{ color: #0284C7; font-weight: 900; }}
        .hl-orange {{ color: #D97706; font-weight: 900; }}
        .hl-red {{ color: #DC2626; font-weight: 900; }}
        .hl-green {{ color: #059669; font-weight: 900; }}
        @keyframes triBounce {{
            0%, 100% {{ transform: translateX(-50%) translateY(0px); }}
            50% {{ transform: translateX(-50%) translateY(5px); }}
        }}
        .next-indicator {{
            position: absolute;
            bottom: -11px;
            left: 50%;
            transform: translateX(-50%);
            width: 0;
            height: 0;
            border-left: 11px solid transparent;
            border-right: 11px solid transparent;
            border-top: 13px solid #F59E0B;
            animation: triBounce 0.9s ease-in-out infinite;
        }}
        .skip-hint {{
            position: absolute;
            right: 22px;
            bottom: 8px;
            font-size: 11px;
            color: #B45309;
            opacity: 0.75;
            font-weight: 700;
        }}
    </style>
    </head>
    <body>
        <div class="stage">
            <div class="cat-wrap">{avatar_html}</div>
            <div class="bubble-container" id="box-{dialogue_id}" title="Bấm vào khung để hiện nhanh toàn bộ chữ">
                <div class="name-pill">{speaker_name}</div>
                <div class="speech-box">
                    <div class="speech-text" id="txt-{dialogue_id}"></div>
                    <div class="skip-hint">Bấm để hiện nhanh ▸</div>
                    <div class="next-indicator"></div>
                </div>
            </div>
        </div>

        <script>
            (function() {{
                const fullHtml = `{safe_msg}`;
                const target = document.getElementById("txt-{dialogue_id}");
                const box = document.getElementById("box-{dialogue_id}");
                const tokens = fullHtml.match(/(<[^>]+>|[^<])/g) || [];
                let idx = 0;
                let current = "";
                let finished = false;

                const timer = setInterval(() => {{
                    if (idx >= tokens.length) {{
                        clearInterval(timer);
                        finished = true;
                        return;
                    }}
                    current += tokens[idx];
                    idx++;
                    while (idx < tokens.length && tokens[idx].startsWith("<")) {{
                        current += tokens[idx];
                        idx++;
                    }}
                    target.innerHTML = current;
                }}, 22);

                box.addEventListener("click", () => {{
                    if (!finished) {{
                        clearInterval(timer);
                        target.innerHTML = fullHtml;
                        finished = true;
                    }}
                }});
            }})();
        </script>
    </body>
    </html>
    """
    components.html(html_code, height=175)

# --- DỮ LIỆU CẤU HÌNH 3 MỨC ĐỘ ---
DIFFICULTIES = {
    "easy": {
        "name": "🟢 DỄ • Tập Sự Phố Wall",
        "capital": 100_000_000,
        "rounds": 8,
        "target_profit": 25_000_000,
        "desc": "8 vòng đầu tư • Mục tiêu lãi +25 triệu (Tổng ≥ 125 triệu). Thời gian rộng rãi để làm quen quy luật rủi ro – lợi nhuận.",
        "win_title": "🌟 NHÀ ĐẦU TƯ TRIỂN VỌNG",
    },
    "medium": {
        "name": "🟡 TRUNG BÌNH • Chiến Lược Gia",
        "capital": 100_000_000,
        "rounds": 6,
        "target_profit": 40_000_000,
        "desc": "6 vòng đầu tư • Mục tiêu lãi +40 triệu (Tổng ≥ 140 triệu). Cần kết hợp danh mục an toàn và tăng trưởng hợp lý.",
        "win_title": "🦁 BẬC THẦY PHÂN BỔ VỐN",
    },
    "hard": {
        "name": "🔴 KHÓ • Cá Mập Tài Chính",
        "capital": 100_000_000,
        "rounds": 5,
        "target_profit": 65_000_000,
        "desc": "5 vòng đầu tư • Mục tiêu lãi +65 triệu (Tổng ≥ 165 triệu). Áp lực cực căng! Phải dám phân bổ vào tài sản rủi ro cao đúng thời điểm.",
        "win_title": "👑 HUYỀN THOẠI PHỐ TÀI CHÍNH",
    }
}

# --- CẤU HÌNH 5 DANH MỤC ĐẦU TƯ SÁT THỰC TẾ ---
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

# --- KHỞI TẠO SESSION STATE ---
if "stage" not in st.session_state:
    st.session_state.stage = "intro"
if "intro_idx" not in st.session_state:
    st.session_state.intro_idx = 0

def start_new_game(diff_key):
    cfg = DIFFICULTIES[diff_key]
    st.session_state.diff_key = diff_key
    st.session_state.diff_name = cfg["name"]
    st.session_state.initial_capital = cfg["capital"]
    st.session_state.current_capital = cfg["capital"]
    st.session_state.max_rounds = cfg["rounds"]
    st.session_state.target_profit = cfg["target_profit"]
    st.session_state.current_round = 1
    st.session_state.scenario = random.choice(MARKET_SCENARIOS)
    st.session_state.last_round_results = None
    st.session_state.npc_mood = "npc_hi"
    st.session_state.npc_msg = (
        f"Chào mừng bạn đến với thử thách <span class='hl-orange'>{cfg['name']}</span>! "
        f"Bạn có <span class='hl-blue'>{fmt_tr(cfg['capital'])}</span> và <span class='hl-blue'>{cfg['rounds']} vòng</span> "
        f"để kiếm ít nhất <span class='hl-green'>+{fmt_tr(cfg['target_profit'])}</span> tiền lãi. Hãy phân bổ tỷ trọng đầu tư bên dưới nhé!"
    )
    st.session_state.history = [{
        "Vòng": 0,
        "Tổng vốn (triệu)": round(cfg["capital"] / 1_000_000, 2),
        "Mục tiêu (triệu)": round((cfg["capital"] + cfg["target_profit"]) / 1_000_000, 2)
    }]
    for asset in ASSETS_CONFIG:
        st.session_state[f"alloc_{asset['key']}"] = asset["default_pct"]
    st.session_state.stage = "playing"

# ==============================================================================
# GIAI ĐOẠN 1: MÈO FIN HƯỚNG DẪN NGƯỜI CHƠI MỚI
# ==============================================================================
if st.session_state.stage == "intro":
    intro_dialogues = [
        (
            "npc_hi",
            "Chào mừng bạn đến với <span class='hl-blue'>FIN-CITY 2077</span>! Mình là <span class='hl-orange'>Mèo Fin</span> — người đồng hành tài chính của bạn tại thế giới này."
        ),
        (
            "npc_hi",
            "Luật chơi rất đơn giản: Sau khi chọn <span class='hl-orange'>mức độ thử thách</span>, bạn sẽ được cấp vốn và tự do chia tiền vào <span class='hl-blue'>Trái phiếu, Vàng, Cổ phiếu, Startup và Crypto</span> qua từng vòng."
        ),
        (
            "npc_rich",
            "Danh mục <span class='hl-red'>rủi ro càng cao</span> thì tỷ lệ thua càng lớn, nhưng khi thắng lợi nhuận sẽ <span class='hl-green'>bứt phá vượt trội</span>! Hãy vượt qua chỉ tiêu tiền lãi để nhận danh hiệu nhé!"
        )
    ]

    mood, text = intro_dialogues[st.session_state.intro_idx]
    render_ac_dialogue(mood, "Mèo Fin", text, dialogue_id=f"intro_{st.session_state.intro_idx}")

    st.write("")
    c_space1, c_btn1, c_btn2, c_space2 = st.columns([1.2, 1.5, 1.5, 1.2])
    if st.session_state.intro_idx < len(intro_dialogues) - 1:
        if c_btn1.button("Tiếp theo ➡️", type="primary", use_container_width=True):
            st.session_state.intro_idx += 1
            st.rerun()
        if c_btn2.button("Bỏ qua hướng dẫn ⏭️", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()
    else:
        if c_btn1.button("🚀 Chọn Mức Độ Chơi Ngay!", type="primary", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 2: CHỌN 3 MỨC ĐỘ (DỄ - TRUNG BÌNH - KHÓ)
# ==============================================================================
elif st.session_state.stage == "select_difficulty":
    render_ac_dialogue(
        "npc_hi",
        "Mèo Fin",
        "Hãy chọn <span class='hl-orange'>cấp độ thử thách</span> phù hợp với bản lĩnh của bạn! Độ khó càng cao, số vòng càng ít và <span class='hl-red'>mục tiêu tiền lãi</span> càng khốc liệt đó nha!",
        dialogue_id="select_diff"
    )

    st.subheader("🎯 Chọn Mức Độ Thử Thách")
    cols = st.columns(3)
    for idx, (key, cfg) in enumerate(DIFFICULTIES.items()):
        with cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {cfg['name']}")
                st.markdown(f"- 💰 **Vốn cấp ban đầu:** `{fmt_vnd(cfg['capital'])}`")
                st.markdown(f"- 🔄 **Thời gian:** `{cfg['rounds']} vòng đầu tư`")
                st.markdown(f"- 🏆 **Tiền lãi yêu cầu:** `+{fmt_vnd(cfg['target_profit'])}`")
                st.caption(cfg["desc"])
                st.write("")
                if st.button(f"Chọn mức {cfg['name'].split('•')[0].strip()}", key=f"btn_{key}", type="primary", use_container_width=True):
                    start_new_game(key)
                    st.rerun()

# ==============================================================================
# GIAI ĐOẠN 3: ĐANG CHƠI — PHÂN BỔ VỐN THEO TỪNG VÒNG
# ==============================================================================
elif st.session_state.stage == "playing":
    render_ac_dialogue(
        st.session_state.npc_mood,
        "Mèo Fin",
        st.session_state.npc_msg,
        dialogue_id=f"round_{st.session_state.current_round}"
    )

    cur_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    cur_profit = cur_cap - init_cap
    target_profit = st.session_state.target_profit

    # Thanh chỉ số tổng quan
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🔄 Vòng Hiện Tại", f"Vòng {st.session_state.current_round} / {st.session_state.max_rounds}")
    m2.metric("💰 Tổng Vốn Hiện Có", fmt_tr(cur_cap))
    m3.metric(
        "📈 Tiền Lãi Tích Lũy",
        f"{cur_profit / 1_000_000:+,.2f} triệu",
        delta=f"Mục tiêu: +{target_profit / 1_000_000:,.0f} triệu"
    )
    progress_val = max(0.0, min(1.0, cur_profit / target_profit)) if target_profit > 0 else 1.0
    m4.metric("🎯 Hoàn Thành Chỉ Tiêu", f"{int(progress_val * 100)}%")

    # Bản tin thị trường vòng hiện tại
    scen = st.session_state.scenario
    st.markdown(
        f"<div class='news-banner'><b>{scen['headline']}</b><br>"
        f"<span style='color:#94A3B8;'>💡 Gợi ý phân tích: {scen['hint']}</span></div>",
        unsafe_allow_html=True
    )

    col_left, col_right = st.columns([1.45, 1])

    with col_left:
        with st.container(border=True):
            st.subheader(f"⚖️ Phân Bổ Danh Mục Vòng {st.session_state.current_round} (Tổng phải bằng 100%)")

            # Nút hỗ trợ chia nhanh
            q1, q2, q3 = st.columns(3)
            if q1.button("🛡️ An Toàn (60% Trái phiếu / 40% Vàng)", use_container_width=True):
                st.session_state["alloc_bonds"] = 60
                st.session_state["alloc_gold"] = 40
                st.session_state["alloc_stocks"] = 0
                st.session_state["alloc_tech"] = 0
                st.session_state["alloc_crypto"] = 0
                st.rerun()
            if q2.button("⚖️ Cân Bằng (20% mỗi kênh)", use_container_width=True):
                for a in ASSETS_CONFIG:
                    st.session_state[f"alloc_{a['key']}"] = 20
                st.rerun()
            if q3.button("🔥 Mạo Hiểm (40% Tech / 40% Crypto / 20% VN30)", use_container_width=True):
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
                c_info, c_slider = st.columns([1.15, 1.35])
                with c_info:
                    st.markdown(f"**{asset['name']}** `{asset['risk_tag']}`")
                    st.caption(asset["desc"])
                with c_slider:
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
                total_pct += pct
                allocations[k] = pct

            st.divider()
            if total_pct == 100:
                st.success(f"✅ Tổng tỷ trọng phân bổ: **{total_pct}%** — Sẵn sàng chốt lệnh!")
            elif total_pct < 100:
                st.warning(f"⚠️ Tổng tỷ trọng đang là **{total_pct}%** (Còn thiếu **{100 - total_pct}%** chưa phân bổ).")
            else:
                st.error(f"❌ Tổng tỷ trọng đang vượt mức **{total_pct}%** (Thừa **{total_pct - 100}%**, hãy giảm bớt).")

            if st.button(
                f"🎲 CHỐT DANH MỤC & MỞ KẾT QUẢ VÒNG {st.session_state.current_round}",
                type="primary",
                use_container_width=True,
                disabled=(total_pct != 100)
            ):
                # Tính toán kết quả vòng dựa trên xác suất thực tế + tác động bản tin
                round_results = []
                new_capital = 0.0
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

                    eff_prob = max(0.10, min(0.96, asset["win_prob"] + scen["prob_shift"].get(k, 0.0)))
                    is_win = random.random() < eff_prob
                    if is_win:
                        ret_rate = random.uniform(*asset["win_range"])
                    else:
                        ret_rate = random.uniform(*asset["lose_range"])

                    end_val = max(0.0, invested * (1 + ret_rate))
                    pnl = end_val - invested
                    new_capital += end_val

                    round_results.append({
                        "Danh mục": asset["name"],
                        "Tỷ trọng": f"{pct}%",
                        "Vốn đặt": invested,
                        "Biến động": ret_rate * 100,
                        "Lời / Lỗ": pnl
                    })

                round_pnl = new_capital - cur_cap
                st.session_state.current_capital = new_capital
                st.session_state.last_round_results = round_results
                st.session_state.history.append({
                    "Vòng": st.session_state.current_round,
                    "Tổng vốn (triệu)": round(new_capital / 1_000_000, 2),
                    "Mục tiêu (triệu)": round((init_cap + target_profit) / 1_000_000, 2)
                })

                # Kiểm tra điều kiện kết thúc (hết vòng hoặc cháy sạch vốn)
                if st.session_state.current_round >= st.session_state.max_rounds or new_capital <= 1_000_000:
                    st.session_state.stage = "gameover"
                    st.rerun()
                else:
                    st.session_state.current_round += 1
                    st.session_state.scenario = random.choice(MARKET_SCENARIOS)
                    if round_pnl >= 0:
                        st.session_state.npc_mood = "npc_rich" if round_pnl >= init_cap * 0.12 else "npc_hi"
                        st.session_state.npc_msg = (
                            f"Tuyệt vời! Vòng vừa rồi danh mục của bạn lãi <span class='hl-green'>+{fmt_vnd(round_pnl)}</span>! "
                            f"Tổng lãi hiện tại là <span class='hl-blue'>{fmt_tr(new_capital - init_cap)}</span> / mục tiêu <span class='hl-orange'>{fmt_tr(target_profit)}</span>. Tiếp tục vòng {st.session_state.current_round} nào!"
                        )
                    else:
                        st.session_state.npc_mood = "npc_warn"
                        st.session_state.npc_msg = (
                            f"Ối! Thị trường vừa quay xe khiến bạn lỗ <span class='hl-red'>{fmt_vnd(round_pnl)}</span> ở vòng trước. "
                            f"Đừng nản, hãy điều chỉnh lại tỷ trọng an toàn hoặc gỡ lại ở vòng {st.session_state.current_round}!"
                        )
                    st.rerun()

    with col_right:
        # Biểu đồ tiến độ vốn so với mục tiêu
        with st.container(border=True):
            st.subheader("📊 Hành Trình Vốn & Mục Tiêu")
            df_hist = pd.DataFrame(st.session_state.history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Tổng vốn (triệu)"],
                mode="lines+markers",
                name="Tổng vốn của bạn",
                line=dict(color="#38BDF8", width=3.5),
                marker=dict(size=9)
            ))
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Mục tiêu (triệu)"],
                mode="lines",
                name="Mốc chiến thắng",
                line=dict(color="#FBBF24", dash="dash", width=2.5)
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15,23,42,0.55)",
                font=dict(color="#F8FAFC"),
                height=260,
                margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig, use_container_width=True)

        # Kết quả chi tiết vòng vừa qua
        if st.session_state.last_round_results is not None:
            with st.container(border=True):
                st.subheader(f"🧾 Kết Quả Chi Tiết Vòng {st.session_state.current_round - 1}")
                for r in st.session_state.last_round_results:
                    if r["Vốn đặt"] > 0:
                        color = "#34D399" if r["Lời / Lỗ"] >= 0 else "#F87171"
                        st.markdown(
                            f"**{r['Danh mục']}** ({r['Tỷ trọng']}): "
                            f"<span style='color:{color}; font-weight:800;'>{r['Biến động']:+.1f}% ({r['Lời / Lỗ']:+,.0f} đ)</span>",
                            unsafe_allow_html=True
                        )

        if st.button("🔄 Đổi mức độ / Chơi lại từ đầu", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 4: TỔNG KẾT — THẮNG NHẬN DANH HIỆU / THUA HIỆN KHUNG CHƠI LẠI
# ==============================================================================
elif st.session_state.stage == "gameover":
    final_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    final_profit = final_cap - init_cap
    target_profit = st.session_state.target_profit
    diff_cfg = DIFFICULTIES[st.session_state.diff_key]
    is_victory = final_profit >= target_profit

    if is_victory:
        st.balloons()
        # Danh hiệu thưởng thêm nếu vượt xa mục tiêu
        if final_profit >= target_profit * 1.6:
            earned_title = "💎 ĐẾ VƯƠNG ĐẦU TƯ PHỐ FIN-CITY"
        else:
            earned_title = diff_cfg["win_title"]

        render_ac_dialogue(
            "npc_rich",
            "Mèo Fin",
            f"CHÚC MỪNG CHIẾN THẮNG! Bạn đã đạt tiền lãi <span class='hl-green'>+{fmt_tr(final_profit)}</span> "
            f"(vượt mốc <span class='hl-blue'>+{fmt_tr(target_profit)}</span>) và chính thức mở khóa danh hiệu <span class='hl-orange'>{earned_title}</span>!",
            dialogue_id="win_dlg"
        )

        st.markdown(
            f"""
            <div class="win-banner">
                <div style="font-size:14px; letter-spacing:2px; color:#A7F3D0; font-weight:800;">🏆 CHỨNG NHẬN DANH HIỆU CHÍNH THỨC</div>
                <div style="font-size:32px; font-weight:900; color:#FBBF24; margin:10px 0;">{earned_title}</div>
                <div style="font-size:17px; color:#F8FAFC;">
                    Mức độ: <b>{diff_cfg['name']}</b> • Tổng vốn cuối kỳ: <b>{fmt_vnd(final_cap)}</b> • Tiền lãi ròng: <b>+{fmt_vnd(final_profit)}</b>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        shortfall = target_profit - final_profit
        render_ac_dialogue(
            "npc_warn",
            "Mèo Fin",
            f"Tiếc quá! Sau {st.session_state.max_rounds} vòng, tiền lãi của bạn là <span class='hl-orange'>{final_profit / 1_000_000:+,.2f} triệu</span>, "
            f"vẫn còn thiếu <span class='hl-red'>{fmt_tr(shortfall)}</span> so với mục tiêu. Đừng bỏ cuộc, bấm <span class='hl-blue'>Chơi Lại</span> để phục thù nào!",
            dialogue_id="lose_dlg"
        )

        st.markdown(
            f"""
            <div class="lose-banner">
                <div style="font-size:28px; font-weight:900; color:#FCA5A5;">💥 CHƯA ĐẠT MỤC TIÊU LỢI NHUẬN</div>
                <p style="font-size:16px; color:#FEE2E2; margin-top:8px;">
                    Bạn cần đạt lãi tối thiểu <b>+{fmt_vnd(target_profit)}</b> nhưng kết thúc ở mức <b>{final_profit:+,.0f} đ</b>.<br>
                    Hãy thử điều chỉnh lại tỷ trọng giữa các kênh an toàn và bứt phá để chiến thắng nhé!
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Hiển thị biểu đồ tổng kết & bảng kết quả vòng cuối
    c_chart, c_last = st.columns([1.4, 1])
    with c_chart:
        with st.container(border=True):
            st.subheader("📈 Biểu Đồ Biến Động Vốn Toàn Trận")
            df_hist = pd.DataFrame(st.session_state.history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Tổng vốn (triệu)"],
                mode="lines+markers",
                name="Tổng vốn",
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
                plot_bgcolor="rgba(15,23,42,0.55)",
                font=dict(color="#F8FAFC"),
                height=280,
                margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)

    with c_last:
        if st.session_state.last_round_results is not None:
            with st.container(border=True):
                st.subheader("🧾 Kết Quả Vòng Cuối Cùng")
                for r in st.session_state.last_round_results:
                    if r["Vốn đặt"] > 0:
                        color = "#34D399" if r["Lời / Lỗ"] >= 0 else "#F87171"
                        st.markdown(
                            f"**{r['Danh mục']}** ({r['Tỷ trọng']}): "
                            f"<span style='color:{color}; font-weight:800;'>{r['Biến động']:+.1f}% ({r['Lời / Lỗ']:+,.0f} đ)</span>",
                            unsafe_allow_html=True
                        )

    # Vòng lặp chơi lại
    b1, b2 = st.columns(2)
    if b1.button("🔁 CHƠI LẠI MỨC NÀY NGAY", type="primary", use_container_width=True):
        start_new_game(st.session_state.diff_key)
        st.rerun()
    if b2.button("🎯 ĐỔI MỨC ĐỘ KHÁC", use_container_width=True):
        st.session_state.stage = "select_difficulty"
        st.rerun()
