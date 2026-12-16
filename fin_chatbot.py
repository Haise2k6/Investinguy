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


def _build_game_context():
    """Đọc nhanh tình hình ván đấu hiện tại để AI tư vấn sát thực tế."""
    p_name = st.session_state.get("player_name", "Nhà đầu tư")
    diff = st.session_state.get("diff_name", "Chưa chọn chế độ")
    rnd = st.session_state.get("current_round", 1)
    max_rnd = st.session_state.get("max_rounds", 6)
    cap = st.session_state.get("current_capital", 100_000_000)
    target = st.session_state.get("target_profit", 40_000_000)
    scen = st.session_state.get("scenario", {})
    scen_title = scen.get("title", "Thị trường đang khởi động") if isinstance(scen, dict) else str(scen)
    rumor = st.session_state.get("current_rumor", {})
    rumor_txt = rumor.get("text", "Không có") if isinstance(rumor, dict) else str(rumor)

    return (
        f"Người chơi: {p_name} | Chế độ: {diff} | Vòng: {rnd}/{max_rnd} | "
        f"Vốn hiện tại: {cap:,.0f} VNĐ | Mục tiêu lãi: +{target:,.0f} VNĐ | "
        f"Tin vĩ mô vòng này: {scen_title} | Tin đồn: {rumor_txt}."
    )


def _ask_gemini(user_prompt):
    """Gửi câu hỏi kèm ngữ cảnh game tới Gemini API."""
    client = get_ai_client()
    if client is None:
        return "⚠️ Chưa cấu hình `GOOGLE_API_KEY` trong Streamlit Secrets nên FIN-AI chưa thể kết nối."

    system_prompt = (
        "Bạn là FIN-AI 2077 — trợ lý cố vấn tài chính cyberpunk trong game đầu tư FIN-CITY 2077. "
        "Hãy trả lời bằng tiếng Việt ngắn gọn, súc tích (tối đa 4-5 câu), giọng điệu thông minh, thực tế. "
        "Dựa vào dữ liệu ván đấu sau để gợi ý phân bổ vốn giữa 5 kênh (Trái phiếu, Vàng SJC, Cổ phiếu VN30, Tech/AI, Crypto) "
        "hoặc giải thích kiến thức tài chính cho người chơi (không tiết lộ trước kết quả ngẫu nhiên):\n"
        f"{_build_game_context()}"
    )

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
                temperature=0.7,
                max_output_tokens=450,
            ),
        )
        return (response.text or "").strip() or "FIN-AI đang nhiễu sóng tín hiệu, bạn thử hỏi lại nhé!"
    except Exception as e:
        return f"⚠️ Lỗi kết nối Gemini ({type(e).__name__}). Hãy kiểm tra lại API Key hoặc tên model `{GEMINI_MODEL}`."


def render_ai_chatbot():
    """Hiển thị khung Chatbot FIN-AI 2077 ngay trong giao diện game."""
    if "fin_chat_history" not in st.session_state:
        st.session_state.fin_chat_history = [
            {
                "role": "assistant",
                "content": "Chào cư dân FIN-CITY! Tôi là **FIN-AI 2077**. Bạn cần phân tích tin tức vòng này hay hỏi cách chia tỷ trọng vốn?",
            }
        ]

    with st.expander("🤖 TRỢ LÝ CỐ VẤN TÀI CHÍNH AI (FIN-AI 2077)", expanded=False):
        # 3 nút hỏi nhanh giúp người chơi (và thầy cô chấm bài) test ngay bằng 1 click
        q1, q2, q3, q4 = st.columns([1.3, 1.3, 1.3, 0.7])
        quick_prompt = None
        with q1:
            if st.button("📊 Phân tích vòng này", use_container_width=True, key="ai_q_round"):
                quick_prompt = "Hãy phân tích bối cảnh thị trường vòng này và gợi ý cách chia vốn hợp lý."
        with q2:
            if st.button("🛡️ Cách phòng thủ an toàn", use_container_width=True, key="ai_q_safe"):
                quick_prompt = "Tôi muốn bảo toàn vốn và tránh sập hầm thì nên ưu tiên kênh nào?"
        with q3:
            if st.button("🪙 Có nên vào Crypto?", use_container_width=True, key="ai_q_crypto"):
                quick_prompt = "Với tình hình hiện tại, tôi có nên rót vốn vào Crypto hay Tech/AI không?"
        with q4:
            if st.button("🗑️ Xóa", use_container_width=True, key="ai_q_clear"):
                st.session_state.fin_chat_history = st.session_state.fin_chat_history[:1]
                st.rerun()

        # Hiển thị lịch sử hội thoại
        chat_box = st.container(height=260)
        with chat_box:
            for msg in st.session_state.fin_chat_history:
                avatar = "🤖" if msg["role"] == "assistant" else "🧑‍💼"
                with st.chat_message(msg["role"], avatar=avatar):
                    st.markdown(msg["content"])

        # Form nhập câu hỏi từ người chơi
        with st.form("fin_ai_chat_form", clear_on_submit=True):
            c_in, c_send = st.columns([4, 1])
            with c_in:
                typed_msg = st.text_input(
                    "Hỏi FIN-AI:",
                    placeholder="Nhập câu hỏi đầu tư (VD: Trái phiếu và Vàng khác nhau thế nào?)...",
                    label_visibility="collapsed",
                )
            with c_send:
                submitted = st.form_submit_button("Gửi 🚀", type="primary", use_container_width=True)

        final_question = quick_prompt or (typed_msg.strip() if submitted and typed_msg.strip() else None)
        if final_question:
            st.session_state.fin_chat_history.append({"role": "user", "content": final_question})
            with st.spinner("FIN-AI đang phân tích dữ liệu thị trường..."):
                reply = _ask_gemini(final_question)
            st.session_state.fin_chat_history.append({"role": "assistant", "content": reply})
            st.rerun()
