import os
import html
import streamlit as st
from supabase import create_client


def _clean_html(raw_html):
    """Xóa thụt lề đầu dòng để Streamlit luôn render HTML chuẩn."""
    return "\n".join(line.strip() for line in raw_html.strip().splitlines() if line.strip())


def get_secret(name):
    """Lấy biến cấu hình từ Streamlit Secrets hoặc biến môi trường."""
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, "")


def _get_supabase_client():
    """Khởi tạo kết nối Supabase cho từng lượt xử lý (an toàn khi nhiều người chơi cùng lúc)."""
    url = get_secret("SUPABASE_URL")
    key = get_secret("SUPABASE_KEY")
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


def _translate_auth_error(err_text):
    """Chuyển thông báo lỗi Supabase sang tiếng Việt dễ hiểu."""
    low = err_text.lower()
    if "invalid login credentials" in low:
        return "Email hoặc mật khẩu chưa chính xác."
    if "email not confirmed" in low:
        return "Tài khoản chưa xác thực email. Hãy kiểm tra hộp thư hoặc tắt Confirm email trên Supabase."
    if "already registered" in low or "user already exists" in low:
        return "Email này đã được đăng ký rồi. Bạn chuyển sang tab Đăng nhập nhé!"
    if "password" in low and "6" in low:
        return "Mật khẩu cần có tối thiểu 6 ký tự."
    if "rate limit" in low or "too many" in low:
        return "Bạn thao tác hơi nhanh, đợi khoảng 30 giây rồi thử lại nhé."
    return f"Lỗi hệ thống xác thực: {err_text[:140]}"


def _save_session_and_profile(client, user, session, fallback_name=""):
    """Lưu phiên đăng nhập và đồng bộ player_name từ bảng profiles."""
    st.session_state.sb_user = {"id": user.id, "email": user.email}
    st.session_state.sb_access_token = session.access_token
    st.session_state.sb_refresh_token = session.refresh_token

    player_name = fallback_name.strip() or (user.user_metadata or {}).get("player_name", "") or user.email.split("@")[0]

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
            if "fin_coins" in row and row["fin_coins"] is not None:
                st.session_state.fin_coins = int(row["fin_coins"])
        else:
            # Dự phòng nếu chưa gắn trigger: tự tạo dòng hồ sơ
            client.table("profiles").insert(
                {"id": user.id, "email": user.email, "player_name": player_name}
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
    """Cập nhật tên người chơi trực tiếp lên bảng profiles của Supabase."""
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
    Cổng đăng nhập/đăng ký đặt ở đầu app.py.
    Trả về True nếu đã đăng nhập (cho phép vào game), False nếu cần hiện form đăng nhập.
    """
    if st.session_state.get("sb_user") and st.session_state.get("sb_access_token"):
        return True

    client = _get_supabase_client()
    if client is None:
        st.error("Chưa cấu hình `SUPABASE_URL` và `SUPABASE_KEY` trong Streamlit Secrets.")
        return False

    _, center, _ = st.columns([1, 1.35, 1])
    with center:
        header_html = """
        <div style="text-align:center; padding:18px 16px 12px 16px; margin-bottom:14px;
                    background:#0B1222; border:1.5px solid #38BDF8; border-radius:18px;
                    box-shadow:0 12px 30px rgba(0,0,0,0.45);">
            <div style="font-size:11px; letter-spacing:2px; color:#38BDF8; font-weight:700;">
                FIN-CITY 2077 • HỆ THỐNG ĐỊNH DANH
            </div>
            <div style="font-size:24px; font-weight:800; color:#F8FAFC; margin:4px 0;">
                ĐĂNG NHẬP NHÀ ĐẦU TƯ
            </div>
            <div style="font-size:12.5px; color:#94A3B8;">
                Đăng ký hoặc đăng nhập để lưu tên và tài khoản trên Supabase
            </div>
        </div>
        """
        st.markdown(_clean_html(header_html), unsafe_allow_html=True)

        tab_login, tab_register = st.tabs(["Đăng nhập", "Đăng ký tài khoản"])

        with tab_login:
            with st.form("fin_login_form"):
                login_email = st.text_input("Email", placeholder="nguoichoi@gmail.com")
                login_pass = st.text_input("Mật khẩu", type="password", placeholder="Nhập mật khẩu")
                submitted_login = st.form_submit_button("Vào FIN-CITY 2077", type="primary", use_container_width=True)

            if submitted_login:
                email_clean = login_email.strip().lower()
                if not email_clean or not login_pass:
                    st.warning("Bạn nhập đầy đủ email và mật khẩu nhé.")
                else:
                    try:
                        res = client.auth.sign_in_with_password(
                            {"email": email_clean, "password": login_pass}
                        )
                        if res.user and res.session:
                            _save_session_and_profile(client, res.user, res.session)
                            st.rerun()
                        else:
                            st.error("Không nhận được phiên đăng nhập từ Supabase.")
                    except Exception as e:
                        st.error(_translate_auth_error(str(e)))

        with tab_register:
            with st.form("fin_register_form"):
                reg_name = st.text_input("Tên người chơi (hiển thị trong game)", placeholder="Ví dụ: Cá Mập Quận 1")
                reg_email = st.text_input("Email đăng nhập", placeholder="nguoichoi@gmail.com")
                reg_pass = st.text_input("Mật khẩu (tối thiểu 6 ký tự)", type="password")
                reg_pass_cf = st.text_input("Nhập lại mật khẩu", type="password")
                submitted_reg = st.form_submit_button("Tạo tài khoản", type="primary", use_container_width=True)

            if submitted_reg:
                name_clean = reg_name.strip()
                email_clean = reg_email.strip().lower()
                if not name_clean or not email_clean or not reg_pass:
                    st.warning("Bạn vui lòng điền đủ tên người chơi, email và mật khẩu.")
                elif len(name_clean) < 2:
                    st.warning("Tên người chơi cần có tối thiểu 2 ký tự.")
                elif reg_pass != reg_pass_cf:
                    st.error("Hai lần nhập mật khẩu chưa khớp nhau.")
                elif len(reg_pass) < 6:
                    st.warning("Mật khẩu cần tối thiểu 6 ký tự.")
                else:
                    try:
                        res = client.auth.sign_up(
                            {
                                "email": email_clean,
                                "password": reg_pass,
                                "options": {"data": {"player_name": name_clean}},
                            }
                        )
                        if res.user and res.session:
                            _save_session_and_profile(client, res.user, res.session, fallback_name=name_clean)
                            st.success("Đăng ký thành công! Đang đưa bạn vào thành phố...")
                            st.rerun()
                        elif res.user:
                            st.success("Tạo tài khoản thành công! Hãy kiểm tra email xác nhận trước khi đăng nhập.")
                        else:
                            st.error("Không thể tạo tài khoản, vui lòng thử lại.")
                    except Exception as e:
                        st.error(_translate_auth_error(str(e)))

    return False


def render_user_bar():
    """Thanh tài khoản gọn gàng hiển thị tên người chơi, đổi tên và nút Đăng xuất."""
    user = st.session_state.get("sb_user")
    if not user:
        return

    safe_name = html.escape(str(st.session_state.get("player_name", "Nhà Đầu Tư")))
    safe_email = html.escape(str(user.get("email", "")))

    c_info, c_edit, c_out = st.columns([3.5, 1.4, 0.9])
    with c_info:
        bar_html = f"""
        <div style="background:#0B1222; border:1px solid rgba(56,189,248,0.35); border-radius:10px;
                    padding:7px 12px; font-size:12.5px; color:#E2E8F0;">
            👤 <b style="color:#38BDF8;">{safe_name}</b>
            <span style="color:#64748B;"> • {safe_email}</span>
        </div>
        """
        st.markdown(_clean_html(bar_html), unsafe_allow_html=True)
    with c_edit:
        with st.popover("Đổi tên", use_container_width=True):
            new_name = st.text_input("Tên mới", value=st.session_state.get("player_name", ""))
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
