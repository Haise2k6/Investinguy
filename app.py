import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import random

# --- CẤU HÌNH TRANG & CSS CLAYMORPHISM ---
st.set_page_config(
    page_title="FIN-SURVIVE | Game Đầu Tư & Tự Do Tài Chính",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Phong cách thẻ bo tròn nổi khối (Soft Fintech / Claymorphism) */
    .stMetric {
        background-color: #ffffff;
        padding: 16px;
        border-radius: 18px;
        border: 1px solid #e6eaf0;
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.06);
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 20px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.04);
    }
    .rumor-box {
        background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%);
        color: #5d4037;
        padding: 16px 20px;
        border-radius: 16px;
        border-left: 6px solid #ffb300;
        margin-bottom: 16px;
        font-size: 15px;
    }
    .event-box {
        background: linear-gradient(135deg, #ede7f6 0%, #d1c4e9 100%);
        color: #311b92;
        padding: 20px;
        border-radius: 18px;
        border-left: 6px solid #673ab7;
        margin-bottom: 16px;
    }
    .badge-title {
        font-size: 28px;
        font-weight: 800;
        color: #0f766e;
    }
</style>
""", unsafe_allow_html=True)

# --- HÀM HỖ TRỢ ---
def fmt_vnd(val):
    return f"{val:,.0f} đ"

def fmt_tr(val):
    return f"{val / 1_000_000:,.1f} tr"

# --- DỮ LIỆU MÔ HÌNH KINH DOANH & BIẾN CỐ ---
BUSINESS_CATALOG = [
    {"id": "coffee", "name": "☕ Xe Cà Phê Mang Đi", "cost": 30_000_000, "income": 4_200_000, "stress": 4, "desc": "Vốn nhỏ, thu hồi vốn nhanh sau ~7 tháng."},
    {"id": "shop", "name": "📦 Shop Thương Mại Điện Tử", "cost": 75_000_000, "income": 11_500_000, "stress": 7, "desc": "Dòng tiền tốt nhưng cần theo dõi đơn hàng."},
    {"id": "airbnb", "name": "🏢 Căn Hộ Cho Thuê (Sublease)", "cost": 160_000_000, "income": 25_000_000, "stress": 5, "desc": "Thu nhập thụ động lớn, giúp sớm đạt tự do tài chính."},
]

EVENTS_POOL = [
    {
        "title": "📱 Cơn sốt điện thoại mới ra mắt",
        "desc": "Hãng ra mắt mẫu máy mới cực đẹp. Cửa hàng mời chào mua trả góp 0% (phí chuyển đổi 2 triệu), tổng giá 28 triệu.",
        "options": [
            {"label": "Mua luôn cho bằng bạn bè (-28tr, -15 Stress)", "cash": -28_000_000, "stress": -15, "iq": 0, "salary": 0},
            {"label": "Bỏ qua, dùng tiếp máy cũ (+5 IQ, +5 Stress)", "cash": 0, "stress": 5, "iq": 5, "salary": 0},
        ]
    },
    {
        "title": "🍻 Bạn thân rủ góp vốn mở quán nhậu",
        "desc": "Bạn thân cấp 3 rủ góp 40 triệu mở quán bia vỉa hè, hứa hẹn 'lời gấp đôi sau 3 tháng'.",
        "options": [
            {"label": "Góp vốn thử vận may (-40tr, hên xui nhận lại 0đ hoặc 80tr)", "special": "gamble_friend"},
            {"label": "Từ chối khéo, giữ tiền đầu tư bài bản (+5 IQ)", "cash": 0, "stress": 0, "iq": 5, "salary": 0},
        ]
    },
    {
        "title": "💼 Sếp đề nghị nhận thêm dự án khó",
        "desc": "Công ty có dự án gấp. Nếu nhận, bạn được thưởng nóng 15 triệu và tăng lương 2 triệu/tháng nhưng sẽ rất áp lực.",
        "options": [
            {"label": "Nhận kèo! (+15tr, +2tr lương/tháng, +22 Stress)", "cash": 15_000_000, "stress": 22, "iq": 5, "salary": 2_000_000},
            {"label": "Từ chối để giữ cân bằng cuộc sống (-10 Stress)", "cash": 0, "stress": -10, "iq": 0, "salary": 0},
        ]
    },
    {
        "title": "🚑 Xe máy hỏng nặng bất ngờ",
        "desc": "Chiếc xe đi làm hàng ngày đột ngột hỏng động cơ giữa đường.",
        "options": [
            {"label": "Sửa dứt điểm tại hãng (-6tr, +5 Stress)", "cash": -6_000_000, "stress": 5, "iq": 0, "salary": 0},
            {"label": "Sửa tạm giá rẻ (-2tr, nhưng tăng 12 Stress vì hay hỏng vặt)", "cash": -2_000_000, "stress": 12, "iq": 0, "salary": 0},
        ]
    },
    {
        "title": "🎓 Khóa học đầu tư chuyên sâu",
        "desc": "Một chuyên gia tài chính uy tín mở khóa học phân tích chu kỳ vĩ mô thực chiến với học phí 10 triệu.",
        "options": [
            {"label": "Đóng tiền đi học (-10tr, +18 IQ, +1tr lương/tháng)", "cash": -10_000_000, "stress": 5, "iq": 18, "salary": 1_000_000},
            {"label": "Tự đọc sách miễn phí (+4 IQ)", "cash": 0, "stress": 0, "iq": 4, "salary": 0},
        ]
    }
]

ECONOMY_STATES = {
    "🚀 Bùng nổ": {"gold": (-0.02, 0.04), "stock": (0.04, 0.14), "crypto": (0.08, 0.45)},
    "🌤️ Ổn định": {"gold": (0.00, 0.03), "stock": (0.01, 0.06), "crypto": (-0.12, 0.18)},
    "🔥 Lạm phát": {"gold": (0.05, 0.13), "stock": (-0.06, 0.03), "crypto": (-0.20, 0.15)},
    "⛈️ Suy thoái": {"gold": (0.03, 0.10), "stock": (-0.15, -0.03), "crypto": (-0.40, -0.05)},
}

# --- KHỞI TẠO GAME ---
def generate_next_cycle_and_rumor(iq):
    next_eco = random.choice(list(ECONOMY_STATES.keys()))
    accuracy = min(0.95, 0.50 + iq * 0.0045)
    is_true = random.random() < accuracy

    displayed_eco = next_eco if is_true else random.choice([k for k in ECONOMY_STATES.keys() if k != next_eco])
    rumor_texts = {
        "🚀 Bùng nổ": "Giới phân tích rỉ tai nhau: Dòng tiền giá rẻ sắp đổ mạnh vào Cổ phiếu và Crypto tháng tới!",
        "🌤️ Ổn định": "Chuyên gia nhận định: Thị trường tháng tới khá êm đềm, chưa có sóng lớn.",
        "🔥 Lạm phát": "Tin nóng: Giá xăng dầu và thực phẩm tăng mạnh, nhiều người đang đổ xô đi mua Vàng trú ẩn!",
        "⛈️ Suy thoái": "Cảnh báo đỏ: Doanh nghiệp cắt giảm nhân sự, chứng khoán và tiền số có nguy cơ lao dốc!",
    }
    return next_eco, rumor_texts[displayed_eco], int(accuracy * 100)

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

    st.session_state.assets = {
        "gold": {"name": "🥇 Vàng SJC", "price": 8_000_000, "units": 0.0, "cost_basis": 0.0, "last_chg": 0.0},
        "stock": {"name": "📈 Quỹ VN30", "price": 1_000_000, "units": 0.0, "cost_basis": 0.0, "last_chg": 0.0},
        "crypto": {"name": "🪙 Crypto / Meme", "price": 5_000_000, "units": 0.0, "cost_basis": 0.0, "last_chg": 0.0},
    }
    st.session_state.businesses = {"coffee": 0, "shop": 0, "airbnb": 0}
    st.session_state.current_event = None
    st.session_state.game_over = False
    st.session_state.end_reason = ""
    st.session_state.logs = ["🎉 Chào mừng đến với FIN-SURVIVE! Bạn có 50 triệu vốn khởi điểm và 36 tháng để bứt phá."]

    next_eco, rumor, acc = generate_next_cycle_and_rumor(st.session_state.iq)
    st.session_state.next_economy = next_eco
    st.session_state.rumor = rumor
    st.session_state.rumor_acc = acc

    st.session_state.history = [{
        "Tháng": 1,
        "Tổng tài sản (tr)": 50.0,
        "Tiền mặt & Tiết kiệm (tr)": 50.0,
        "Đầu tư & Kinh doanh (tr)": 0.0
    }]

if "month" not in st.session_state:
    init_game()

# --- TÍNH TOÁN CHỈ SỐ TỔNG ---
def calc_metrics():
    inv_val = sum(a["units"] * a["price"] for a in st.session_state.assets.values())
    biz_val = sum(st.session_state.businesses[b["id"]] * b["cost"] * 0.8 for b in BUSINESS_CATALOG)
    passive_income = sum(st.session_state.businesses[b["id"]] * b["income"] for b in BUSINESS_CATALOG) + (st.session_state.savings * 0.005)
    net_worth = st.session_state.cash + st.session_state.savings + inv_val + biz_val
    return net_worth, inv_val, biz_val, passive_income

# --- XỬ LÝ QUA THÁNG MỚI ---
def advance_month():
    # 1. Cập nhật chu kỳ kinh tế & giá tài sản
    eco = st.session_state.next_economy
    st.session_state.economy = eco
    ranges = ECONOMY_STATES[eco]

    for key, asset in st.session_state.assets.items():
        low, high = ranges[key]
        pct = random.uniform(low, high)
        asset["price"] = max(100_000, asset["price"] * (1 + pct))
        asset["last_chg"] = pct * 100

    # 2. Tính dòng tiền tháng mới
    interest = st.session_state.savings * 0.005  # 6%/năm
    st.session_state.savings += interest

    biz_income = sum(st.session_state.businesses[b["id"]] * b["income"] for b in BUSINESS_CATALOG)
    biz_stress = sum(st.session_state.businesses[b["id"]] * b["stress"] for b in BUSINESS_CATALOG)

    # Lạm phát làm tăng chi phí sinh hoạt tạm thời
    living_cost = st.session_state.expenses * (1.15 if eco == "🔥 Lạm phát" else 1.0)
    net_cashflow = st.session_state.salary + biz_income - living_cost
    st.session_state.cash += net_cashflow

    # 3. Tính Stress (nắm giữ Crypto nhiều làm tăng Stress)
    crypto_val = st.session_state.assets["crypto"]["units"] * st.session_state.assets["crypto"]["price"]
    net_worth, inv_val, biz_val, passive_income = calc_metrics()
    crypto_ratio = (crypto_val / net_worth) if net_worth > 0 else 0
    crypto_stress = 12 if crypto_ratio > 0.35 else (5 if crypto_ratio > 0.1 else 0)

    st.session_state.stress = max(0, min(100, st.session_state.stress + biz_stress + crypto_stress - 3))

    st.session_state.logs.insert(
        0,
        f"📅 Tháng {st.session_state.month + 1} ({eco}): Thu nhập ròng {fmt_vnd(net_cashflow)} | Lãi tiết kiệm +{fmt_vnd(interest)}"
    )

    # 4. Kiểm tra Burnout (Stress = 100)
    if st.session_state.stress >= 100:
        st.session_state.cash -= 15_000_000
        st.session_state.stress = 50
        st.session_state.logs.insert(0, "🏥 CẢNH BÁO: Bạn bị kiệt sức (Stress 100%), phải nghỉ dưỡng & viện phí mất 15 triệu!")

    # 5. Xử lý âm tiền mặt (tự động rút tiết kiệm -> bán tháo)
    if st.session_state.cash < 0:
        deficit = -st.session_state.cash
        if st.session_state.savings >= deficit:
            st.session_state.savings -= deficit
            st.session_state.cash = 0
            st.session_state.logs.insert(0, f"⚠️ Hụt tiền mặt! Hệ thống tự rút {fmt_vnd(deficit)} từ quỹ tiết kiệm.")
        else:
            st.session_state.cash += st.session_state.savings
            st.session_state.savings = 0
            # Bán tháo tài sản nếu vẫn âm
            for key, asset in st.session_state.assets.items():
                if st.session_state.cash >= 0:
                    break
                val = asset["units"] * asset["price"]
                if val > 0:
                    st.session_state.cash += val * 0.95  # Phí bán tháo 5%
                    asset["units"] = 0.0
                    asset["cost_basis"] = 0.0
                    st.session_state.logs.insert(0, f"🚨 BÁN THÁO {asset['name']} (chịu phạt 5%) để trả nợ sinh hoạt!")

    # 6. Chuyển tháng & lưu lịch sử
    st.session_state.month += 1
    net_worth, inv_val, biz_val, passive_income = calc_metrics()

    st.session_state.history.append({
        "Tháng": st.session_state.month,
        "Tổng tài sản (tr)": round(net_worth / 1_000_000, 2),
        "Tiền mặt & Tiết kiệm (tr)": round((st.session_state.cash + st.session_state.savings) / 1_000_000, 2),
        "Đầu tư & Kinh doanh (tr)": round((inv_val + biz_val) / 1_000_000, 2),
    })

    # 7. Kiểm tra điều kiện kết thúc game
    if st.session_state.cash < 0 or net_worth <= 0:
        st.session_state.game_over = True
        st.session_state.end_reason = "bankrupt"
        return
    if st.session_state.month >= st.session_state.max_months:
        st.session_state.game_over = True
        st.session_state.end_reason = "completed"
        return

    # 8. Sinh tin đồn cho tháng kế tiếp & xác suất xảy ra biến cố (40%)
    next_eco, rumor, acc = generate_next_cycle_and_rumor(st.session_state.iq)
    st.session_state.next_economy = next_eco
    st.session_state.rumor = rumor
    st.session_state.rumor_acc = acc

    if random.random() < 0.40:
        st.session_state.current_event = random.choice(EVENTS_POOL)

# --- GIAO DIỆN SIDEBAR ---
net_worth, inv_val, biz_val, passive_income = calc_metrics()

with st.sidebar:
    st.title("💸 FIN-SURVIVE")
    st.caption("Mô phỏng 36 tháng Đầu tư & Khởi nghiệp")
    st.divider()

    st.subheader(f"⏳ Tháng {st.session_state.month} / {st.session_state.max_months}")
    st.progress(st.session_state.month / st.session_state.max_months)

    st.markdown(f"**Kinh tế hiện tại:** `{st.session_state.economy}`")
    st.markdown(f"**Lương tháng:** `{fmt_vnd(st.session_state.salary)}`")
    st.markdown(f"**Chi tiêu tháng:** `{fmt_vnd(st.session_state.expenses)}`")
    st.markdown(f"**Thu nhập thụ động:** `{fmt_vnd(passive_income)}/tháng`")

    st.divider()
    st.write(f"🧠 **IQ Tài chính:** {st.session_state.iq}/100")
    st.progress(st.session_state.iq / 100)

    stress_color = "🟢" if st.session_state.stress < 50 else ("🟡" if st.session_state.stress < 80 else "🔴")
    st.write(f"{stress_color} **Chỉ số Stress:** {st.session_state.stress}/100")
    st.progress(st.session_state.stress / 100)

    st.divider()
    st.subheader("🎯 Mục tiêu Tự Do Tài Chính")
    freedom_pct = min(100, int((passive_income / st.session_state.expenses) * 100))
    st.caption(f"Thu nhập thụ động phủ {freedom_pct}% chi phí sống")
    st.progress(freedom_pct / 100)

    st.divider()
    if st.button("🔄 Chơi lại từ đầu", use_container_width=True):
        init_game()
        st.rerun()

# --- MÀN HÌNH TỔNG KẾT KHI KẾT THÚC GAME ---
if st.session_state.game_over:
    st.balloons() if st.session_state.end_reason == "completed" else None
    st.title("🏆 BÁO CÁO TỔNG KẾT TÀI CHÍNH")

    if st.session_state.end_reason == "bankrupt":
        title = "💥 Chiến Binh Phá Sản"
        advice = "Bạn đã hết sạch tiền mặt và tài sản trước biến cố. Bài học: Luôn giữ Quỹ dự phòng (Tiết kiệm) ít nhất 3-6 tháng chi tiêu trước khi đầu tư mạo hiểm!"
    elif passive_income >= st.session_state.expenses and net_worth >= 350_000_000:
        title = "👑 Ông Hoàng Tự Do Tài Chính"
        advice = "Xuất sắc! Thu nhập thụ động của bạn đã vượt qua chi phí sống. Bạn làm chủ cả dòng tiền lẫn tâm lý đầu tư."
    elif net_worth >= 250_000_000:
        title = "🦁 Chiến Thần Lãi Kép"
        advice = "Tài sản tăng trưởng cực tốt! Nếu bạn xây thêm mô hình kinh doanh tạo dòng tiền thụ động, bạn sẽ đạt tự do tài chính sớm hơn nữa."
    else:
        title = "🛡️ Người Sống Sót An Toàn"
        advice = "Bạn đã vượt qua 36 tháng an toàn mà không phá sản, nhưng vẫn hơi dè dặt với các kênh tăng trưởng. Hãy thử tận dụng chu kỳ kinh tế mạnh tay hơn ở lượt sau!"

    with st.container(border=True):
        st.markdown(f"<div class='badge-title'>{title}</div>", unsafe_allow_html=True)
        st.write(advice)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Tổng tài sản cuối kỳ", fmt_tr(net_worth))
        c2.metric("Tăng trưởng vốn", f"{((net_worth - 50_000_000)/50_000_000)*100:+.1f}%")
        c3.metric("Thu nhập thụ động", f"{fmt_tr(passive_income)}/tháng")
        c4.metric("IQ Tài chính đạt được", f"{st.session_state.iq}/100")

    df_hist = pd.DataFrame(st.session_state.history)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_hist["Tháng"], y=df_hist["Tổng tài sản (tr)"], mode="lines+markers", name="Tổng tài sản (triệu đ)", fill="tozeroy", line=dict(color="#0f766e", width=3)))
    fig.update_layout(title="Hành trình tài sản qua 36 tháng", xaxis_title="Tháng", yaxis_title="Triệu VNĐ", height=380)
    st.plotly_chart(fig, use_container_width=True)

    if st.button("🚀 Chơi lượt mới với chiến lược khác", type="primary", use_container_width=True):
        init_game()
        st.rerun()
    st.stop()

# --- GIAO DIỆN CHÍNH KHI ĐANG CHƠI ---
col_top1, col_top2, col_top3, col_top4 = st.columns(4)
col_top1.metric("💎 Tổng Tài Sản (Net Worth)", fmt_tr(net_worth))
col_top2.metric("💵 Tiền Mặt Khả Dụng", fmt_tr(st.session_state.cash))
col_top3.metric("🏦 Quỹ Tiết Kiệm (6%/năm)", fmt_tr(st.session_state.savings))
col_top4.metric("📈 Giá Trị Đầu Tư & KD", fmt_tr(inv_val + biz_val))

# Hiển thị Tin đồn thị trường
st.markdown(
    f"<div class='rumor-box'>🔮 <b>Tin hành lang tháng tới</b> (Độ tin cậy theo IQ của bạn: <b>{st.session_state.rumor_acc}%</b>):<br>{st.session_state.rumor}</div>",
    unsafe_allow_html=True
)

# Hiển thị Biến cố (nếu có) — Phải xử lý trước khi qua tháng
if st.session_state.current_event is not None:
    ev = st.session_state.current_event
    st.markdown(f"<div class='event-box'><h4>⚡ BIẾN CỐ BẤT NGỜ: {ev['title']}</h4><p>{ev['desc']}</p></div>", unsafe_allow_html=True)
    ev_cols = st.columns(len(ev["options"]))
    for idx, opt in enumerate(ev["options"]):
        if ev_cols[idx].button(opt["label"], key=f"ev_{idx}", use_container_width=True, type="primary" if idx == 0 else "secondary"):
            if opt.get("special") == "gamble_friend":
                st.session_state.cash -= 40_000_000
                if random.random() < 0.45:
                    st.session_state.cash += 80_000_000
                    st.session_state.logs.insert(0, "🎉 Quán nhậu đông khách! Bạn thu về 80 triệu (lời 40 triệu).")
                else:
                    st.session_state.logs.insert(0, "💀 Quán nhậu ế ẩm phải đóng cửa! Bạn mất trắng 40 triệu góp vốn.")
            else:
                st.session_state.cash += opt["cash"]
                st.session_state.stress = max(0, min(100, st.session_state.stress + opt["stress"]))
                st.session_state.iq = min(100, st.session_state.iq + opt["iq"])
                st.session_state.salary += opt["salary"]
                st.session_state.logs.insert(0, f"⚡ Đã xử lý biến cố: {ev['title']}")
            st.session_state.current_event = None
            st.rerun()
else:
    if st.button("⏭️ KẾT THÚC THÁNG & NHẬN LƯƠNG", type="primary", use_container_width=True):
        advance_month()
        st.rerun()

# --- CÁC TAB HÀNH ĐỘNG ---
tab1, tab2, tab3, tab4 = st.tabs(["📊 Thị Trường Đầu Tư", "🏪 Khởi Nghiệp (Dòng Tiền)", "🧘 Nâng Cấp Bản Thân", "📈 Biểu Đồ & Nhật Ký"])

with tab1:
    # Khu vực Tiết kiệm
    with st.container(border=True):
        st.subheader("🏦 Quỹ Dự Phòng / Tiết Kiệm (Lãi 0.5%/tháng, 0 Stress)")
        sc1, sc2, sc3, sc4 = st.columns([2, 1, 1, 1])
        sav_amt = sc1.number_input("Số tiền gửi / rút (VNĐ)", min_value=0, value=5_000_000, step=1_000_000, key="sav_input")
        if sc2.button("Gửi tiết kiệm", use_container_width=True):
            if sav_amt <= st.session_state.cash:
                st.session_state.cash -= sav_amt
                st.session_state.savings += sav_amt
                st.rerun()
            else:
                st.warning("Không đủ tiền mặt!")
        if sc3.button("Rút tiết kiệm", use_container_width=True):
            if sav_amt <= st.session_state.savings:
                st.session_state.savings -= sav_amt
                st.session_state.cash += sav_amt
                st.rerun()
            else:
                st.warning("Số dư tiết kiệm không đủ!")
        if sc4.button("Rút toàn bộ", use_container_width=True):
            st.session_state.cash += st.session_state.savings
            st.session_state.savings = 0
            st.rerun()

    # Khu vực 3 tài sản biến động
    cols = st.columns(3)
    for idx, (key, asset) in enumerate(st.session_state.assets.items()):
        with cols[idx]:
            with st.container(border=True):
                st.subheader(asset["name"])
                st.metric(
                    "Giá hiện tại",
                    fmt_vnd(asset["price"]),
                    delta=f"{asset['last_chg']:+.1f}% tháng trước" if st.session_state.month > 1 else None
                )
                cur_val = asset["units"] * asset["price"]
                pnl = cur_val - asset["cost_basis"]
                st.write(f"Đang giữ: **{fmt_vnd(cur_val)}**")
                if asset["cost_basis"] > 0:
                    st.caption(f"Lời/Lỗ tạm tính: **{pnl:+,.0f} đ** ({(pnl/asset['cost_basis'])*100:+.1f}%)")
                else:
                    st.caption("Chưa sở hữu tài sản này")

                trade_amt = st.number_input("Số tiền giao dịch", min_value=0, value=10_000_000, step=2_000_000, key=f"amt_{key}")
                b1, b2, b3 = st.columns(3)
                if b1.button("Mua", key=f"buy_{key}", use_container_width=True, type="primary"):
                    if trade_amt > 0 and trade_amt <= st.session_state.cash:
                        asset["units"] += trade_amt / asset["price"]
                        asset["cost_basis"] += trade_amt
                        st.session_state.cash -= trade_amt
                        st.rerun()
                    else:
                        st.toast("❌ Tiền mặt không đủ!", icon="⚠️")
                if b2.button("Bán", key=f"sell_{key}", use_container_width=True):
                    if trade_amt > 0 and cur_val >= trade_amt:
                        ratio = trade_amt / cur_val
                        asset["units"] *= (1 - ratio)
                        asset["cost_basis"] *= (1 - ratio)
                        st.session_state.cash += trade_amt
                        st.rerun()
                    else:
                        st.toast("❌ Giá trị đang giữ không đủ!", icon="⚠️")
                if b3.button("Bán hết", key=f"sellall_{key}", use_container_width=True):
                    if cur_val > 0:
                        st.session_state.cash += cur_val
                        asset["units"] = 0.0
                        asset["cost_basis"] = 0.0
                        st.rerun()

with tab2:
    st.info("💡 Các mô hình kinh doanh giúp tạo **thu nhập thụ động hàng tháng**, giúp bạn sớm đạt Tự Do Tài Chính ngay cả khi thị trường chứng khoán sập.")
    b_cols = st.columns(3)
    for idx, biz in enumerate(BUSINESS_CATALOG):
        with b_cols[idx]:
            with st.container(border=True):
                owned = st.session_state.businesses[biz["id"]]
                st.subheader(biz["name"])
                st.caption(biz["desc"])
                st.write(f"💰 Vốn mở: **{fmt_vnd(biz['cost'])}**")
                st.write(f"💵 Dòng tiền: **+{fmt_vnd(biz['income'])}/tháng**")
                st.write(f"😓 Áp lực quản lý: **+{biz['stress']} Stress/tháng**")
                st.write(f"📦 Đang sở hữu: **{owned}** cơ sở")
                if st.button(f"Mở mới ({fmt_tr(biz['cost'])})", key=f"open_{biz['id']}", use_container_width=True, type="primary"):
                    if st.session_state.cash >= biz["cost"]:
                        st.session_state.cash -= biz["cost"]
                        st.session_state.businesses[biz["id"]] += 1
                        st.session_state.logs.insert(0, f"🏪 Chúc mừng! Bạn vừa mở thêm 1 {biz['name']}.")
                        st.rerun()
                    else:
                        st.toast("❌ Chưa đủ tiền mặt để khởi nghiệp mô hình này!", icon="⚠️")

with tab3:
    u1, u2 = st.columns(2)
    with u1:
        with st.container(border=True):
            st.subheader("📚 Học Kỹ Năng & Tài Chính")
            st.write("Tăng **+10 IQ** (tin đồn chính xác hơn) và **+1.5 triệu lương/tháng**.")
            st.write("Chi phí: **8,000,000 đ** | Stress: **+6**")
            if st.button("Đăng ký học ngay (-8tr)", use_container_width=True, type="primary"):
                if st.session_state.cash >= 8_000_000:
                    st.session_state.cash -= 8_000_000
                    st.session_state.iq = min(100, st.session_state.iq + 10)
                    st.session_state.salary += 1_500_000
                    st.session_state.stress = min(100, st.session_state.stress + 6)
                    st.session_state.logs.insert(0, "📚 Bạn vừa hoàn thành khóa học: +10 IQ & +1.5tr lương tháng!")
                    st.rerun()
                else:
                    st.toast("❌ Không đủ 8 triệu tiền mặt!", icon="⚠️")
    with u2:
        with st.container(border=True):
            st.subheader("🏖️ Du Lịch & Chữa Lành")
            st.write("Giảm ngay **-25 Stress** để tránh rơi vào trạng thái kiệt sức (Burnout).")
            st.write("Chi phí: **5,000,000 đ**")
            if st.button("Đi nghỉ dưỡng (-5tr)", use_container_width=True):
                if st.session_state.cash >= 5_000_000:
                    st.session_state.cash -= 5_000_000
                    st.session_state.stress = max(0, st.session_state.stress - 25)
                    st.session_state.logs.insert(0, "🏖️ Chuyến du lịch tuyệt vời giúp bạn giảm 25 Stress!")
                    st.rerun()
                else:
                    st.toast("❌ Không đủ 5 triệu tiền mặt!", icon="⚠️")

with tab4:
    df_hist = pd.DataFrame(st.session_state.history)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_hist["Tháng"], y=df_hist["Tổng tài sản (tr)"], mode="lines+markers", name="Tổng tài sản", line=dict(color="#0f766e", width=3)))
    fig.add_trace(go.Scatter(x=df_hist["Tháng"], y=df_hist["Đầu tư & Kinh doanh (tr)"], mode="lines", name="Đầu tư & Kinh doanh", line=dict(color="#f59e0b", dash="dot")))
    fig.update_layout(title="Biểu đồ Tăng trưởng Tài sản (Triệu VNĐ)", xaxis_title="Tháng", yaxis_title="Triệu VNĐ", height=350)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📜 Nhật ký tài chính gần đây")
    for log in st.session_state.logs[:12]:
        st.write(log)
