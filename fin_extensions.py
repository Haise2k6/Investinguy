import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import random
import json
import zlib
import base64
from datetime import date

# ==============================================================================
# 1. CHU KỲ KINH TẾ NỐI TIẾP (5 PHA VĨ MÔ LIÊN HOÀN)
# ==============================================================================
MACRO_CYCLE_PHASES = [
    {
        "id": "easing",
        "name": "💧 Pha 1: Bơm Tiền & Hạ Lãi Suất",
        "desc": "Thanh khoản dồi dào, dòng tiền rẻ chảy mạnh sang nhóm tăng trưởng.",
        "next_hint": "Pha kế tiếp dễ dẫn tới Lạm Phát Tăng Nóng (Vàng thường lên ngôi).",
        "shift": {"bonds": -0.05, "gold": 0.02, "stocks": 0.09, "tech": 0.13, "crypto": 0.14},
    },
    {
        "id": "inflation",
        "name": "🔥 Pha 2: Lạm Phát Tăng Nóng",
        "desc": "Giá cả leo thang, nhà đầu tư rút khỏi cổ phiếu công nghệ để trú ẩn vào Vàng.",
        "next_hint": "Pha kế tiếp Ngân hàng Trung ương sẽ Thắt Chặt Tiền Tệ (Trái phiếu hưởng lợi).",
        "shift": {"bonds": -0.04, "gold": 0.15, "stocks": -0.05, "tech": -0.10, "crypto": -0.09},
    },
    {
        "id": "tightening",
        "name": "🧊 Pha 3: Thắt Chặt Tiền Tệ",
        "desc": "Lãi suất neo cao hút tiền về hệ thống ngân hàng, tài sản rủi ro chịu áp lực.",
        "next_hint": "Pha kế tiếp kinh tế dễ bước vào nhịp Suy Thoái & Thanh Lọc.",
        "shift": {"bonds": 0.06, "gold": 0.04, "stocks": -0.07, "tech": -0.12, "crypto": -0.13},
    },
    {
        "id": "recession",
        "name": "⛈️ Pha 4: Suy Thoái & Thanh Lọc",
        "desc": "Tâm lý phòng thủ bao trùm, tiền mặt và Trái phiếu là pháo đài an toàn nhất.",
        "next_hint": "Đáy chu kỳ sắp qua — Pha kế tiếp là Phục Hồi & Tích Lũy (VN30 & Tech bật tăng).",
        "shift": {"bonds": 0.05, "gold": 0.08, "stocks": -0.08, "tech": -0.11, "crypto": -0.12},
    },
    {
        "id": "recovery",
        "name": "🌱 Pha 5: Phục Hồi & Tích Lũy",
        "desc": "Doanh nghiệp đầu ngành tạo đáy lợi nhuận, dòng tiền thông minh bắt đầu giải ngân.",
        "next_hint": "Pha kế tiếp chuẩn bị quay lại chu kỳ Bơm Tiền & Hạ Lãi Suất.",
        "shift": {"bonds": 0.01, "gold": -0.02, "stocks": 0.11, "tech": 0.09, "crypto": 0.07},
    },
]

def get_macro_phase_for_round(seed_code, round_num):
    rng = random.Random(f"{seed_code}_MACRO_START")
    start_idx = rng.randint(0, len(MACRO_CYCLE_PHASES) - 1)
    cur_idx = (start_idx + round_num - 1) % len(MACRO_CYCLE_PHASES)
    next_idx = (cur_idx + 1) % len(MACRO_CYCLE_PHASES)
    return MACRO_CYCLE_PHASES[cur_idx], MACRO_CYCLE_PHASES[next_idx]

# ==============================================================================
# 2. CHẾ ĐỘ TÁI HIỆN LỊCH SỬ (ẨN TÊN TRONG TRẬN — BẬT MÍ CUỐI TRẬN)
# ==============================================================================
HISTORICAL_MODES = {
    "hist_2008": {
        "name": "🏛️ Hồ Sơ Mật #08: Bóng Ma Dưới Phố",
        "real_title": "Khủng Hoảng Tài Chính Toàn Cầu 2008 (Sụp đổ Lehman Brothers)",
        "real_lesson": "Khi bong bóng tín dụng vỡ, Trái phiếu Chính phủ & Vàng giữ mạng sống cho danh mục trước khi bắt đáy cổ phiếu ở vòng cuối.",
        "capital": 100_000_000,
        "rounds": 6,
        "target_profit": 35_000_000,
        "desc": "Kịch bản lịch sử ẩn danh • 6 vòng • Vốn 100 triệu • Mục tiêu lãi +35 triệu. Sống sót qua cơn bão thanh khoản!",
        "win_title": "🏛️ HUYỀN THOẠI VƯỢT BÃO 2008",
        "round_shifts": [
            {"bonds": 0.02, "gold": 0.06, "stocks": -0.06, "tech": -0.08, "crypto": -0.10},
            {"bonds": 0.05, "gold": 0.12, "stocks": -0.14, "tech": -0.16, "crypto": -0.18},
            {"bonds": 0.06, "gold": 0.14, "stocks": -0.18, "tech": -0.20, "crypto": -0.22},
            {"bonds": 0.04, "gold": 0.08, "stocks": -0.05, "tech": -0.04, "crypto": -0.05},
            {"bonds": 0.00, "gold": 0.02, "stocks": 0.14, "tech": 0.16, "crypto": 0.15},
            {"bonds": -0.02, "gold": 0.00, "stocks": 0.18, "tech": 0.22, "crypto": 0.20},
        ],
    },
    "hist_2020": {
        "name": "🦠 Hồ Sơ Mật #20: Thiên Nga Đen Tháng Ba",
        "real_title": "Cú Sập Đại Dịch COVID-19 (03/2020) & Siêu Sóng Bơm Tiền",
        "real_lesson": "Cú sập chữ V: Cắt giảm rủi ro ở 2 vòng đầu khi phong tỏa, sau đó dồn lực sang Công nghệ & Crypto khi gói kích thích tung ra.",
        "capital": 100_000_000,
        "rounds": 6,
        "target_profit": 50_000_000,
        "desc": "Kịch bản lịch sử ẩn danh • 6 vòng • Vốn 100 triệu • Mục tiêu lãi +50 triệu. Bắt trọn cú đảo chiều chữ V!",
        "win_title": "⚡ BẬC THẦY BẮT ĐÁY CHỮ V",
        "round_shifts": [
            {"bonds": 0.04, "gold": 0.08, "stocks": -0.15, "tech": -0.12, "crypto": -0.18},
            {"bonds": 0.05, "gold": 0.10, "stocks": -0.12, "tech": -0.05, "crypto": -0.10},
            {"bonds": -0.03, "gold": 0.06, "stocks": 0.10, "tech": 0.18, "crypto": 0.16},
            {"bonds": -0.04, "gold": 0.04, "stocks": 0.12, "tech": 0.22, "crypto": 0.24},
            {"bonds": -0.04, "gold": 0.00, "stocks": 0.10, "tech": 0.20, "crypto": 0.26},
            {"bonds": -0.03, "gold": -0.02, "stocks": 0.08, "tech": 0.16, "crypto": 0.22},
        ],
    },
    "hist_2023": {
        "name": "🤖 Hồ Sơ Mật #24: Bình Minh Siêu Trí Tuệ",
        "real_title": "Siêu Chu Kỳ AI & Quỹ ETF Bitcoin (2023 – 2024)",
        "real_lesson": "Khi xu hướng công nghệ lõi bùng nổ kèm dòng tiền tổ chức, phân bổ trọng tâm vào Tech/AI và Crypto tạo mức sinh lời vượt trội.",
        "capital": 100_000_000,
        "rounds": 6,
        "target_profit": 60_000_000,
        "desc": "Kịch bản lịch sử ẩn danh • 6 vòng • Vốn 100 triệu • Mục tiêu lãi +60 triệu. Săn sóng siêu chu kỳ công nghệ!",
        "win_title": "🚀 KIẾN TRÚC SƯ KỶ NGUYÊN AI",
        "round_shifts": [
            {"bonds": 0.01, "gold": 0.03, "stocks": 0.06, "tech": 0.14, "crypto": 0.10},
            {"bonds": 0.00, "gold": 0.02, "stocks": 0.08, "tech": 0.18, "crypto": 0.14},
            {"bonds": -0.02, "gold": 0.05, "stocks": -0.04, "tech": -0.06, "crypto": -0.08},
            {"bonds": -0.02, "gold": 0.06, "stocks": 0.09, "tech": 0.20, "crypto": 0.22},
            {"bonds": -0.03, "gold": 0.04, "stocks": 0.07, "tech": 0.16, "crypto": 0.25},
            {"bonds": -0.02, "gold": 0.05, "stocks": 0.08, "tech": 0.18, "crypto": 0.20},
        ],
    },
}

# ==============================================================================
# 3. NÂNG CẤP CÔNG TRÌNH ĐÔ THỊ FIN-CITY (META-PROGRESSION)
# ==============================================================================
CITY_BUILDINGS = [
    {
        "id": "quant_tower",
        "name": "🗼 Tháp Dữ Liệu Quant",
        "max_lv": 3,
        "costs": [20, 40, 70],
        "levels": [
            "Cấp 1: Mở khóa Điểm Đánh Dấu Tín Hiệu (Golden Cross / Quá mua) trên Chart 15 phiên.",
            "Cấp 2: Mở khóa dải Bollinger Bands trên Chart 15 phiên.",
            "Cấp 3: Tăng độ chính xác dự báo TA/FA từ 78% lên 90%.",
        ],
    },
    {
        "id": "central_bank",
        "name": "🏛️ Ngân Hàng Trung Ương Fin",
        "max_lv": 3,
        "costs": [25, 50, 80],
        "levels": [
            "Cấp 1: Tăng +5% vốn khởi điểm mỗi trận đấu.",
            "Cấp 2: Tăng +10% vốn khởi điểm mỗi trận đấu.",
            "Cấp 3: Tăng +15% vốn khởi điểm mỗi trận đấu.",
        ],
    },
    {
        "id": "shadow_exchange",
        "name": "🛰️ Sàn Giao Dịch Ngầm",
        "max_lv": 3,
        "costs": [30, 60, 90],
        "levels": [
            "Cấp 1: Mở khóa quyền Bán Khống (Short Selling) ở mọi chế độ chơi.",
            "Cấp 2: Mỗi trận được dùng tối đa 2 Thẻ Quyền Năng thay vì 1.",
            "Cấp 3: Tăng thêm +15% FinCoin thưởng cuối trận.",
        ],
    },
]

def ensure_extension_state():
    ext_defaults = {
        "city_upgrades": {"quant_tower": 0, "central_bank": 0, "shadow_exchange": 0},
        "short_asset": "none",
        "black_market_bought": [],
        "bm_floor_lock": False,
        "bm_quant_lens": False,
        "cards_used_count": 0,
        "round_journal": [],
        "ghost_history": [],
        "daily_leaderboard": [],
        "query_params_applied": False,
    }
    for k, v in ext_defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

def get_today_daily_seed():
    return f"DAILY-{date.today().strftime('%m%d')}"

# ==============================================================================
# 4. LINK THÁCH ĐẤU TRỰC TIẾP & DAILY CHALLENGE (QUERY PARAMS)
# ==============================================================================
def apply_incoming_query_params(all_modes_dict, start_game_fn):
    ensure_extension_state()
    if st.session_state.query_params_applied:
        return
    st.session_state.query_params_applied = True
    try:
        qp = st.query_params
        seed_param = qp.get("seed", "")
        mode_param = qp.get("mode", "")
        if seed_param and mode_param in all_modes_dict:
            start_game_fn(mode_param, seed_param)
    except Exception:
        pass

def update_share_query_params(seed_code, diff_key):
    try:
        st.query_params["seed"] = seed_code
        st.query_params["mode"] = diff_key
    except Exception:
        pass

def render_challenge_and_daily_bar(all_modes_dict, start_game_fn):
    ensure_extension_state()
    daily_seed = get_today_daily_seed()
    with st.container(border=True):
        c1, c2 = st.columns([1.45, 1.55])
        with c1:
            st.markdown(f"#### 📅 Thử Thách Hàng Ngày (`{daily_seed}`)")
            st.caption("Cùng 1 đề bài thị trường cho toàn bộ cư dân FIN-CITY trong hôm nay (Chế độ Trung Bình).")
            if st.button(f"🔥 Tham Gia Daily Challenge ({daily_seed})", key="btn_daily_chal", type="primary", use_container_width=True):
                start_game_fn("medium", daily_seed)
                st.rerun()
        with c2:
            st.markdown("#### 🔗 Link Thách Đấu Bạn Bè")
            st.caption("Gửi mã trận đấu hoặc chia sẻ URL kèm tham số `?seed=MÃ&mode=CHẾ_ĐỘ` để bạn bè vào thẳng bàn đấu.")
            st.code(f"?seed={st.session_state.seed_code}&mode={st.session_state.diff_key}", language="text")

# ==============================================================================
# 5. MÃ HỘ CHIẾU LƯU TIẾN TRÌNH (EXPORT / IMPORT KHÔNG MẤT DỮ LIỆU KHI F5)
# ==============================================================================
def export_passport_code():
    ensure_extension_state()
    payload = {
        "n": st.session_state.player_name,
        "fc": st.session_state.fin_coins,
        "own": st.session_state.owned_accessories,
        "eq": st.session_state.equipped_accessories,
        "ach": st.session_state.unlocked_achievements,
        "city": st.session_state.city_upgrades,
        "vip": st.session_state.get("vip_badge_title"),
    }
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    token = base64.urlsafe_b64encode(zlib.compress(raw)).decode("ascii")
    return f"FINPASS-{token}"

def import_passport_code(code_str):
    ensure_extension_state()
    clean = (code_str or "").strip()
    if not clean.startswith("FINPASS-"):
        return False, "Mã hộ chiếu phải bắt đầu bằng FINPASS-"
    try:
        token = clean[len("FINPASS-"):]
        data = json.loads(zlib.decompress(base64.urlsafe_b64decode(token)).decode("utf-8"))
        st.session_state.player_name = data.get("n", st.session_state.player_name)
        st.session_state.fin_coins = int(data.get("fc", 25))
        st.session_state.owned_accessories = list(data.get("own", []))
        st.session_state.equipped_accessories = list(data.get("eq", []))
        st.session_state.unlocked_achievements = list(data.get("ach", []))
        st.session_state.city_upgrades = dict(data.get("city", {"quant_tower": 0, "central_bank": 0, "shadow_exchange": 0}))
        if data.get("vip"):
            st.session_state.vip_badge_title = data["vip"]
        return True, f"Khôi phục thành công hồ sơ cư dân {st.session_state.player_name} ({st.session_state.fin_coins} FC)!"
    except Exception:
        return False, "Mã hộ chiếu không hợp lệ hoặc bị thiếu ký tự."

def render_city_and_passport_drawer():
    ensure_extension_state()
    with st.container(border=True):
        st.subheader(f"🏙️ Kiến Thiết Đô Thị FIN-CITY ({st.session_state.fin_coins} 🪙 FC)")
        st.caption("Dùng FinCoin nâng cấp công trình để mở khóa chỉ báo phân tích, vốn khởi điểm và đặc quyền giao dịch vĩnh viễn!")

        b_cols = st.columns(3)
        upgrades = st.session_state.city_upgrades
        for idx, b in enumerate(CITY_BUILDINGS):
            bid = b["id"]
            cur_lv = upgrades.get(bid, 0)
            with b_cols[idx]:
                with st.container(border=True):
                    st.markdown(f"**{b['name']}**")
                    st.markdown(f"<span style='color:#FBBF24; font-weight:800;'>Cấp độ hiện tại: {cur_lv} / {b['max_lv']}</span>", unsafe_allow_html=True)
                    for lv_idx, desc_txt in enumerate(b["levels"]):
                        prefix = "✅" if cur_lv > lv_idx else "🔒"
                        st.caption(f"{prefix} {desc_txt}")

                    if cur_lv < b["max_lv"]:
                        cost = b["costs"][cur_lv]
                        can_up = st.session_state.fin_coins >= cost
                        if st.button(
                            f"Nâng Cấp Cấp {cur_lv + 1} • {cost} 🪙",
                            key=f"up_city_{bid}",
                            type="primary" if can_up else "secondary",
                            disabled=not can_up,
                            use_container_width=True,
                        ):
                            st.session_state.fin_coins -= cost
                            st.session_state.city_upgrades[bid] = cur_lv + 1
                            st.rerun()
                    else:
                        st.success("🌟 ĐÃ ĐẠT CẤP TỐI ĐA")

        st.divider()
        st.markdown("#### 🛂 Mã Hộ Chiếu Lưu Tiến Trình (Chống Mất Dữ Liệu Khi Tải Lại Trang)")
        p1, p2 = st.columns([1.3, 1.7])
        with p1:
            st.caption("Sao chép chuỗi mã dưới đây để lưu toàn bộ FinCoin, trang bị và cấp độ công trình:")
            st.code(export_passport_code(), language="text")
        with p2:
            imp_val = st.text_input("Dán mã FINPASS-... để khôi phục:", placeholder="FINPASS-eJx...", key="inp_passport_restore")
            if st.button("📥 Khôi Phục Tiến Trình Từ Mã", key="btn_restore_passport", use_container_width=True):
                ok, msg = import_passport_code(imp_val)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

# ==============================================================================
# 6. BÁN KHỐNG (SHORT SELLING), PHÒNG HỘ CHÉO (HEDGING) & CHỢ ĐEN GIỮA TRẬN
# ==============================================================================
def can_use_short_selling():
    ensure_extension_state()
    return (
        st.session_state.diff_key == "hard"
        or st.session_state.city_upgrades.get("shadow_exchange", 0) >= 1
    )

def render_short_selling_selector(assets_config):
    ensure_extension_state()
    if not can_use_short_selling():
        st.session_state.short_asset = "none"
        return
    options = {"none": "🚫 Không mở vị thế Bán Khống (Mua lên bình thường)"}
    for a in assets_config:
        if a["key"] != "bonds":
            options[a["key"]] = f"📉 Bán Khống (Short): {a['name']} — Ăn lời khi kênh này giảm giá!"
    chosen = st.selectbox(
        "🔻 Đặc Quyền Bán Khống (Short Selling — Đánh xuống tối đa 1 kênh):",
        options=list(options.keys()),
        format_func=lambda k: options[k],
        key="sb_short_asset",
    )
    st.session_state.short_asset = chosen

def evaluate_hedging_combo(allocations):
    bonds = allocations.get("bonds", 0)
    crypto = allocations.get("crypto", 0)
    gold = allocations.get("gold", 0)
    stocks = allocations.get("stocks", 0)

    if bonds >= 20 and crypto >= 20:
        return True, "⚖️ Combo Phòng Hộ: Trái Phiếu + Crypto (Giảm 25% lỗ & +5 FC)", 5
    if gold >= 20 and stocks >= 20:
        return True, "🛡️ Combo Phòng Hộ: Vàng SJC + VN30 (Giảm 25% lỗ & +5 FC)", 5
    return False, "", 0

def render_black_market_panel(seed_code, round_num, generate_bundle_fn):
    ensure_extension_state()
    if round_num != 3:
        return
    with st.container(border=True):
        st.markdown("#### 🕶️ CHỢ ĐEN GIỮA TRẬN (Chỉ mở duy nhất tại Vòng 3!)")
        st.caption("Chi tiêu FinCoin để mua đặc quyền lật ngược thế cờ trước nửa sau trận đấu:")
        bm1, bm2, bm3 = st.columns(3)

        with bm1:
            bought1 = "floor_lock" in st.session_state.black_market_bought
            st.markdown("**🔒 Khóa Sàn Kênh Chủ Lực**")
            st.caption("Kênh có tỷ trọng cao nhất vòng 3 được miễn nhiễm lỗ (tối thiểu 0%).")
            if bought1:
                st.success("✅ Đã kích hoạt")
            else:
                can1 = st.session_state.fin_coins >= 12
                if st.button("Mua • 12 🪙 FC", key="bm_btn_1", disabled=not can1, use_container_width=True):
                    st.session_state.fin_coins -= 12
                    st.session_state.black_market_bought.append("floor_lock")
                    st.session_state.bm_floor_lock = True
                    st.rerun()

        with bm2:
            bought2 = "reroll_macro" in st.session_state.black_market_bought
            st.markdown("**🎲 Đảo Chiều Tin Vĩ Mô**")
            st.caption("Làm mới kịch bản thị trường và xác suất của Vòng 3 ngay lập tức.")
            if bought2:
                st.success("✅ Đã đảo chiều")
            else:
                can2 = st.session_state.fin_coins >= 10
                if st.button("Mua • 10 🪙 FC", key="bm_btn_2", disabled=not can2, use_container_width=True):
                    st.session_state.fin_coins -= 10
                    st.session_state.black_market_bought.append("reroll_macro")
                    scen, out, rum, fomo, ana = generate_bundle_fn(f"{seed_code}_BM_REROLL", round_num)
                    st.session_state.scenario = scen
                    st.session_state.pre_rolled_outcomes = out
                    st.session_state.current_rumor = rum
                    st.session_state.current_fomo = fomo
                    st.session_state.round_analytics = ana
                    st.rerun()

        with bm3:
            bought3 = "quant_lens" in st.session_state.black_market_bought
            st.markdown("**👁️ Mắt Thần Quant**")
            st.caption("Mở khóa dải Bollinger Bands trên biểu đồ từ vòng 3 đến hết trận.")
            if bought3:
                st.success("✅ Đã mở khóa")
            else:
                can3 = st.session_state.fin_coins >= 8
                if st.button("Mua • 8 🪙 FC", key="bm_btn_3", disabled=not can3, use_container_width=True):
                    st.session_state.fin_coins -= 8
                    st.session_state.black_market_bought.append("quant_lens")
                    st.session_state.bm_quant_lens = True
                    st.rerun()

# ==============================================================================
# 7. ĐUA BÓNG MA (GHOST MODE) & CẢNH BÁO TRỰC QUAN TRÊN CHART 15 PHIÊN
# ==============================================================================
def build_ghost_rival_curve(seed_code, init_cap, max_rounds):
    rng = random.Random(f"{seed_code}_GHOST_RIVAL")
    cap = float(init_cap)
    curve = [round(cap / 1_000_000, 2)]
    for _ in range(1, max_rounds + 1):
        step_ret = rng.uniform(-0.04, 0.14)
        cap = max(init_cap * 0.2, cap * (1.0 + step_ret))
        curve.append(round(cap / 1_000_000, 2))
    return curve

def enhance_15_session_chart(fig, d, x_sessions):
    """Thêm Bollinger Bands & Điểm đánh dấu tín hiệu trực quan lên biểu đồ 15 phiên."""
    ensure_extension_state()
    quant_lv = st.session_state.city_upgrades.get("quant_tower", 0)
    show_bb = (quant_lv >= 2) or st.session_state.get("bm_quant_lens", False)
    show_markers = (quant_lv >= 1) or True  # Luôn hiện điểm tín hiệu cơ bản để hỗ trợ người mới

    s = pd.Series(d["prices"])
    if show_bb:
        mid = s.rolling(5, min_periods=1).mean()
        std = s.rolling(5, min_periods=1).std().fillna(0)
        upper = (mid + 1.8 * std).tolist()
        lower = (mid - 1.8 * std).tolist()
        fig.add_trace(go.Scatter(
            x=x_sessions, y=upper, mode="lines", name="BB Trên",
            line=dict(color="rgba(192, 132, 252, 0.45)", width=1.2, dash="dot")
        ))
        fig.add_trace(go.Scatter(
            x=x_sessions, y=lower, mode="lines", name="BB Dưới",
            line=dict(color="rgba(192, 132, 252, 0.45)", width=1.2, dash="dot")
        ))

    if show_markers:
        # Đánh dấu điểm đảo chiều ở phiên P-3 và tín hiệu hiện tại ở phiên cuối
        pivot_idx = max(1, len(d["prices"]) - 4)
        last_idx = len(d["prices"]) - 1
        if d["ta_verdict"] == "TÍCH CỰC":
            fig.add_trace(go.Scatter(
                x=[x_sessions[pivot_idx], x_sessions[last_idx]],
                y=[d["prices"][pivot_idx], d["prices"][last_idx]],
                mode="markers+text",
                name="Tín hiệu Mua",
                text=["💎 Gom hàng", "✨ Golden Cross"],
                textposition="top center",
                textfont=dict(color="#34D399", size=10.5),
                marker=dict(symbol="triangle-up", size=11, color="#34D399", line=dict(width=1, color="#050811")),
            ))
        else:
            fig.add_trace(go.Scatter(
                x=[x_sessions[pivot_idx], x_sessions[last_idx]],
                y=[d["prices"][pivot_idx], d["prices"][last_idx]],
                mode="markers+text",
                name="Cảnh báo Rủi ro",
                text=["⚠️ Phân kỳ đỉnh", "🔻 Áp lực xả"],
                textposition="bottom center",
                textfont=dict(color="#FB7185", size=10.5),
                marker=dict(symbol="triangle-down", size=11, color="#FB7185", line=dict(width=1, color="#050811")),
            ))
    return fig

# ==============================================================================
# 8. PHÂN TÍCH HẬU TRẬN (POST-MORTEM REVIEW) & BẬT MÍ LỊCH SỬ
# ==============================================================================
def record_round_journal_entry(round_num, allocations, round_pnl, cur_cap, analytics_dict, short_asset):
    ensure_extension_state()
    top_k = max(allocations.keys(), key=lambda k: allocations[k])
    top_pct = allocations[top_k]
    top_score = analytics_dict[top_k]["score"]
    top_rsi = analytics_dict[top_k]["rsi"]
    st.session_state.round_journal.append({
        "round": round_num,
        "pnl": round_pnl,
        "pnl_pct": (round_pnl / max(1.0, cur_cap)) * 100.0,
        "top_asset": top_k,
        "top_pct": top_pct,
        "top_score": top_score,
        "top_rsi": top_rsi,
        "short_asset": short_asset,
    })

def render_post_mortem_review(diff_key, assets_config):
    ensure_extension_state()
    name_map = {a["key"]: a["name"] for a in assets_config}

    # Nếu là chế độ Tái hiện lịch sử, bật mí sự kiện thật
    if diff_key in HISTORICAL_MODES:
        h_cfg = HISTORICAL_MODES[diff_key]
        st.markdown(
            f"""
            <div style="background:rgba(14,116,144,0.28); border:1.5px solid #38BDF8; border-radius:14px; padding:12px 14px; margin-bottom:10px;">
                <div style="font-size:12px; font-weight:900; color:#7DD3FC;">📜 GIẢI MÃ HỒ SƠ LỊCH SỬ THỰC TẾ</div>
                <div style="font-size:16px; font-weight:900; color:#FBBF24; margin:3px 0;">{h_cfg['real_title']}</div>
                <div style="font-size:13px; color:#E2E8F0;">💡 <b>Bài học lịch sử:</b> {h_cfg['real_lesson']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    journal = st.session_state.get("round_journal", [])
    if not journal:
        return

    best_r = max(journal, key=lambda x: x["pnl"])
    worst_r = min(journal, key=lambda x: x["pnl"])

    with st.container(border=True):
        st.subheader("🔍 Phân Tích Hậu Trận Từ Mèo Fin (Post-Mortem)")
        pm1, pm2 = st.columns(2)
        with pm1:
            b_asset_name = name_map.get(best_r["top_asset"], best_r["top_asset"])
            st.markdown(
                f"<div class='ta-fa-card'>"
                f"<div style='color:#34D399; font-weight:900; margin-bottom:4px;'>🏆 NƯỚC ĐI XUẤT SẮC NHẤT: VÒNG {best_r['round']}</div>"
                f"<div style='font-size:13px; color:#E2E8F0;'>Đặt <b>{best_r['top_pct']}%</b> vào <b>{b_asset_name}</b> "
                f"(Điểm TA/FA: <b>{best_r['top_score']}/100</b>, RSI: <b>{best_r['top_rsi']}</b>) và thu về "
                f"<b style='color:#34D399;'>{best_r['pnl']:+,.0f} đ ({best_r['pnl_pct']:+.1f}%)</b>.</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
        with pm2:
            w_asset_name = name_map.get(worst_r["top_asset"], worst_r["top_asset"])
            reason = (
                f"RSI đã báo quá mua ({worst_r['top_rsi']}) và điểm TA/FA chỉ đạt {worst_r['top_score']}/100 nhưng vẫn dồn {worst_r['top_pct']}% vốn."
                if worst_r["top_score"] < 55
                else f"Biến động bất ngờ của thị trường khiến danh mục chịu mức điều chỉnh {worst_r['pnl_pct']:+.1f}%."
            )
            st.markdown(
                f"<div class='ta-fa-card'>"
                f"<div style='color:#FB7185; font-weight:900; margin-bottom:4px;'>📉 BÀI HỌC ĐẮT GIÁ NHẤT: VÒNG {worst_r['round']}</div>"
                f"<div style='font-size:13px; color:#E2E8F0;'>Tập trung vào <b>{w_asset_name}</b> ({worst_r['pnl']:+,.0f} đ). {reason}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )
