import json
import streamlit as st
import streamlit.components.v1 as components


def _format_delta(diff: float) -> str:
    """Định dạng mức chênh lệch thành +12.5M / -4.2M / +850K."""
    sign = "+" if diff > 0 else "-"
    abs_val = abs(diff)
    if abs_val >= 1_000_000_000:
        return f"{sign}{abs_val / 1_000_000_000:.2f}B"
    if abs_val >= 1_000_000:
        return f"{sign}{abs_val / 1_000_000:.1f}M"
    if abs_val >= 1_000:
        return f"{sign}{abs_val / 1_000:.0f}K"
    return f"{sign}{abs_val:,.0f}"


# ==============================================================================
# 1. SỐ TIỀN CUỘN MƯỢT 0.7S & CHỮ DELTA BAY MỜ LÊN TRÊN
# ==============================================================================
def render_balance_card(
    prev_balance: float,
    curr_balance: float,
    title: str = "TỔNG TÀI SẢN RÒNG",
    duration_ms: int = 700,
    trigger_id: str = "r0",
):
    """Hiển thị thẻ tài sản kính mờ với số dư cuộn mượt và chữ + / - bay lên."""
    diff = curr_balance - prev_balance
    delta_text = _format_delta(diff) if diff != 0 else ""
    delta_class = "up" if diff > 0 else ("down" if diff < 0 else "flat")
    accent = "#00ff9d" if diff > 0 else ("#ff3860" if diff < 0 else "#00f0ff")

    html = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=JetBrains+Mono:wght@700&display=swap" rel="stylesheet">
    <style>
      * { box-sizing: border-box; margin: 0; padding: 0; }
      html, body { background: transparent; overflow: visible; font-family: 'Chakra Petch', sans-serif; }

      .balance-card {
        position: relative;
        background: rgba(12, 16, 34, 0.72);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 16px;
        padding: 18px 22px;
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
        overflow: visible;
      }

      .balance-card::before {
        content: "";
        position: absolute;
        top: 0; left: 16px; right: 16px; height: 2px;
        background: linear-gradient(90deg, transparent, __ACCENT__, transparent);
      }

      .card-title {
        font-size: 12px;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #93c5fd;
        margin-bottom: 6px;
      }

      .value-row {
        position: relative;
        display: flex;
        align-items: baseline;
        gap: 12px;
      }

      .balance-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 30px;
        font-weight: 700;
        color: #ffffff;
        text-shadow: 0 0 16px rgba(0, 240, 255, 0.28);
        transition: color 0.25s ease;
      }

      .balance-num.flash-up   { color: #00ff9d; text-shadow: 0 0 18px rgba(0, 255, 157, 0.55); }
      .balance-num.flash-down { color: #ff4d6d; text-shadow: 0 0 18px rgba(255, 77, 109, 0.55); }

      /* Chữ +12.5M / -4.2M bay mờ lên phía trên */
      .floating-delta {
        position: absolute;
        right: 6px;
        top: -4px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 20px;
        font-weight: 700;
        pointer-events: none;
        opacity: 0;
        animation: floatUpFade 1.5s cubic-bezier(0.16, 1, 0.3, 1) forwards;
      }
      .floating-delta.up   { color: #00ff9d; text-shadow: 0 0 14px rgba(0, 255, 157, 0.85); }
      .floating-delta.down { color: #ff3860; text-shadow: 0 0 14px rgba(255, 56, 96, 0.85); }

      @keyframes floatUpFade {
        0%   { opacity: 0; transform: translateY(10px) scale(0.88); }
        18%  { opacity: 1; transform: translateY(0px) scale(1.06); }
        70%  { opacity: 0.92; transform: translateY(-22px) scale(1); }
        100% { opacity: 0; transform: translateY(-38px) scale(0.95); }
      }
    </style>
    </head>
    <body>
      <div class="balance-card" data-trigger="__TRIGGER_ID__">
        <div class="card-title">__TITLE__</div>
        <div class="value-row">
          <div id="bal-val" class="balance-num"></div>
          __DELTA_HTML__
        </div>
      </div>

      <script>
        (function() {
          const startVal = __START__;
          const endVal = __END__;
          const duration = __DURATION__;
          const deltaClass = "__DELTA_CLASS__";
          const el = document.getElementById("bal-val");
          const fmt = (v) => Math.round(v).toLocaleString("vi-VN") + " ₫";

          if (startVal === endVal) {
            el.textContent = fmt(endVal);
            return;
          }

          if (deltaClass === "up") el.classList.add("flash-up");
          if (deltaClass === "down") el.classList.add("flash-down");

          const startTime = performance.now();
          function tick(now) {
            const progress = Math.min((now - startTime) / duration, 1);
            // Ease-out cubic: khởi đầu nhanh, chạm đích mượt
            const eased = 1 - Math.pow(1 - progress, 3);
            const current = startVal + (endVal - startVal) * eased;
            el.textContent = fmt(current);
            if (progress < 1) {
              requestAnimationFrame(tick);
            } else {
              el.textContent = fmt(endVal);
              setTimeout(() => {
                el.classList.remove("flash-up", "flash-down");
              }, 350);
            }
          }
          requestAnimationFrame(tick);
        })();
      </script>
    </body>
    </html>
    """

    delta_html = (
        f'<div class="floating-delta {delta_class}">{delta_text}</div>'
        if delta_text
        else ""
    )

    rendered = (
        html.replace("__ACCENT__", accent)
        .replace("__TRIGGER_ID__", str(trigger_id))
        .replace("__TITLE__", title)
        .replace("__DELTA_HTML__", delta_html)
        .replace("__START__", str(prev_balance))
        .replace("__END__", str(curr_balance))
        .replace("__DURATION__", str(duration_ms))
        .replace("__DELTA_CLASS__", delta_class)
    )
    components.html(rendered, height=118)


# ==============================================================================
# 2. THANH PHÂN BỔ VỐN 100% CHIA MÀU & SLIDER RIÊNG TỪNG KÊNH
# ==============================================================================
DEFAULT_CHANNELS = [
    {"key": "gold",   "name": "Vàng ánh kim",  "icon": "🪙", "color": "#ffd700", "default": 20},
    {"key": "crypto", "name": "Crypto",        "icon": "⚡", "color": "#c084fc", "default": 20},
    {"key": "stock",  "name": "Cổ phiếu",      "icon": "📈", "color": "#38bdf8", "default": 30},
    {"key": "bond",   "name": "Trái phiếu",    "icon": "🛡️", "color": "#2dd4bf", "default": 20},
    {"key": "cash",   "name": "Tiền mặt",      "icon": "💵", "color": "#94a3b8", "default": 10},
]


def render_allocation_panel(channels: list[dict] | None = None) -> tuple[dict[str, int], int]:
    """
    Vẽ thanh tỷ lệ tổng 100% chia màu ở trên + các thanh trượt thiết kế riêng theo màu kênh.
    Trả về: (dict tỷ lệ từng kênh, tổng phần trăm).
    Yêu cầu Streamlit >= 1.39 (hỗ trợ st.container(key=...)).
    """
    channels = channels or DEFAULT_CHANNELS

    # Khởi tạo giá trị mặc định trong session_state
    for ch in channels:
        state_key = f"alloc_val_{ch['key']}"
        if state_key not in st.session_state:
            st.session_state[state_key] = ch.get("default", 0)

    # Tạo CSS riêng cho từng kênh (nút kéo neon, thanh nền tối, chữ số cùng màu)
    per_channel_css = []
    for ch in channels:
        k = ch["key"]
        c = ch["color"]
        per_channel_css.append(f"""
        .st-key-alloc_box_{k} {{
            background: rgba(12, 16, 34, 0.55);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-left: 3px solid {c};
            border-radius: 12px;
            padding: 10px 14px 12px 14px;
            margin-bottom: 10px;
        }}
        .st-key-alloc_box_{k} [data-testid="stSlider"] [data-baseweb="slider"] > div > div {{
            background: rgba(255, 255, 255, 0.14) !important;
            height: 6px !important;
            border-radius: 999px !important;
        }}
        .st-key-alloc_box_{k} [data-testid="stSlider"] [role="slider"] {{
            background-color: {c} !important;
            border: 2px solid #ffffff !important;
            width: 18px !important;
            height: 18px !important;
            box-shadow: 0 0 12px {c} !important;
        }}
        .st-key-alloc_box_{k} [data-testid="stSliderThumbValue"] {{
            color: {c} !important;
            font-family: 'JetBrains Mono', monospace !important;
            font-weight: 700 !important;
        }}
        .st-key-alloc_box_{k} [data-testid="stSliderTickBar"] {{
            display: none !important;
        }}
        """)

    st.markdown(f"""
    <style>
    .alloc-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
        font-size: 0.9rem;
    }}
    .alloc-status {{
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.82rem;
    }}
    .alloc-ok   {{ background: rgba(0, 255, 157, 0.16); color: #00ff9d; border: 1px solid #00ff9d; }}
    .alloc-warn {{ background: rgba(255, 209, 102, 0.16); color: #ffd166; border: 1px solid #ffd166; }}
    .alloc-over {{ background: rgba(255, 56, 96, 0.22); color: #ff4d6d; border: 1px solid #ff3860; animation: pulseOver 0.8s infinite alternate; }}

    @keyframes pulseOver {{
        from {{ box-shadow: 0 0 4px rgba(255, 56, 96, 0.4); }}
        to   {{ box-shadow: 0 0 14px rgba(255, 56, 96, 0.9); }}
    }}

    .stacked-bar {{
        display: flex;
        width: 100%;
        height: 16px;
        border-radius: 999px;
        overflow: hidden;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.14);
        margin-bottom: 12px;
    }}
    .stacked-seg {{
        height: 100%;
        transition: width 0.25s ease;
    }}
    .alloc-legend {{
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        margin-bottom: 14px;
        font-size: 0.78rem;
        color: #cbd5e1;
    }}
    .legend-dot {{
        display: inline-block;
        width: 9px;
        height: 9px;
        border-radius: 50%;
        margin-right: 5px;
    }}
    .mini-meter-track {{
        width: 100%;
        height: 4px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.08);
        overflow: hidden;
        margin-top: -6px;
    }}
    .mini-meter-fill {{
        height: 100%;
        border-radius: 999px;
        transition: width 0.2s ease;
    }}
    {"".join(per_channel_css)}
    </style>
    """, unsafe_allow_html=True)

    # Tính tổng hiện tại để vẽ thanh 100% ở phía trên
    current_vals = {ch["key"]: int(st.session_state[f"alloc_val_{ch['key']}"]) for ch in channels}
    total = sum(current_vals.values())

    if total == 100:
        status_html = '<span class="alloc-status alloc-ok">✓ ĐỦ 100% VỐN</span>'
    elif total < 100:
        status_html = f'<span class="alloc-status alloc-warn">CÒN TRỐNG {100 - total}%</span>'
    else:
        status_html = f'<span class="alloc-status alloc-over">VƯỢT QUÁ +{total - 100}%</span>'

    # Khi tổng > 100%, chia tỷ lệ theo tổng để thanh không bị tràn khung
    denom = max(total, 100)
    segments = []
    legends = []
    for ch in channels:
        v = current_vals[ch["key"]]
        width_pct = (v / denom) * 100
        if v > 0:
            segments.append(
                f'<div class="stacked-seg" title="{ch["name"]}: {v}%" '
                f'style="width:{width_pct:.2f}%; background:{ch["color"]}; '
                f'box-shadow: 0 0 10px {ch["color"]}88;"></div>'
            )
        legends.append(
            f'<span><i class="legend-dot" style="background:{ch["color"]};"></i>'
            f'{ch["name"]}: <b>{v}%</b></span>'
        )

    st.markdown(f"""
    <div class="alloc-header">
        <strong>PHÂN BỔ DANH MỤC ĐẦU TƯ</strong>
        {status_html}
    </div>
    <div class="stacked-bar">{"".join(segments)}</div>
    <div class="alloc-legend">{"".join(legends)}</div>
    """, unsafe_allow_html=True)

    # Render từng thanh trượt theo màu kênh
    allocations = {}
    for ch in channels:
        k = ch["key"]
        c = ch["color"]
        with st.container(key=f"alloc_box_{k}"):
            val = st.slider(
                f"{ch['icon']} {ch['name']} (%)",
                min_value=0,
                max_value=100,
                step=5,
                key=f"alloc_val_{k}",
            )
            allocations[k] = val
            # Thanh phát sáng mảnh đồng bộ theo màu kênh ngay bên dưới slider
            st.markdown(
                f'<div class="mini-meter-track">'
                f'<div class="mini-meter-fill" style="width:{val}%; background:{c}; box-shadow:0 0 8px {c};"></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    return allocations, sum(allocations.values())


# ==============================================================================
# 3. PHÁO GIẤY NEON (THẮNG LỚN / MỐC MỚI) & RUNG MÀN HÌNH 200MS (SẬP SÀN)
# ==============================================================================
def trigger_game_juice(effect: str | None, trigger_id: str):
    """
    Kích hoạt hiệu ứng toàn màn hình.
    - effect: "confetti" (pháo giấy neon) | "shake" (rung 200ms + chớp đỏ) | None
    - trigger_id: Mã duy nhất (vd: f"round_{round_num}_confetti") để tránh phát lại khi kéo slider.
    """
    if effect not in ("confetti", "shake"):
        return

    js = """
    <script>
    (function() {
      const effect = __EFFECT__;
      const triggerId = __TRIGGER_ID__;
      const win = window.parent;
      const doc = win.document;

      // Chốt chống bắn lặp khi Streamlit rerun lúc người chơi kéo slider
      win.__finCityJuicePlayed = win.__finCityJuicePlayed || {};
      if (win.__finCityJuicePlayed[triggerId]) return;
      win.__finCityJuicePlayed[triggerId] = true;

      if (effect === "shake") {
        const app = doc.querySelector('[data-testid="stAppViewContainer"]') || doc.body;
        if (!doc.getElementById("fin-shake-style")) {
          const style = doc.createElement("style");
          style.id = "fin-shake-style";
          style.textContent = `
            @keyframes finScreenShake {
              0%   { transform: translate(0, 0) rotate(0deg); }
              20%  { transform: translate(-7px, 3px) rotate(-0.4deg); }
              40%  { transform: translate(7px, -3px) rotate(0.4deg); }
              60%  { transform: translate(-5px, -2px) rotate(-0.25deg); }
              80%  { transform: translate(5px, 2px) rotate(0.25deg); }
              100% { transform: translate(0, 0) rotate(0deg); }
            }
            .fin-shaking {
              animation: finScreenShake 210ms cubic-bezier(.36,.07,.19,.97) both;
            }
            .fin-crash-flash {
              position: fixed; inset: 0; z-index: 99998; pointer-events: none;
              box-shadow: inset 0 0 90px rgba(255, 56, 96, 0.75);
              background: rgba(255, 56, 96, 0.12);
              animation: finCrashFade 450ms ease-out forwards;
            }
            @keyframes finCrashFade {
              0%   { opacity: 1; }
              100% { opacity: 0; }
            }
          `;
          doc.head.appendChild(style);
        }

        app.classList.remove("fin-shaking");
        void app.offsetWidth; // reset animation
        app.classList.add("fin-shaking");

        const flash = doc.createElement("div");
        flash.className = "fin-crash-flash";
        doc.body.appendChild(flash);

        setTimeout(() => {
          app.classList.remove("fin-shaking");
          flash.remove();
        }, 480);
      }

      if (effect === "confetti") {
        const canvas = doc.createElement("canvas");
        canvas.style.cssText = "position:fixed;inset:0;width:100vw;height:100vh;z-index:99999;pointer-events:none;";
        doc.body.appendChild(canvas);

        const ctx = canvas.getContext("2d");
        const dpr = win.devicePixelRatio || 1;
        canvas.width = win.innerWidth * dpr;
        canvas.height = win.innerHeight * dpr;
        ctx.scale(dpr, dpr);

        const colors = ["#00f0ff", "#ff2a85", "#00ff9d", "#ffd700", "#c084fc"];
        const particles = [];
        const W = win.innerWidth;
        const H = win.innerHeight;

        // Bắn từ 2 góc dưới trái & phải hướng vào giữa
        for (let i = 0; i < 110; i++) {
          const fromLeft = i % 2 === 0;
          const angle = fromLeft
            ? -(Math.PI / 4 + Math.random() * 0.45)
            : -(Math.PI * 3 / 4 - Math.random() * 0.45);
          const speed = 11 + Math.random() * 11;
          particles.push({
            x: fromLeft ? 0 : W,
            y: H * 0.82,
            vx: Math.cos(angle) * speed,
            vy: Math.sin(angle) * speed - 3,
            w: 6 + Math.random() * 6,
            h: 3 + Math.random() * 4,
            color: colors[i % colors.length],
            rot: Math.random() * Math.PI * 2,
            vrot: (Math.random() - 0.5) * 0.28,
            alpha: 1,
          });
        }

        let frame = 0;
        function animate() {
          ctx.clearRect(0, 0, W, H);
          let alive = 0;
          for (const p of particles) {
            p.x += p.vx;
            p.y += p.vy;
            p.vy += 0.34;        // trọng lực
            p.vx *= 0.985;       // lực cản không khí
            p.rot += p.vrot;
            if (frame > 75) p.alpha -= 0.02;

            if (p.alpha > 0 && p.y < H + 30) {
              alive++;
              ctx.save();
              ctx.globalAlpha = Math.max(p.alpha, 0);
              ctx.translate(p.x, p.y);
              ctx.rotate(p.rot);
              ctx.fillStyle = p.color;
              ctx.shadowBlur = 10;
              ctx.shadowColor = p.color;
              ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
              ctx.restore();
            }
          }
          frame++;
          if (alive > 0 && frame < 180) {
            win.requestAnimationFrame(animate);
          } else {
            canvas.remove();
          }
        }
        win.requestAnimationFrame(animate);
      }
    })();
    </script>
    """

    rendered = (
        js.replace("__EFFECT__", json.dumps(effect))
        .replace("__TRIGGER_ID__", json.dumps(trigger_id))
    )
    components.html(rendered, height=0, width=0)
