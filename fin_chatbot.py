import os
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
# 3. GỌI GEMINI API VỚI LUẬT CHẶN CÂU HỎI NGOÀI PHẠM VI GAME
# ==============================================================================
def _ask_gemini(user_prompt):
    """Gửi câu hỏi kèm từ điển game và trạng thái hiện tại tới Gemini."""
    client = get_ai_client()
    if client is None:
        return "⚠️ Chưa cấu hình `GOOGLE_API_KEY` trong Streamlit Secrets nên Trợ lý AI chưa thể kết nối."

    system_prompt = f"""Bạn là **Trợ lý AI chính thức của web game FIN-CITY 2077**.

NHIỆM VỤ CỦA BẠN:
1. Trả lời chính xác, dễ hiểu mọi câu hỏi liên quan đến web game **FIN-CITY 2077**: luật chơi, cách thắng, 5 kênh đầu tư (Trái phiếu, Vàng SJC, Cổ phiếu VN30, Tech/AI, Crypto), chế độ chơi, Mã Trận Đấu (Seed Code), thẻ chiến thuật, bán khống, combo phòng hộ, Chợ Đen, nâng cấp Đô Thị, FinCoin, Mã Hộ Chiếu (FINPASS-), Bảng Xếp Hạng, hoặc phân tích tình hình ván đấu hiện tại của người chơi.
2. Trả lời bằng tiếng Việt ngắn gọn, rõ ý (khoảng 3–5 câu), thân thiện và đúng chất cố vấn tài chính cyberpunk. Không tiết lộ trước kết quả ngẫu nhiên chưa mở của vòng chơi.

QUY TẮC BẮT BUỘC KHI CÂU HỎI NẰM NGOÀI PHẠM VI GAME:
- Nếu người chơi hỏi về các chủ đề KHÔNG liên quan đến web game FIN-CITY 2077 (ví dụ: hỏi thời tiết, toán học, lập trình, giải trí, đời tư, tin tức ngoài đời không thuộc game...) HOẶC hỏi về tính năng chưa được xây dựng trong game (ví dụ: nạp tiền thật, rút tiền mặt, giao dịch bất động sản, đấu PvP trực tiếp...):
- KHÔNG tự bịa tính năng và KHÔNG trả lời lan man sang chủ đề ngoài game. Hãy trả lời lịch sự đúng tinh thần sau:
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

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.35,
                max_output_tokens=550,
            ),
        )
        return (response.text or "").strip() or "Tín hiệu mạng FIN-CITY đang nhiễu, bạn gửi lại câu hỏi nhé!"
    except Exception as e:
        return f"⚠️ Lỗi kết nối Gemini ({type(e).__name__}). Hãy kiểm tra lại API Key hoặc model `{GEMINI_MODEL}`."


# ==============================================================================
# 4. GIAO DIỆN BONG BÓNG NỔI GÓC DƯỚI BÊN PHẢI MÀN HÌNH
# ==============================================================================
def _inject_floating_widget_css(is_open):
    """Định vị khung Chatbot cố định ở góc dưới bên phải màn hình."""
    if not is_open:
        st.markdown(
            """
            <style>
            .st-key-fin_ai_floating_box {
                position: fixed !important;
                bottom: 46px !important;
                right: 22px !important;
                width: auto !important;
                max-width: 315px !important;
                z-index: 999999 !important;
            }
            .st-key-fin_ai_floating_box button {
                background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%) !important;
                border: 1.5px solid #38BDF8 !important;
                border-radius: 999px !important;
                padding: 10px 18px !important;
                box-shadow: 0 10px 28px rgba(2, 132, 199, 0.45) !important;
                text-align: left !important;
                transition: transform 0.18s ease, box-shadow 0.18s ease !important;
            }
            .st-key-fin_ai_floating_box button:hover {
                transform: translateY(-2px) !important;
                border-color: #FBBF24 !important;
                box-shadow: 0 14px 32px rgba(251, 191, 36, 0.35) !important;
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
                width: 385px !important;
                max-width: calc(100vw - 28px) !important;
                background: rgba(9, 14, 28, 0.97) !important;
                backdrop-filter: blur(14px) !important;
                border: 1.5px solid #38BDF8 !important;
                border-radius: 18px !important;
                padding: 12px 14px 10px 14px !important;
                box-shadow: 0 16px 44px rgba(0, 0, 0, 0.82) !important;
                z-index: 999999 !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )


def render_ai_chatbot():
    """Hiển thị bong bóng chat nổi ở góc dưới bên phải trang."""
    if "fin_chat_history" not in st.session_state:
        st.session_state.fin_chat_history = [
            {
                "role": "assistant",
                "content": "Chào bạn! Tôi là **Trợ lý AI FIN-CITY**. Bạn cần giải đáp luật chơi, tính năng trong game hay phân tích cách chia vốn vòng này?",
            }
        ]
    if "fin_chat_open" not in st.session_state:
        st.session_state.fin_chat_open = False

    is_open = st.session_state.fin_chat_open
    _inject_floating_widget_css(is_open)

    with st.container(key="fin_ai_floating_box"):
        if not is_open:
            pill_label = "🤖 Trợ lý AI FIN-CITY\nEm sẵn sàng hỗ trợ Nhà Đầu Tư ✨"
            if st.button(pill_label, key="btn_open_fin_ai"):
                st.session_state.fin_chat_open = True
                st.rerun()
            return

        h_left, h_clear, h_close = st.columns([3.2, 0.9, 0.9])
        with h_left:
            st.markdown(
                "<div style='font-size:14px; font-weight:800; color:#38BDF8; padding-top:4px;'>"
                "🤖 Trợ lý AI FIN-CITY</div>",
                unsafe_allow_html=True,
            )
        with h_clear:
            if st.button("🗑️", help="Xóa lịch sử chat", use_container_width=True, key="btn_clear_fin_ai"):
                st.session_state.fin_chat_history = st.session_state.fin_chat_history[:1]
                st.rerun()
        with h_close:
            if st.button("✖", help="Thu nhỏ khung chat", use_container_width=True, key="btn_close_fin_ai"):
                st.session_state.fin_chat_open = False
                st.rerun()

        q1, q2, q3 = st.columns(3)
        quick_prompt = None
        with q1:
            if st.button("📊 Vòng này", use_container_width=True, key="ai_q_round"):
                quick_prompt = "Phân tích tình hình vòng hiện tại của tôi và gợi ý cách chia vốn."
        with q2:
            if st.button("📘 Luật & Tính năng", use_container_width=True, key="ai_q_rules"):
                quick_prompt = "Giải thích ngắn gọn các tính năng chính và cách thắng trong FIN-CITY 2077."
        with q3:
            if st.button("🃏 Thẻ & Chợ Đen", use_container_width=True, key="ai_q_cards"):
                quick_prompt = "Thẻ chiến thuật, bán khống và Chợ Đen hoạt động như thế nào?"

        chat_box = st.container(height=245)
        with chat_box:
            for msg in st.session_state.fin_chat_history:
                avatar = "🤖" if msg["role"] == "assistant" else "🧑‍💼"
                with st.chat_message(msg["role"], avatar=avatar):
                    st.markdown(msg["content"])

        with st.form("fin_ai_chat_form", clear_on_submit=True):
            c_in, c_send = st.columns([3.6, 1.1])
            with c_in:
                typed_msg = st.text_input(
                    "Hỏi AI:",
                    placeholder="Hỏi mọi thứ về FIN-CITY 2077...",
                    label_visibility="collapsed",
                )
            with c_send:
                submitted = st.form_submit_button("Gửi", type="primary", use_container_width=True)

        final_question = quick_prompt or (typed_msg.strip() if submitted and typed_msg.strip() else None)
        if final_question:
            st.session_state.fin_chat_history.append({"role": "user", "content": final_question})
            with st.spinner("Đang tra cứu dữ liệu FIN-CITY..."):
                reply = _ask_gemini(final_question)
            st.session_state.fin_chat_history.append({"role": "assistant", "content": reply})
            st.rerun()
