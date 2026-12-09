import streamlit as st
from datetime import datetime
from zoneinfo import ZoneInfo

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")

def _now_vn_str():
    return datetime.now(VN_TZ).strftime("%H:%M:%S %d/%m/%Y")

@st.cache_resource
def get_server_telemetry():
    """Bộ nhớ dùng chung toàn server để lưu dữ liệu người chơi giữa các phiên."""
    return {
        "players": {},          # Danh sách hồ sơ từng người chơi
        "matches": [],          # Lịch sử chi tiết các trận đã đấu
        "alloc_totals": {       # Tổng tỷ trọng người chơi rót vào từng kênh
            "bonds": 0,
            "gold": 0,
            "stocks": 0,
            "tech": 0,
            "crypto": 0,
        },
        "alloc_rounds": 0,
        "announcement": {
            "text": "",
            "type": "info",     # info | warning | danger
        },
    }

def track_player_activity(player_name, diff_name="", fin_coins=0):
    """Ghi nhận âm thầm khi người chơi truy cập hoặc tương tác trong game."""
    name = (player_name or "").strip()
    if not name or name == "Nhà Đầu Tư Mới":
        return
    store = get_server_telemetry()
    now_str = _now_vn_str()
    key = name.lower()

    if key not in store["players"]:
        store["players"][key] = {
            "Tên người chơi": name,
            "Lần đầu vào": now_str,
            "Hoạt động cuối": now_str,
            "Số trận đã đấu": 0,
            "Số trận thắng": 0,
            "ROI cao nhất (%)": 0.0,
            "Vốn đỉnh cao (VNĐ)": 0,
            "Chế độ gần nhất": diff_name.split("•")[0].strip() if diff_name else "Chưa chọn",
            "Hệ đầu tư": "Chưa xác định",
            "FinCoin hiện có": int(fin_coins),
        }
    else:
        p = store["players"][key]
        p["Tên người chơi"] = name
        p["Hoạt động cuối"] = now_str
        p["FinCoin hiện có"] = int(fin_coins)
        if diff_name:
            p["Chế độ gần nhất"] = diff_name.split("•")[0].strip()

def track_round_allocation(allocations):
    """Thống kê ngầm thói quen phân bổ vốn của người chơi qua từng vòng."""
    if not allocations:
        return
    store = get_server_telemetry()
    for k in store["alloc_totals"]:
        store["alloc_totals"][k] += int(allocations.get(k, 0))
    store["alloc_rounds"] += 1

def track_match_end(player_name, diff_name, seed_code, init_cap, final_cap, roi_pct, is_win, archetype_title=""):
    """Ghi nhận kết quả đầy đủ ngay khi người chơi hoàn thành một trận."""
    name = (player_name or "Ẩn danh").strip()
    store = get_server_telemetry()
    now_str = _now_vn_str()
    short_diff = diff_name.split("•")[0].strip() if diff_name else "N/A"
    roi_val = round(float(roi_pct), 1)

    # 1. Lưu vào nhật ký trận đấu (giữ 300 trận gần nhất)
    store["matches"].insert(0, {
        "Thời gian": now_str,
        "Người chơi": name,
        "Chế độ": short_diff,
        "Mã trận": seed_code,
        "Vốn đầu": int(init_cap),
        "Vốn cuối": int(final_cap),
        "Lời / Lỗ": int(final_cap - init_cap),
        "ROI (%)": roi_val,
        "Kết quả": "🏆 Thắng" if is_win else "💥 Thua",
        "Hệ đầu tư": archetype_title or "N/A",
    })
    del store["matches"][300:]

    # 2. Cập nhật chỉ số tích lũy của người chơi đó
    track_player_activity(name, diff_name, st.session_state.get("fin_coins", 0))
    key = name.lower()
    if key in store["players"]:
        p = store["players"][key]
        p["Số trận đã đấu"] += 1
        if is_win:
            p["Số trận thắng"] += 1
        if roi_val > p["ROI cao nhất (%)"]:
            p["ROI cao nhất (%)"] = roi_val
        if int(final_cap) > p["Vốn đỉnh cao (VNĐ)"]:
            p["Vốn đỉnh cao (VNĐ)"] = int(final_cap)
        if archetype_title:
            p["Hệ đầu tư"] = archetype_title

def render_server_announcement():
    """Chỉ hiện thông báo trên màn hình người chơi khi Admin bật thông báo."""
    store = get_server_telemetry()
    ann = store.get("announcement", {})
    msg = (ann.get("text") or "").strip()
    if not msg:
        return
    a_type = ann.get("type", "info")
    styles = {
        "info": ("rgba(14, 116, 144, 0.35)", "#38BDF8", "📢 THÔNG BÁO TỪ BAN QUẢN TRỊ"),
        "warning": ("rgba(146, 64, 14, 0.42)", "#FBBF24", "⚠️ CẢNH BÁO HỆ THỐNG"),
        "danger": ("rgba(136, 19, 55, 0.48)", "#FB7185", "🚨 SỰ KIỆN KHẨN CẤP"),
    }
    bg, border, title = styles.get(a_type, styles["info"])
    st.markdown(
        f"""
        <div style="background:{bg}; border:1.5px solid {border}; border-radius:14px;
                    padding:10px 14px; margin-bottom:10px;">
            <div style="font-size:11.5px; font-weight:900; color:{border};">{title}</div>
            <div style="font-size:14px; font-weight:700; color:#F8FAFC; margin-top:2px;">{msg}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
