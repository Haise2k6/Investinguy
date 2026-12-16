import os
import re
import html
import streamlit as st
from google import genai
from google.genai import types

GEMINI_MODEL = "gemini-3.5-flash-lite"


def get_secret(name):
    """Lấy giá trị từ Streamlit Secrets hoặc biến môi trường."""
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, "")


def get_api_key():
    return get_secret("GOOGLE_API_KEY")


def get_ai_client():
    api_key = get_api_key()
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


# ==============================================================================
# 1. TOÀN BỘ KIẾN THỨC & LUẬT CHƠI CỦA WEB GAME FIN-CITY 2077
# ==============================================================================
GAME_KNOWLEDGE_BASE = """
TÊN GAME: FIN-CITY 2077 (Web game mô phỏng đầu tư & quản trị rủi ro tài chính phong cách Cyberpunk).

1. MỤC TIÊU & CÁCH CHƠI CƠ BẢN:
- Người chơi nhập vai nhà đầu tư tại đô thị FIN-CITY 2077.
- Mỗi ván đấu gồm nhiều vòng (tùy chế độ). Ở mỗi vòng, người chơi đọc Tin Vĩ Mô, Tin Đồn và sự kiện FOMO, sau đó phân bổ đúng 100% tổng vốn vào 5 kênh tài sản rồi bấm Chốt Lệnh.
- Thắng cuộc khi kết thúc đủ số vòng và tổng tiền lãi đạt hoặc vượt Mục Tiêu Lợi Nhuận của chế độ đó (và không bị cháy tài khoản).

2. NĂM (5) KÊNH ĐẦU TƯ TRONG GAME:
- Trái phiếu (Bonds): Kênh trú ẩn an toàn nhất, biến động thấp, lãi ổn định, ít bị sập mạnh khi khủng hoảng.
- Vàng SJC (Gold): Tài sản phòng thủ chống lạm phát và bất ổn địa chính trị, biên độ vừa phải.
- Cổ phiếu VN30 (Stocks): Nhóm cổ phiếu trụ cột, tăng trưởng tốt khi kinh tế phục hồi, rủi ro trung bình.
- Tech / AI: Nhóm cổ phiếu công nghệ tăng trưởng cao, bùng nổ mạnh khi có sóng công nghệ nhưng giảm sâu khi thắt chặt tiền tệ.
- Crypto: Tài sản rủi ro cao nhất, biên độ dao động cực lớn (có thể nhân tài khoản nhanh hoặc chia đôi trong 1 vòng).

3. CÁC CHẾ ĐỘ CHƠI & MÃ TRẬN ĐẤU:
- Mức Độ Chuẩn:
  + Dễ (Tập Sự Phố Wall): 8 vòng, vốn 100 triệu đ, mục tiêu lãi +25 triệu đ.
  + Trung Bình (Chiến Lược Gia): 6 vòng, vốn 100 triệu đ, mục tiêu lãi +40 triệu đ.
  + Khó: Số vòng ít hơn, biến động mạnh và mục tiêu lợi nhuận cao.
- Kịch Bản Đời Thực (Historical Replays): Tái hiện các cú sốc tài chính nổi tiếng trong lịch sử.
- Thử Thách Hàng Ngày (Daily Challenge): Bảng đấu cố định theo ngày (giờ Việt Nam) để đua điểm cùng cộng đồng.
- Mã Trận Đấu Thách Đấu (Seed Code, VD: FIN-7749): Hai người chơi nhập cùng một Seed Code sẽ gặp kịch bản thị trường và kết quả ngẫu nhiên giống hệt nhau để so kèo công bằng.

4. THẺ CHIẾN THUẬT, BÁN KHỐNG & CHỢ ĐEN:
- Thẻ Chiến Thuật (mỗi thẻ dùng tối đa 1 lần/trận):
  + Khiên Bảo Vệ (Shield): Giảm thiểu thiệt hại nặng khi thị trường sập bất ngờ.
  + Tình Báo (Intel): Hé lộ gợi ý/độ tin cậy của tin đồn hoặc xu hướng tài sản vòng hiện tại.
  + Đòn Bẩy (Leverage): Khuếch đại biên độ lợi nhuận (và cả rủi ro) trong vòng sử dụng.
- Bán Khống (Short Selling): Cho phép đặt cược một tài sản sẽ giảm giá ở vòng đó để kiếm lời khi thị trường đi xuống.
- Combo Phòng Hộ (Hedging Combo): Kết hợp tỷ trọng hợp lý giữa tài sản phòng thủ và tài sản rủi ro để nhận thưởng điểm/hiệu ứng an toàn.
- Chợ Đen (Black Market): Nơi mua vật phẩm đặc biệt bằng vốn trong trận như Khóa Sàn Bảo Hiểm (Floor Lock) hoặc Thấu Kính Quant (Quant Lens).
- Đối Thủ Bóng Ma (Ghost Rival): Đường cong vốn của đối thủ AI chạy song song trên biểu đồ để người chơi so sánh tốc độ tăng trưởng.

5. TIỀN TỆ META, ĐÔ THỊ, HỘ CHIẾU & BẢNG XẾP HẠNG:
- FinCoin (FC): Đơn vị tiền thưởng tích lũy sau các trận đấu hoặc nhập mã quà tặng.
- Nâng Cấp Đô Thị (tối đa cấp 3 mỗi công trình):
  + Ngân Hàng Trung Ương (Central Bank): Tăng +5% vốn khởi điểm cho mỗi cấp nâng cấp.
  + Tháp Quant (Quant Tower): Tăng khả năng phân tích dữ liệu thị trường.
  + Sàn Ngầm (Shadow Exchange): Mở rộng lợi thế giao dịch đặc biệt.
- Tủ Đồ & Thành Tựu: Gồm 6 phụ kiện nhân vật (Mũ ảo thuật, Kính VR, Vali, Vương miện, Jetpack, Hào quang Nhà sáng lập) và 8 huy hiệu thành tựu.
- Mã Hộ Chiếu (FINPASS-...): Chuỗi mã lưu trữ toàn bộ FinCoin, cấp độ Đô Thị, phụ kiện và thành tựu để người chơi sao lưu hoặc chuyển sang thiết bị khác.
- Bảng Xếp Hạng Cá Mập: Vinh danh Top người chơi có tỷ suất lợi nhuận (ROI %) cao nhất và phân loại Hệ Đầu Tư (Hệ Pháo Đài Phòng Thủ, Hệ Chiến Thần All-In, Hệ Kiến Trúc Sư Cân Bằng...).
"""


# ==============================================================================
# 2. ĐỌC TRẠNG THÁI TRỰC TIẾP CỦA VÁN ĐẤU HIỆN TẠI
# ==============================================================================
def _build_live_game_context():
    """Trích xuất toàn bộ thông số hiện tại trên màn hình của người chơi."""
    p_name = st.session_state.get("player_name", "Nhà Đầu Tư Mới")
    stage = st.session_state.get("stage", "lobby")
    diff = st.session_state.get("diff_name", "Chưa chọn chế độ")
    seed = st.session_state.get("seed_code", "Chưa tạo")
    rnd = st.session_state.get("current_round", 1)
    max_rnd = st.session_state.get("max_rounds", 6)
    init_cap = st.session_state.get("initial_capital", 100_000_000)
    cur_cap = st.session_state.get("current_capital", 100_000_000)
    target = st.session_state.get("target_profit", 40_000_000)
    cur_profit = cur_cap - init_cap

    scen = st.session_state.get("scenario", {})
    scen_title = scen.get("title", "Chưa có") if isinstance(scen, dict) else str(scen)
    scen_desc = scen.get("desc", "") if isinstance(scen, dict) else ""

    rumor = st.session_state.get("current_rumor", {})
    rumor_txt = rumor.get("text", "Không có") if isinstance(rumor, dict) else str(rumor)

    fomo = st.session_state.get("current_fomo", {})
    fomo_txt = fomo.get("title", "Không có") if isinstance(fomo, dict) else str(fomo)

    cards = st.session_state.get("cards_used", {})
    unused_cards = [k for k, used in cards.items() if not used] if isinstance(cards, dict) else []

    short_a = st.session_state.get("short_asset", "none")
    fin_coins = st.session_state.get("fin_coins", 0)
    city = st.session_state.get("city_upgrades", {})

    return (
        f"- Tên người chơi: {p_name} | Màn hình hiện tại: {stage} | Chế độ: {diff} | Mã trận (Seed): {seed}\n"
        f"- Tiến độ: Vòng {rnd}/{max_rnd} | Vốn gốc: {init_cap:,.0f} đ | Vốn hiện tại: {cur_cap:,.0f} đ "
        f"(Lời/lỗ tạm tính: {cur_profit:+,.0f} đ / Mục tiêu lãi: +{target:,.0f} đ)\n"
        f"- Tin vĩ mô vòng này: {scen_title} {scen_desc}\n"
        f"- Tin đồn vòng này: {rumor_txt} | Sự kiện FOMO: {fomo_txt}\n"
        f"- Thẻ chiến thuật chưa dùng: {unused_cards} | Lệnh bán khống đang chọn: {short_a}\n"
        f"- Tài sản Meta: {fin_coins} FinCoin | Cấp độ Đô Thị: {city}"
    )


# ==============================================================================
# 3. GỌI GEMINI API VỚI MODEL DỰ PHÒNG & LUẬT CHẶN NGOÀI LỀ
# ==============================================================================
def _ask_gemini(user_prompt):
    """Gửi câu hỏi kèm từ điển game và trạng thái hiện tại tới Gemini."""
    client = get_ai_client()
    if client is None:
        return "⚠️ Chưa cấu hình **GOOGLE_API_KEY** trong Streamlit Secrets nên Trợ lý AI chưa thể kết nối."

    system_prompt = f"""Bạn là **Trợ lý AI chính thức của web game FIN-CITY 2077**.

NHIỆM VỤ CỦA BẠN:
1. Trả lời chính xác, dễ hiểu mọi câu hỏi liên quan đến web game **FIN-CITY 2077**: luật chơi, cách thắng, 5 kênh đầu tư (Trái phiếu, Vàng SJC, Cổ phiếu VN30, Tech/AI, Crypto), chế độ chơi, Mã Trận Đấu (Seed Code), thẻ chiến thuật, bán khống, combo phòng hộ, Chợ Đen, nâng cấp Đô Thị, FinCoin, Mã Hộ Chiếu (FINPASS-), Bảng Xếp Hạng, hoặc phân tích tình hình ván đấu hiện tại của người chơi.
2. Trả lời bằng tiếng Việt ngắn gọn, rõ ý (khoảng 3–5 câu), thân thiện và đúng chất cố vấn tài chính cyberpunk. Dùng **in đậm** cho từ khóa quan trọng. Không tiết lộ trước kết quả ngẫu nhiên chưa mở của vòng chơi.

QUY TẮC BẮT BUỘC KHI CÂU HỎI NẰM NGOÀI PHẠM VI GAME:
- Nếu người chơi hỏi về các chủ đề KHÔNG liên quan đến web game FIN-CITY 2077 hoặc hỏi về tính năng chưa được xây dựng trong game:
- KHÔNG tự bịa tính năng và KHÔNG trả lời lan man. Hãy trả lời lịch sự:
  "🚧 Nội dung hoặc tính năng này hiện **chưa được cập nhật** trong hệ thống **FIN-CITY 2077**! Bạn có thể hỏi mình về luật chơi, cách chia vốn 5 kênh đầu tư, thẻ chiến thuật, Chợ Đen, nâng cấp Đô Thị hoặc tình hình ván đấu hiện tại nhé."

=== KIẾN THỨC HỆ THỐNG FIN-CITY 2077 ===
{GAME_KNOWLEDGE_BASE}

=== TRẠNG THÁI VÁN ĐẤU HIỆN TẠI CỦA NGƯỜI CHƠI ===
{_build_live_game_context()}
"""

    history = st.session_state.get("fin_chat_history", [])
    contents = []
    for msg in history[-8:]:
        role = "model" if msg["role"] == "assistant" else "user"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=msg["content"])],
            )
        )

    candidate_models = [GEMINI_MODEL, "gemini-2.5-flash", "gemini-2.5-flash-lite"]
    last_error = ""

    for model_name in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.35,
                    max_output_tokens=550,
                ),
            )
            return (response.text or "").strip() or "Tín hiệu mạng FIN-CITY đang nhiễu, bạn gửi lại câu hỏi nhé!"
        except Exception as e:
            err_msg = str(e)
            last_error = err_msg
            if "404" in err_msg or "NOT_FOUND" in err_msg or "not found" in err_msg.lower():
                continue
            if "API_KEY_INVALID" in err_msg or "400" in err_msg:
                return "⚠️ **GOOGLE_API_KEY** chưa hợp lệ hoặc dự án đang bị hạn chế (Restricted). Hãy kiểm tra lại Key trong Secrets."
            if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg:
                return "⏳ API Key đang chạm giới hạn lượt gọi miễn phí mỗi phút. Bạn đợi khoảng 20 giây rồi gửi lại nhé!"
            break

    return f"⚠️ Không thể kết nối Gemini: {last_error[:150]}"


# ==============================================================================
# 4. GIAO DIỆN CYBERPUNK HUD FLOATING WIDGET
# ==============================================================================
def _format_bubble_html(raw_text):
    """Chuyển đổi văn bản an toàn sang HTML có hỗ trợ in đậm và xuống dòng."""
    safe = html.escape(str(raw_text))
    safe = re.sub(r"\*\*(.+?)\*\*", r"<strong style='color:#7DD3FC;'>\1</strong>", safe)
    safe = safe.replace("\n", "<br>")
    return safe


def _inject_floating_widget_css(is_open):
    """CSS định vị và tạo hiệu ứng Cyberpunk Neon cho khung chat góc dưới phải."""
    if not is_open:
        st.markdown(
            """
            <style>
            @keyframes finNeonPulse {
                0%   { box-shadow: 0 8px 24px rgba(56, 189, 248, 0.38), 0 0 0 0 rgba(56, 189, 248, 0.45); }
                70%  { box-shadow: 0 10px 30px rgba(56, 189, 248, 0.55), 0 0 0 10px rgba(56, 189, 248, 0); }
                100% { box-shadow: 0 8px 24px rgba(56, 189, 248, 0.38), 0 0 0 0 rgba(56, 189, 248, 0); }
            }
            .st-key-fin_ai_floating_box {
                position: fixed !important;
                bottom: 46px !important;
                right: 22px !important;
                width: auto !important;
                max-width: 330px !important;
                z-index: 999999 !important;
            }
            .st-key-fin_ai_floating_box button {
                background: linear-gradient(135deg, #090D16 0%, #0F2942 55%, #164E63 100%) !important;
                border: 1.5px solid #38BDF8 !important;
                border-radius: 999px !important;
                padding: 10px 20px !important;
                animation: finNeonPulse 2.6s infinite !important;
                text-align: left !important;
                transition: transform 0.2s ease, border-color 0.2s ease !important;
            }
            .st-key-fin_ai_floating_box button:hover {
                transform: translateY(-3px) scale(1.02) !important;
                border-color: #FBBF24 !important;
                background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 100%) !important;
            }
            .st-key-fin_ai_floating_box button p {
                white-space: pre-line !important;
                line-height: 1.35 !important;
                font-size: 12.5px !important;
                font-weight: 700 !important;
                color: #F8FAFC !important;
                margin: 0 !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <style>
            .st-key-fin_ai_floating_box {
                position: fixed !important;
                bottom: 46px !important;
                right: 22px !important;
                width: 405px !important;
                max-width: calc(100vw - 24px) !important;
                background: linear-gradient(180deg, rgba(8, 13, 26, 0.98) 0%, rgba(12, 20, 38, 0.98) 100%) !important;
                backdrop-filter: blur(18px) !important;
                border: 1.5px solid #38BDF8 !important;
                border-radius: 20px !important;
                padding: 12px 14px 12px 14px !important;
                box-shadow: 0 20px 55px rgba(0, 0, 0, 0.88), 0 0 24px rgba(56, 189, 248, 0.22) !important;
                z-index: 999999 !important;
            }
            /* Tùy chỉnh thanh cuộn khung chat mảnh gọn chuẩn Cyberpunk */
            .st-key-fin_ai_floating_box [data-testid="stVerticalBlockBorderWrapper"]::-webkit-scrollbar {
                width: 5px !important;
            }
            .st-key-fin_ai_floating_box [data-testid="stVerticalBlockBorderWrapper"]::-webkit-scrollbar-thumb {
                background: rgba(56, 189, 248, 0.45) !important;
                border-radius: 99px !important;
            }
            /* Nút gợi ý nhanh dạng chip bo tròn gọn gàng */
            .st-key-fin_ai_floating_box button[kind="secondary"] {
                background: rgba(15, 23, 42, 0.9) !important;
                border: 1px solid rgba(56, 189, 248, 0.38) !important;
                border-radius: 10px !important;
                padding: 4px 8px !important;
                min-height: 32px !important;
                transition: all 0.16s ease !important;
            }
            .st-key-fin_ai_floating_box button[kind="secondary"]:hover {
                border-color: #38BDF8 !important;
                background: rgba(14, 116, 144, 0.35) !important;
            }
            .st-key-fin_ai_floating_box button[kind="secondary"] p {
                font-size: 11.5px !important;
                font-weight: 600 !important;
                color: #E2E8F0 !important;
            }
            /* Ô nhập câu hỏi */
            .st-key-fin_ai_floating_box input[type="text"] {
                background: rgba(15, 23, 42, 0.95) !important;
                border: 1px solid rgba(56, 189, 248, 0.45) !important;
                border-radius: 12px !important;
                color: #F8FAFC !important;
                font-size: 13px !important;
            }
            .st-key-fin_ai_floating_box input[type="text"]:focus {
                border-color: #38BDF8 !important;
                box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.25) !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )


def render_ai_chatbot():
    """Hiển thị bong bóng chat nổi Cyberpunk HUD ở góc dưới bên phải trang."""
    if "fin_chat_history" not in st.session_state:
        st.session_state.fin_chat_history = [
            {
                "role": "assistant",
                "content": "Chào cư dân FIN-CITY! Tôi là **FIN-AI 2077**. Bạn cần giải đáp luật chơi, tính năng trong game hay phân tích cách chia vốn vòng này?",
            }
        ]
    if "fin_chat_open" not in st.session_state:
        st.session_state.fin_chat_open = False

    is_open = st.session_state.fin_chat_open
    _inject_floating_widget_css(is_open)

    with st.container(key="fin_ai_floating_box"):
        # 1. TRẠNG THÁI THU GỌN: Viên thuốc phát sáng góc dưới phải
        if not is_open:
            pill_label = "🤖 Trợ lý AI FIN-CITY  🟢\nEm sẵn sàng hỗ trợ Nhà Đầu Tư ✨"
            if st.button(pill_label, key="btn_open_fin_ai"):
                st.session_state.fin_chat_open = True
                st.rerun()
            return

        # 2. HEADER SANG TRỌNG + NÚT XÓA / THU NHỎ
        h_info, h_clear, h_close = st.columns([3.4, 0.8, 0.8])
        with h_info:
            st.markdown(
                """
                <div style="display:flex; align-items:center; gap:9px; padding-top:2px;">
                    <div style="width:32px; height:32px; border-radius:10px;
                                background:linear-gradient(135deg,#0284C7,#38BDF8);
                                display:flex; align-items:center; justify-content:center;
                                font-size:17px; box-shadow:0 0 12px rgba(56,189,248,0.5);">🤖</div>
                    <div>
                        <div style="font-size:13.5px; font-weight:800; color:#F8FAFC; line-height:1.15;">
                            FIN-AI 2077
                        </div>
                        <div style="font-size:10.5px; color:#34D399; font-weight:600;">
                            ● Trực tuyến • Cố vấn Tài chính
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with h_clear:
            if st.button("🗑️", help="Làm mới hội thoại", use_container_width=True, key="btn_clear_fin_ai"):
                st.session_state.fin_chat_history = st.session_state.fin_chat_history[:1]
                st.rerun()
        with h_close:
            if st.button("✖", help="Thu nhỏ khung chat", use_container_width=True, key="btn_close_fin_ai"):
                st.session_state.fin_chat_open = False
                st.rerun()

        # 3. THANH HUD TRẠNG THÁI VÁN ĐẤU TRỰC TIẾP
        rnd = st.session_state.get("current_round", 1)
        max_rnd = st.session_state.get("max_rounds", 6)
        cur_cap = st.session_state.get("current_capital", 100_000_000) / 1_000_000
        stage_label = "Đang trong trận" if st.session_state.get("stage") == "playing" else "Sảnh FIN-CITY"
        st.markdown(
            f"""
            <div style="background:rgba(14,116,144,0.22); border:1px solid rgba(56,189,248,0.3);
                        border-radius:8px; padding:5px 10px; margin:6px 0 8px 0;
                        display:flex; justify-content:space-between; font-size:11px; color:#BAE6FD;">
                <span>📡 <b>{stage_label}</b></span>
                <span>Vòng <b>{rnd}/{max_rnd}</b> • Vốn <b>{cur_cap:,.1f}M đ</b></span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 4. LƯỚI 4 NÚT HỎI NHANH (2x2 - KHÔNG BỊ CẮT CHỮ)
        quick_prompt = None
        r1_c1, r1_c2 = st.columns(2)
        with r1_c1:
            if st.button("📊 Phân tích vòng này", use_container_width=True, key="ai_q_round"):
                quick_prompt = "Phân tích tình hình vòng hiện tại của tôi và gợi ý cách chia vốn."
        with r1_c2:
            if st.button("📘 Luật & Cách thắng", use_container_width=True, key="ai_q_rules"):
                quick_prompt = "Giải thích ngắn gọn các tính năng chính và cách thắng trong FIN-CITY 2077."

        r2_c1, r2_c2 = st.columns(2)
        with r2_c1:
            if st.button("🃏 Thẻ & Chợ Đen", use_container_width=True, key="ai_q_cards"):
                quick_prompt = "Thẻ chiến thuật, bán khống và Chợ Đen hoạt động như thế nào?"
        with r2_c2:
            if st.button("🏙️ Đô Thị & FinCoin", use_container_width=True, key="ai_q_meta"):
                quick_prompt = "FinCoin, Nâng cấp Đô Thị và Mã Hộ Chiếu FINPASS dùng để làm gì?"

        # 5. KHUNG BONG BÓNG HỘI THOẠI TRÁI - PHẢI
        chat_box = st.container(height=235)
        with chat_box:
            bubbles_html = ['<div style="display:flex; flex-direction:column; gap:10px; padding:4px 2px;">']
            for msg in st.session_state.fin_chat_history:
                formatted_txt = _format_bubble_html(msg["content"])
                if msg["role"] == "user":
                    bubbles_html.append(
                        f"""
                        <div style="align-self:flex-end; max-width:84%;
                                    background:linear-gradient(135deg, #0284C7 0%, #2563EB 100%);
                                    color:#FFFFFF; padding:9px 13px;
                                    border-radius:16px 16px 4px 16px;
                                    font-size:12.8px; line-height:1.45;
                                    box-shadow:0 4px 14px rgba(2,132,199,0.35);">
                            {formatted_txt}
                        </div>
                        """
                    )
                else:
                    bubbles_html.append(
                        f"""
                        <div style="align-self:flex-start; max-width:88%;
                                    background:rgba(15, 23, 42, 0.95);
                                    border:1px solid rgba(56, 189, 248, 0.35);
                                    border-left:3px solid #38BDF8;
                                    color:#E2E8F0; padding:9px 13px;
                                    border-radius:16px 16px 16px 4px;
                                    font-size:12.8px; line-height:1.48;
                                    box-shadow:0 4px 14px rgba(0,0,0,0.4);">
                            <div style="font-size:10px; font-weight:800; color:#38BDF8;
                                        letter-spacing:0.4px; margin-bottom:3px;">
                                🤖 FIN-AI 2077
                            </div>
                            {formatted_txt}
                        </div>
                        """
                    )
            bubbles_html.append("</div>")
            st.markdown("".join(bubbles_html), unsafe_allow_html=True)

        # 6. THANH NHẬP CÂU HỎI
        with st.form("fin_ai_chat_form", clear_on_submit=True):
            c_in, c_send = st.columns([3.6, 1.1])
            with c_in:
                typed_msg = st.text_input(
                    "Hỏi AI:",
                    placeholder="Nhập câu hỏi về FIN-CITY 2077...",
                    label_visibility="collapsed",
                )
            with c_send:
                submitted = st.form_submit_button("Gửi ➤", type="primary", use_container_width=True)

        final_question = quick_prompt or (typed_msg.strip() if submitted and typed_msg.strip() else None)
        if final_question:
            st.session_state.fin_chat_history.append({"role": "user", "content": final_question})
            with st.spinner("⚡ Đang phân tích dữ liệu FIN-CITY..."):
                reply = _ask_gemini(final_question)
            st.session_state.fin_chat_history.append({"role": "assistant", "content": reply})
            st.rerun()
