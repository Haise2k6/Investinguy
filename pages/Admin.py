import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import json
import zlib
import base64
from fin_telemetry import get_server_telemetry

st.set_page_config(
    page_title="FIN-CITY 2077 | Private Admin",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Ẩn menu mặc định để giao diện gọn gàng
st.markdown("""
<style>
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stSidebar"] { display: none !important; }
html, body, [class*="css"] { background-color: #050811; color: #F8FAFC; }
</style>
""", unsafe_allow_html=True)

# Lấy mật khẩu từ Streamlit Cloud Secrets (nếu chưa cài thì dùng mặc định FIN2077ADMIN)
SECRET_ADMIN_PASS = st.secrets.get("ADMIN_PASSWORD", "FIN2077ADMIN")

# ==============================================================================
# CỔNG ĐĂNG NHẬP BẢO MẬT (CHỈ MÌNH BẠN MỚI CÓ MẬT KHẨU)
# ==============================================================================
if not st.session_state.get("private_admin_ok", False):
    st.markdown("## 🔐 KHU VỰC QUẢN TRỊ NỘI BỘ — FIN-CITY 2077")
    st.caption("Trang này chỉ dành riêng cho chủ sở hữu hệ thống. Vui lòng xác thực mật khẩu.")
    col1, col2 = st.columns([2, 1])
    with col1:
        pwd = st.text_input("Mật khẩu Admin:", type="password", placeholder="Nhập mật khẩu quản trị...", label_visibility="collapsed")
    with col2:
        if st.button("🔓 Truy Cập Hệ Thống", type="primary", use_container_width=True):
            if pwd == SECRET_ADMIN_PASS:
                st.session_state.private_admin_ok = True
                st.rerun()
            else:
                st.error("❌ Sai mật khẩu truy cập!")
    st.stop()

# ==============================================================================
# GIAO DIỆN DASHBOARD DÀNH RIÊNG CHO BẠN
# ==============================================================================
store = get_server_telemetry()
players_list = list(store["players"].values())
matches_list = store["matches"]

h1, h2, h3 = st.columns([3, 1, 1])
with h1:
    st.markdown("## 🛡️ BẢNG ĐIỀU KHIỂN DỮ LIỆU NGƯỜI CHƠI (PRIVATE)")
with h2:
    if st.button("🔄 Làm Mới Dữ Liệu", use_container_width=True):
        st.rerun()
with h3:
    if st.button("🔒 Đăng Xuất", use_container_width=True):
        st.session_state.private_admin_ok = False
        st.rerun()

# --- 4 CHỈ SỐ TỔNG QUAN SERVER ---
total_players = len(players_list)
total_matches = len(matches_list)
win_matches = sum(1 for m in matches_list if "Thắng" in m["Kết quả"])
win_rate = (win_matches / total_matches * 100.0) if total_matches > 0 else 0.0
avg_roi = (sum(m["ROI (%)"] for m in matches_list) / total_matches) if total_matches > 0 else 0.0

k1, k2, k3, k4 = st.columns(4)
k1.metric("👥 Tổng Người Chơi", f"{total_players} người")
k2.metric("🎮 Tổng Trận Đã Đấu", f"{total_matches} trận")
k3.metric("🏆 Tỷ Lệ Thắng Toàn Server", f"{win_rate:.1f}%")
k4.metric("📈 ROI Trung Bình", f"{avg_roi:+.1f}%")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "👥 Danh Sách Người Chơi",
    "📜 Nhật Ký Từng Trận Đấu",
    "📊 Hành Vi Phân Bổ Vốn",
    "📢 Thông Báo & Soi Hộ Chiếu",
])

# ------------------------------------------------------------------------------
# TAB 1: DANH SÁCH NGƯỜI CHƠI CHI TIẾT
# ------------------------------------------------------------------------------
with tab1:
    st.subheader("👥 Hồ Sơ Các Người Chơi Đã Tham Gia")
    if players_list:
        df_players = pd.DataFrame(players_list)
        search_q = st.text_input("🔍 Tìm nhanh theo tên người chơi:", placeholder="Nhập tên...")
        if search_q.strip():
            df_players = df_players[df_players["Tên người chơi"].str.contains(search_q.strip(), case=False, na=False)]

        st.dataframe(df_players, use_container_width=True, hide_index=True)

        csv_players = df_players.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "📥 Tải Danh Sách Người Chơi (.CSV)",
            data=csv_players,
            file_name="fincity_players.csv",
            mime="text/csv",
        )
    else:
        st.info("Chưa có người chơi nào ghi nhận dữ liệu kể từ lúc server khởi động.")

# ------------------------------------------------------------------------------
# TAB 2: NHẬT KÝ TỪNG TRẬN ĐẤU
# ------------------------------------------------------------------------------
with tab2:
    st.subheader("📜 Lịch Sử Chi Tiết Các Trận Đấu")
    if matches_list:
        df_matches = pd.DataFrame(matches_list)
        f1, f2 = st.columns(2)
        with f1:
            filter_res = st.selectbox("Lọc theo kết quả:", ["Tất cả", "🏆 Thắng", "💥 Thua"])
        with f2:
            filter_player = st.text_input("Lọc theo tên người chơi:", key="flt_match_p")

        if filter_res != "Tất cả":
            df_matches = df_matches[df_matches["Kết quả"] == filter_res]
        if filter_player.strip():
            df_matches = df_matches[df_matches["Người chơi"].str.contains(filter_player.strip(), case=False, na=False)]

        st.dataframe(df_matches, use_container_width=True, hide_index=True)

        c_dl, c_clr = st.columns([1.5, 1])
        with c_dl:
            csv_matches = df_matches.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "📥 Tải Lịch Sử Trận Đấu (.CSV)",
                data=csv_matches,
                file_name="fincity_matches.csv",
                mime="text/csv",
            )
        with c_clr:
            if st.button("🗑️ Xóa Nhật Ký Trận Đấu"):
                store["matches"].clear()
                st.rerun()
    else:
        st.info("Chưa có trận đấu nào hoàn thành.")

# ------------------------------------------------------------------------------
# TAB 3: PHÂN TÍCH HÀNH VI ĐẶT VỐN CỦA NGƯỜI CHƠI
# ------------------------------------------------------------------------------
with tab3:
    st.subheader("📊 Xu Hướng Rót Vốn Của Toàn Bộ Người Chơi")
    rounds_cnt = store["alloc_rounds"]
    if rounds_cnt > 0:
        totals = store["alloc_totals"]
        labels = ["🏦 Trái phiếu", "🥇 Vàng SJC", "📈 Cổ phiếu VN30", "🚀 Tech / AI", "🪙 Crypto"]
        keys = ["bonds", "gold", "stocks", "tech", "crypto"]
        avgs = [round(totals[k] / rounds_cnt, 1) for k in keys]

        fig = go.Figure(data=[
            go.Bar(
                x=labels,
                y=avgs,
                text=[f"{v}%" for v in avgs],
                textposition="auto",
                marker_color=["#2DD4BF", "#FBBF24", "#38BDF8", "#FB7185", "#C084FC"],
            )
        ])
        fig.update_layout(
            title=f"Tỷ trọng phân bổ trung bình qua {rounds_cnt} lượt đặt lệnh của người chơi",
            yaxis_title="Tỷ trọng trung bình (%)",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(15,23,42,0.6)",
            font=dict(color="#F8FAFC"),
            height=380,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Chưa có dữ liệu đặt lệnh nào được ghi nhận.")

# ------------------------------------------------------------------------------
# TAB 4: PHÁT THÔNG BÁO SERVER & SOI MÃ HỘ CHIẾU NGƯỜI CHƠI
# ------------------------------------------------------------------------------
with tab4:
    st.subheader("📢 Gửi Thông Báo Lên Màn Hình Tất Cả Người Chơi")
    cur_ann = store.get("announcement", {"text": "", "type": "info"})
    new_ann_txt = st.text_input(
        "Nội dung thông báo (để trống và bấm Lưu để tắt thông báo):",
        value=cur_ann.get("text", ""),
        placeholder="VD: Giải đấu cuối tuần bắt đầu! Top 1 ROI nhận quà đặc biệt...",
    )
    new_ann_type = st.selectbox(
        "Kiểu thông báo:",
        options=["info", "warning", "danger"],
        format_func=lambda x: {"info": "🔵 Tin tức (Xanh)", "warning": "🟡 Cảnh báo (Vàng)", "danger": "🔴 Khẩn cấp (Đỏ)"}[x],
    )
    if st.button("💾 Cập Nhật Thông Báo Server", type="primary"):
        store["announcement"] = {"text": new_ann_txt.strip(), "type": new_ann_type}
        st.success("Đã cập nhật thông báo lên màn hình người chơi!")

    st.divider()
    st.subheader("🛂 Giải Mã Hộ Chiếu Người Chơi (`FINPASS-`)")
    pass_in = st.text_input("Dán mã FINPASS-... của người chơi vào đây để xem chi tiết tài khoản:")
    if pass_in.strip().startswith("FINPASS-"):
        try:
            token = pass_in.strip()[len("FINPASS-"):]
            decoded = json.loads(zlib.decompress(base64.urlsafe_b64decode(token)).decode("utf-8"))
            st.json(decoded)
        except Exception as e:
            st.error(f"Mã không hợp lệ: {e}")
