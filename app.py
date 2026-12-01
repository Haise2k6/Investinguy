import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
import random
import base64
import json
from pathlib import Path

# --- CẤU HÌNH TRANG ---
st.set_page_config(
    page_title="FIN-CITY 2077 | 3D Cyberpunk Edition",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CSS GLASSMORPHISM XUYÊN THẤU NỀN 3D TOÀN MÀN HÌNH ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@600;800&family=Nunito:wght@600;700;800;900&display=swap');

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
    background-color: #050811;
    color: #F8FAFC;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    background: transparent !important;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 2;
    padding-top: 0.9rem !important;
}

div[data-testid="stMetric"] {
    background: rgba(11, 17, 32, 0.80) !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1.5px solid rgba(56, 189, 248, 0.35);
    border-radius: 18px;
    padding: 13px 16px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
}
div[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 800 !important;
    color: #38BDF8 !important;
    font-size: 1.35rem !important;
}
div[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
    font-weight: 700 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(11, 17, 32, 0.82) !important;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(56, 189, 248, 0.28) !important;
    border-radius: 20px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
}

.stButton > button {
    border-radius: 14px !important;
    font-family: 'Nunito', sans-serif !important;
    font-weight: 800 !important;
    font-size: 14.5px !important;
    padding: 9px 16px !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(56, 189, 248, 0.4);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #F59E0B 0%, #EA580C 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
}

div[data-testid="stTextInput"] input {
    background: rgba(15, 23, 42, 0.92) !important;
    color: #F8FAFC !important;
    border: 2px solid #38BDF8 !important;
    border-radius: 14px !important;
    font-size: 17px !important;
    font-weight: 800 !important;
    padding: 12px 16px !important;
    text-align: center;
}

.news-banner {
    background: rgba(14, 24, 48, 0.84);
    backdrop-filter: blur(12px);
    border: 1.5px solid #38BDF8;
    border-radius: 16px;
    padding: 13px 18px;
    margin: 8px 0 12px 0;
    font-size: 15px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
}

.intel-banner {
    background: rgba(49, 16, 66, 0.88);
    backdrop-filter: blur(12px);
    border: 1.5px solid #E879F9;
    border-radius: 14px;
    padding: 11px 16px;
    margin-bottom: 12px;
    color: #FAE8FF;
    font-size: 14.5px;
}

.archetype-box {
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.92) 0%, rgba(30, 27, 75, 0.92) 100%);
    border: 2px solid #A855F7;
    border-radius: 20px;
    padding: 20px;
    margin: 10px 0;
}

.lose-banner {
    background: rgba(69, 10, 10, 0.88);
    backdrop-filter: blur(12px);
    border: 2px solid #F87171;
    border-radius: 22px;
    padding: 22px;
    text-align: center;
    margin: 12px 0;
    box-shadow: 0 10px 30px rgba(239, 68, 68, 0.35);
}

.win-banner {
    background: rgba(6, 78, 59, 0.88);
    backdrop-filter: blur(12px);
    border: 2px solid #FBBF24;
    border-radius: 22px;
    padding: 22px;
    text-align: center;
    margin: 12px 0;
    box-shadow: 0 10px 35px rgba(251, 191, 36, 0.35);
}
</style>
""", unsafe_allow_html=True)

# --- HÀM FORMAT TIỀN TỆ ---
def fmt_vnd(val):
    return f"{val:,.0f} đ"

def fmt_tr(val):
    return f"{val / 1_000_000:,.2f} triệu"

# --- DỮ LIỆU PHỤ KIỆN CỬA HÀNG CHO MÈO FIN ---
SHOP_ACCESSORIES = [
    {
        "id": "tophat",
        "name": "🎩 Mũ Chóp Phố Wall",
        "price": 15,
        "slot": "head",
        "desc": "Biểu tượng của giới tài phiệt cổ điển, tăng thần thái tự tin cho Mèo Fin."
    },
    {
        "id": "vr_visor",
        "name": "🥽 Kính Cyber-VR Neon",
        "price": 35,
        "slot": "eyes",
        "desc": "Kính thực tế ảo quét biểu đồ nến 24/7 đậm chất đô thị 2077."
    },
    {
        "id": "briefcase",
        "name": "💼 Cặp Táp Quỹ Đầu Tư",
        "price": 45,
        "slot": "hand",
        "desc": "Chiếc cặp chứa đầy hợp đồng triệu đô và bí kíp phân bổ vốn."
    },
    {
        "id": "crown",
        "name": "👑 Vương Miện Cá Mập",
        "price": 60,
        "slot": "head",
        "desc": "Vương miện vàng ròng chỉ dành cho những nhà đầu tư bản lĩnh nhất."
    },
    {
        "id": "jetpack",
        "name": "🚀 Tên Lửa Phản Lực",
        "price": 80,
        "slot": "back",
        "desc": "Động cơ đẩy neon giúp tài khoản và Mèo Fin bay thẳng lên mặt trăng!"
    }
]

# --- BẢNG XẾP HẠNG CÁ MẬP DÙNG CHUNG QUA CACHE ---
@st.cache_resource
def get_global_leaderboard():
    return [
        {"name": "Warren Mèofett", "archetype": "🛡️ Hệ Pháo Đài Phòng Thủ", "diff": "🟡 Trung bình", "profit": 58_500_000, "roi": 58.5},
        {"name": "Sói Già Phố Fin", "archetype": "🦈 Hệ Chiến Thần All-In", "diff": "🔴 Khó", "profit": 94_000_000, "roi": 94.0},
        {"name": "Nữ Hoàng Trái Phiếu", "archetype": "⚖️ Hệ Kiến Trúc Sư Cân Bằng", "diff": "🟢 Dễ", "profit": 34_200_000, "roi": 34.2},
        {"name": "Elon Meowsk", "archetype": "🚀 Hệ Thợ Săn Kỳ Lân", "diff": "🔴 Khó", "profit": 76_800_000, "roi": 76.8},
        {"name": "Cá Mập Quận 1", "archetype": "🏄 Hệ Thánh Lướt Sóng", "diff": "🟡 Trung bình", "profit": 46_000_000, "roi": 46.0},
    ]

def record_to_leaderboard(player_name, archetype_title, diff_name, profit, roi_pct):
    board = get_global_leaderboard()
    short_diff = diff_name.split("•")[0].strip()
    # Cập nhật nếu người chơi đã có kỷ lục tốt hơn hoặc thêm mới
    existing = next((x for x in board if x["name"].lower() == player_name.lower() and x["diff"] == short_diff), None)
    if existing:
        if roi_pct > existing["roi"]:
            existing["profit"] = profit
            existing["roi"] = round(roi_pct, 1)
            existing["archetype"] = archetype_title
    else:
        board.append({
            "name": player_name,
            "archetype": archetype_title,
            "diff": short_diff,
            "profit": profit,
            "roi": round(roi_pct, 1)
        })
    board.sort(key=lambda x: x["roi"], reverse=True)
    del board[12:]

# --- HÀM PHÂN TÍCH "HỆ ĐẦU TƯ" DỰA TRÊN LỊCH SỬ PHÂN BỔ ---
def analyze_investment_archetype(alloc_history):
    if not alloc_history:
        return {
            "title": "⚖️ Hệ Kiến Trúc Sư Cân Bằng",
            "tagline": "Công thủ toàn diện, giữ nhịp độ ổn định qua từng biến động.",
            "strength": "Kiểm soát tâm lý tốt, không để danh mục rơi vào trạng thái quá cực đoan.",
            "advice": "Có thể tận dụng thẻ Đòn Bẩy x1.5 ở những vòng có tin vĩ mô thuận lợi để bứt phá nhanh hơn."
        }

    n = len(alloc_history)
    avg_safe = sum(r["bonds"] + r["gold"] for r in alloc_history) / n
    avg_risky = sum(r["tech"] + r["crypto"] for r in alloc_history) / n
    avg_tech_stocks = sum(r["tech"] + r["stocks"] for r in alloc_history) / n
    max_single = max(max(r.values()) for r in alloc_history)

    # Tính mức độ xoay vòng danh mục giữa các vòng
    if n > 1:
        shifts = []
        for i in range(1, n):
            diff_sum = sum(abs(alloc_history[i][k] - alloc_history[i - 1][k]) for k in alloc_history[i]) / 2.0
            shifts.append(diff_sum)
        avg_shift = sum(shifts) / len(shifts)
    else:
        avg_shift = 0.0

    if max_single >= 65 or avg_risky >= 55:
        return {
            "title": "🦈 Hệ Chiến Thần All-In",
            "tagline": "Tim thép gan vàng — dám đặt cược lớn vào cơ hội bứt phá!",
            "strength": "Khả năng nhân tài khoản cực nhanh khi bắt đúng sóng Crypto và Startup.",
            "advice": "Luôn thủ sẵn Thẻ Bảo Hiểm Vốn để tránh cú sập bất ngờ làm bay thành quả."
        }
    elif avg_safe >= 65:
        return {
            "title": "🛡️ Hệ Pháo Đài Phòng Thủ",
            "tagline": "Ưu tiên bảo toàn từng đồng vốn — vững vàng trước mọi cơn bão!",
            "strength": "Hầu như không bao giờ bị chia tài khoản, tăng trưởng đều đặn và chắc chắn.",
            "advice": "Ở các mức độ Khó, hãy mạnh dạn trích 20–30% sang VN30 hoặc Tech để kịp chạm mốc lãi."
        }
    elif avg_shift >= 32:
        return {
            "title": "🏄 Hệ Thánh Lướt Sóng Tin Tức",
            "tagline": "Phản xạ cực nhạy bén theo từng bản tin vĩ mô của thị trường!",
            "strength": "Linh hoạt đảo chiều danh mục giữa tài sản trú ẩn và tăng trưởng đúng thời điểm.",
            "advice": "Kết hợp cùng Thẻ Tin Tình Báo sẽ biến bạn thành tay lướt sóng bất khả chiến bại."
        }
    elif avg_tech_stocks >= 55:
        return {
            "title": "🚀 Hệ Thợ Săn Kỳ Lân Công Nghệ",
            "tagline": "Đặt niềm tin vào sức mạnh tăng trưởng của doanh nghiệp và công nghệ!",
            "strength": "Tỷ suất sinh lời cao hơn nhóm phòng thủ nhưng vẫn kiểm soát rủi ro tốt hơn Crypto.",
            "advice": "Chú ý những vòng có tin lạm phát tăng nóng để tạm trú ẩn bớt sang Vàng SJC."
        }
    else:
        return {
            "title": "⚖️ Hệ Kiến Trúc Sư Cân Bằng",
            "tagline": "Phân bổ chuẩn mực giữa An Toàn, Tăng Trưởng và Bứt Phá!",
            "strength": "Danh mục đa dạng hóa tối ưu giúp giảm thiểu rủi ro hệ thống.",
            "advice": "Bạn có tố chất của một nhà quản lý quỹ chuyên nghiệp — hãy thử sức ở mức Khó!"
        }

# --- ĐỌC TOÀN BỘ BỘ BIỂU CẢM MÈO FIN TỪ THƯ MỤC ASSETS ---
def load_all_npc_sprites():
    assets_dir = Path(__file__).parent / "assets"
    mood_keys = ["npc_hi", "npc_cheer", "npc_sad", "npc_rich"]
    sprites = {}
    for key in mood_keys:
        for ext in [".png", ".PNG", ".jpg", ".jpeg", ".webp"]:
            img_path = assets_dir / f"{key}{ext}"
            if img_path.exists():
                mime = "image/jpeg" if ext.lower() in [".jpg", ".jpeg"] else "image/png"
                b64 = base64.b64encode(img_path.read_bytes()).decode()
                sprites[key] = f"data:{mime};base64,{b64}"
                break
        if key not in sprites:
            sprites[key] = ""
    if not sprites["npc_sad"]:
        for ext in [".png", ".PNG", ".jpg", ".jpeg"]:
            fallback = assets_dir / f"npc_warn{ext}"
            if fallback.exists():
                b64 = base64.b64encode(fallback.read_bytes()).decode()
                sprites["npc_sad"] = f"data:image/png;base64,{b64}"
                break
    return sprites

# --- COMPONENT 1: NỀN ĐÔ THỊ CYBERPUNK 3D TOÀN MÀN HÌNH (THREE.JS) ---
def render_fullscreen_cyberpunk_city(mood_state="neutral", growth_ratio=1.0):
    payload = json.dumps({
        "mood": mood_state,
        "growth": max(0.7, min(2.2, float(growth_ratio)))
    })

    template = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        html, body {
            width: 100%;
            height: 100%;
            overflow: hidden;
            background: #050811;
        }
        canvas {
            display: block;
            width: 100vw;
            height: 100vh;
        }
    </style>
    </head>
    <body>
    <canvas id="bg-canvas"></canvas>
    <script>
        try {
            if (window.frameElement) {
                window.frameElement.style.cssText =
                    "position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; border: none;";
            }
        } catch (e) {}

        const DATA = __PAYLOAD__;
        const isBear = (DATA.mood === "bear" || DATA.mood === "lose");
        const isBull = (DATA.mood === "bull" || DATA.mood === "win");

        const canvas = document.getElementById("bg-canvas");
        const scene = new THREE.Scene();

        const skyHex = isBear ? 0x16060b : (isBull ? 0x06161d : 0x060b19);
        scene.background = new THREE.Color(skyHex);
        scene.fog = new THREE.FogExp2(skyHex, 0.017);

        const camera = new THREE.PerspectiveCamera(52, window.innerWidth / window.innerHeight, 0.1, 180);
        camera.position.set(0, 11, 28);
        camera.lookAt(0, 6, -15);

        const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

        const ambient = new THREE.AmbientLight(0xffffff, 0.45);
        scene.add(ambient);

        const neonCyan = new THREE.PointLight(isBear ? 0xf43f5e : 0x00f5d4, 2.5, 90);
        neonCyan.position.set(-14, 18, 10);
        scene.add(neonCyan);

        const neonMagenta = new THREE.PointLight(isBull ? 0xfbbf24 : 0xd946ef, 2.4, 90);
        neonMagenta.position.set(16, 20, -10);
        scene.add(neonMagenta);

        const gridMain = isBear ? 0xe11d48 : (isBull ? 0x10b981 : 0x0284c7);
        const gridHelper = new THREE.GridHelper(140, 70, gridMain, 0x111c33);
        scene.add(gridHelper);

        const roadGeo = new THREE.PlaneGeometry(10, 140);
        const roadMat = new THREE.MeshBasicMaterial({
            color: isBear ? 0x2a0811 : 0x091326,
            side: THREE.DoubleSide
        });
        const road = new THREE.Mesh(roadGeo, roadMat);
        road.rotation.x = -Math.PI / 2;
        road.position.y = 0.02;
        scene.add(road);

        const cityGroup = new THREE.Group();
        scene.add(cityGroup);

        const palette = isBear
            ? [0xf43f5e, 0xfb923c, 0x991b1b]
            : (isBull ? [0xfbbf24, 0x34d399, 0x38bdf8] : [0x38bdf8, 0xa855f7, 0x00f5d4, 0xf43f5e]);

        for (let i = 0; i < 64; i++) {
            const side = (i % 2 === 0) ? -1 : 1;
            const laneOffset = 8.5 + (i % 4) * 5.2 + Math.random() * 2.2;
            const bx = side * laneOffset;
            const bz = 22 - Math.floor(i / 2) * 3.8;

            const bw = 2.2 + (i % 3) * 0.9;
            const bd = 2.2 + ((i + 1) % 3) * 0.9;
            const bh = (5 + ((i * 13) % 16)) * DATA.growth;

            const bGeo = new THREE.BoxGeometry(bw, bh, bd);
            const bMat = new THREE.MeshStandardMaterial({
                color: 0x090f1e,
                roughness: 0.35,
                metalness: 0.75
            });
            const building = new THREE.Mesh(bGeo, bMat);
            building.position.set(bx, bh / 2, bz);

            const accentColor = palette[i % palette.length];
            const edges = new THREE.EdgesGeometry(bGeo);
            const lineMat = new THREE.LineBasicMaterial({
                color: accentColor,
                transparent: true,
                opacity: 0.65
            });
            building.add(new THREE.LineSegments(edges, lineMat));

            if (bh > 8) {
                const stripGeo = new THREE.BoxGeometry(bw * 1.02, 0.25, bd * 1.02);
                const stripMat = new THREE.MeshBasicMaterial({ color: accentColor });
                const strip = new THREE.Mesh(stripGeo, stripMat);
                strip.position.y = bh * 0.28;
                building.add(strip);
            }

            cityGroup.add(building);
        }

        const flyers = [];
        for (let i = 0; i < 18; i++) {
            const fGeo = new THREE.BoxGeometry(0.35, 0.16, 2.4);
            const fColor = palette[i % palette.length];
            const fMat = new THREE.MeshBasicMaterial({ color: fColor });
            const flyer = new THREE.Mesh(fGeo, fMat);

            const dir = (i % 2 === 0) ? 1 : -1;
            flyer.position.set(
                (Math.random() - 0.5) * 28,
                3 + Math.random() * 16,
                (Math.random() - 0.5) * 90
            );
            flyers.push({ mesh: flyer, speed: (0.28 + Math.random() * 0.35) * dir });
            scene.add(flyer);
        }

        const partCount = 320;
        const partGeo = new THREE.BufferGeometry();
        const pos = new Float32Array(partCount * 3);
        for (let i = 0; i < partCount * 3; i += 3) {
            pos[i] = (Math.random() - 0.5) * 60;
            pos[i + 1] = Math.random() * 28;
            pos[i + 2] = (Math.random() - 0.5) * 75;
        }
        partGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
        const partMat = new THREE.PointsMaterial({
            color: isBear ? 0xf87171 : (isBull ? 0xfbbf24 : 0x38bdf8),
            size: isBull ? 0.28 : 0.18,
            transparent: true,
            opacity: 0.8
        });
        const particles = new THREE.Points(partGeo, partMat);
        scene.add(particles);

        let targetMouseX = 0, targetMouseY = 0;
        const handleMove = (e) => {
            const w = window.parent ? window.parent.innerWidth : window.innerWidth;
            const h = window.parent ? window.parent.innerHeight : window.innerHeight;
            targetMouseX = (e.clientX / w - 0.5) * 2;
            targetMouseY = (e.clientY / h - 0.5) * 2;
        };
        try {
            window.parent.addEventListener("mousemove", handleMove);
        } catch (e) {
            window.addEventListener("mousemove", handleMove);
        }

        window.addEventListener("resize", () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });

        let clock = 0;
        function animate() {
            requestAnimationFrame(animate);
            clock += 0.01;

            const camTargetX = targetMouseX * 4.2 + Math.sin(clock * 0.6) * 1.2;
            const camTargetY = 11 - targetMouseY * 2.5;
            camera.position.x += (camTargetX - camera.position.x) * 0.04;
            camera.position.y += (camTargetY - camera.position.y) * 0.04;
            camera.lookAt(0, 6.5, -18);

            flyers.forEach(f => {
                f.mesh.position.z += f.speed;
                if (f.mesh.position.z > 35) f.mesh.position.z = -65;
                if (f.mesh.position.z < -65) f.mesh.position.z = 35;
            });

            const arr = particles.geometry.attributes.position.array;
            for (let i = 1; i < arr.length; i += 3) {
                if (isBear) {
                    arr[i] -= 0.14;
                    if (arr[i] < 0) arr[i] = 28;
                } else {
                    arr[i] += 0.045;
                    if (arr[i] > 28) arr[i] = 0;
                }
            }
            particles.geometry.attributes.position.needsUpdate = true;

            renderer.render(scene, camera);
        }
        animate();
    </script>
    </body>
    </html>
    """
    html_code = template.replace("__PAYLOAD__", payload)
    components.html(html_code, height=0)

# --- COMPONENT 2: MÈO FIN TOÀN THÂN TƯƠNG TÁC + PHỤ KIỆN TRANG BỊ + ĐA BIỂU CẢM ---
def render_interactive_meo_fin(npc_mood, player_name, message_html, equipped_items=None, dialogue_id="dlg_0"):
    sprites = load_all_npc_sprites()
    safe_name = player_name if player_name else "Bạn"
    equipped_items = equipped_items or []

    mood_reactions = {
        "npc_hi": f"Chào <span class='hl-orange'>{safe_name}</span>! Mèo Fin đã sẵn sàng cùng bạn chinh phục phố tài chính!",
        "npc_cheer": f"Cố lên <span class='hl-orange'>{safe_name}</span> ơi!! Tin vào chiến lược của mình, cú bứt phá đang ở ngay phía trước!",
        "npc_sad": f"Huhu đừng buồn nha <span class='hl-orange'>{safe_name}</span>... Thị trường có lúc thăng trầm, vòng sau tụi mình làm lại!",
        "npc_rich": f"Đỉnh nóc kịch trần luôn <span class='hl-orange'>{safe_name}</span>! Phong thái của một bậc thầy đầu tư đích thực!"
    }

    payload = json.dumps({
        "mood": npc_mood if npc_mood in sprites else "npc_hi",
        "sprites": sprites,
        "equipped": equipped_items,
        "msg": message_html,
        "moodReactions": mood_reactions,
        "id": dialogue_id
    })

    template = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@700;800;900&display=swap');
        * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; }
        body {
            background: transparent;
            font-family: 'Nunito', sans-serif;
            overflow: hidden;
        }
        .playground {
            position: relative;
            width: 100%;
            height: 248px;
            max-width: 1180px;
            margin: 0 auto;
        }
        #cat-actor {
            position: absolute;
            left: 16px;
            top: 14px;
            width: 158px;
            height: 178px;
            cursor: grab;
            z-index: 10;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: flex-end;
            touch-action: none;
        }
        #cat-actor:active {
            cursor: grabbing;
        }
        .cat-aura {
            position: absolute;
            bottom: 14px;
            width: 138px;
            height: 138px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(56,189,248,0.36) 0%, rgba(15,23,42,0) 72%);
            pointer-events: none;
        }
        #cat-visual-rig {
            position: relative;
            width: 150px;
            height: 154px;
            display: flex;
            align-items: center;
            justify-content: center;
            pointer-events: none;
        }
        .cat-img {
            width: 148px;
            height: 148px;
            object-fit: contain;
            filter: drop-shadow(0 8px 14px rgba(0,0,0,0.5));
            position: relative;
            z-index: 2;
        }
        .cat-fallback {
            font-size: 88px;
            position: relative;
            z-index: 2;
        }
        /* Lớp phụ kiện trang bị trên người Mèo Fin */
        .acc-layer {
            position: absolute;
            pointer-events: none;
            filter: drop-shadow(0 4px 6px rgba(0,0,0,0.55));
        }
        .acc-head {
            top: -12px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 5;
        }
        .acc-eyes {
            top: 46px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 4;
        }
        .acc-hand {
            bottom: 24px;
            right: 4px;
            z-index: 5;
        }
        .acc-back {
            bottom: 26px;
            left: 2px;
            z-index: 1;
        }
        .cat-shadow {
            width: 86px;
            height: 14px;
            background: rgba(0, 0, 0, 0.55);
            border-radius: 50%;
            margin-top: -8px;
            filter: blur(2px);
            pointer-events: none;
        }
        .cat-controls {
            position: absolute;
            left: 12px;
            bottom: 4px;
            z-index: 12;
            display: flex;
            gap: 5px;
            flex-wrap: wrap;
        }
        .mini-btn {
            background: rgba(15, 23, 42, 0.88);
            border: 1px solid rgba(56, 189, 248, 0.55);
            color: #E2E8F0;
            font-family: 'Nunito', sans-serif;
            font-size: 11.5px;
            font-weight: 800;
            padding: 4px 10px;
            border-radius: 999px;
            cursor: pointer;
            transition: transform 0.15s ease, background 0.15s ease, border-color 0.15s ease;
        }
        .mini-btn:hover {
            background: #1E293B;
            border-color: #F59E0B;
            color: #FDE68A;
            transform: translateY(-1px);
        }
        .mini-btn.active {
            background: #92400E;
            border-color: #F59E0B;
            color: #FEF3C7;
        }
        #bubble-wrap {
            position: absolute;
            top: 28px;
            left: 186px;
            right: 12px;
            cursor: pointer;
            z-index: 5;
            transition: left 0.35s ease, right 0.35s ease;
        }
        .name-pill {
            position: absolute;
            top: -15px;
            left: 26px;
            background: #92400E;
            color: #FEF3C7;
            font-size: 13.5px;
            font-weight: 900;
            padding: 4px 18px;
            border-radius: 999px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.3);
            z-index: 2;
            border: 2px solid #F59E0B;
        }
        .speech-box {
            background: #FFFBEB;
            color: #451A03;
            border-radius: 30px;
            padding: 22px 28px 20px 28px;
            min-height: 120px;
            display: flex;
            align-items: center;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.45), inset 0 -4px 0 #FDE68A;
            border: 3px solid #FDE68A;
            position: relative;
        }
        .speech-text {
            font-size: 17px;
            font-weight: 800;
            line-height: 1.48;
            color: #451A03;
        }
        .hl-blue { color: #0284C7; font-weight: 900; }
        .hl-orange { color: #D97706; font-weight: 900; }
        .hl-red { color: #DC2626; font-weight: 900; }
        .hl-green { color: #059669; font-weight: 900; }
        .next-indicator {
            position: absolute;
            bottom: -11px;
            left: 50%;
            transform: translateX(-50%);
            width: 0;
            height: 0;
            border-left: 11px solid transparent;
            border-right: 11px solid transparent;
            border-top: 13px solid #F59E0B;
        }
        .skip-hint {
            position: absolute;
            right: 22px;
            bottom: 7px;
            font-size: 11px;
            color: #B45309;
            opacity: 0.75;
            font-weight: 700;
        }
        .emote-pop {
            position: absolute;
            font-size: 22px;
            pointer-events: none;
            z-index: 20;
        }
    </style>
    </head>
    <body>
        <div class="playground" id="stage">
            <div id="cat-actor" title="Kéo thả Mèo Fin di chuyển hoặc bấm để đổi biểu cảm!">
                <div class="cat-aura"></div>
                <div id="cat-visual-rig">
                    <div id="acc-back-slot" class="acc-layer acc-back"></div>
                    <div id="cat-sprite"></div>
                    <div id="acc-eyes-slot" class="acc-layer acc-eyes"></div>
                    <div id="acc-head-slot" class="acc-layer acc-head"></div>
                    <div id="acc-hand-slot" class="acc-layer acc-hand"></div>
                </div>
                <div class="cat-shadow"></div>
            </div>

            <div class="cat-controls">
                <button class="mini-btn" id="btn-patrol">🚶 Đi dạo</button>
                <button class="mini-btn mood-btn" data-mood="npc_hi">😊 Chào</button>
                <button class="mini-btn mood-btn" data-mood="npc_cheer">🔥 Cổ vũ</button>
                <button class="mini-btn mood-btn" data-mood="npc_sad">😢 Buồn</button>
                <button class="mini-btn mood-btn" data-mood="npc_rich">😎 Ngầu</button>
            </div>

            <div id="bubble-wrap" title="Bấm vào khung để hiện nhanh toàn bộ chữ">
                <div class="name-pill">🐾 Mèo Fin</div>
                <div class="speech-box">
                    <div class="speech-text" id="speech-txt"></div>
                    <div class="skip-hint">Kéo mèo hoặc bấm để hiện nhanh ▸</div>
                    <div class="next-indicator" id="tri-node"></div>
                </div>
            </div>
        </div>

        <script>
            const DATA = __PAYLOAD__;
            const stage = document.getElementById("stage");
            const cat = document.getElementById("cat-actor");
            const rig = document.getElementById("cat-visual-rig");
            const spriteBox = document.getElementById("cat-sprite");
            const bubble = document.getElementById("bubble-wrap");
            const target = document.getElementById("speech-txt");
            const btnPatrol = document.getElementById("btn-patrol");
            const moodBtns = document.querySelectorAll(".mood-btn");

            // Render SVG Phụ kiện lên người Mèo Fin
            function renderAccessories(items) {
                const headSlot = document.getElementById("acc-head-slot");
                const eyesSlot = document.getElementById("acc-eyes-slot");
                const handSlot = document.getElementById("acc-hand-slot");
                const backSlot = document.getElementById("acc-back-slot");

                headSlot.innerHTML = "";
                eyesSlot.innerHTML = "";
                handSlot.innerHTML = "";
                backSlot.innerHTML = "";

                if (items.includes("crown")) {
                    headSlot.innerHTML = `
                        <svg width="56" height="34" viewBox="0 0 56 34">
                            <polygon points="4,28 10,8 21,20 28,4 35,20 46,8 52,28" fill="#FBBF24" stroke="#92400E" stroke-width="2.5" stroke-linejoin="round"/>
                            <rect x="6" y="26" width="44" height="6" rx="2" fill="#F59E0B" stroke="#92400E" stroke-width="2"/>
                            <circle cx="28" cy="18" r="3" fill="#EF4444"/>
                            <circle cx="15" cy="21" r="2.2" fill="#38BDF8"/>
                            <circle cx="41" cy="21" r="2.2" fill="#38BDF8"/>
                        </svg>`;
                } else if (items.includes("tophat")) {
                    headSlot.innerHTML = `
                        <svg width="64" height="38" viewBox="0 0 64 38">
                            <ellipse cx="32" cy="31" rx="28" ry="5.5" fill="#1E293B" stroke="#0F172A" stroke-width="2"/>
                            <rect x="16" y="6" width="32" height="25" rx="3" fill="#0F172A" stroke="#334155" stroke-width="2"/>
                            <rect x="16" y="23" width="32" height="5" fill="#F59E0B"/>
                        </svg>`;
                }

                if (items.includes("vr_visor")) {
                    eyesSlot.innerHTML = `
                        <svg width="74" height="26" viewBox="0 0 74 26">
                            <rect x="4" y="3" width="66" height="20" rx="8" fill="#0F172A" stroke="#38BDF8" stroke-width="2.5"/>
                            <rect x="9" y="7" width="56" height="12" rx="5" fill="url(#vrGrad)"/>
                            <defs>
                                <linearGradient id="vrGrad" x1="0" y1="0" x2="1" y2="0">
                                    <stop offset="0%" stop-color="#00F5D4"/>
                                    <stop offset="50%" stop-color="#38BDF8"/>
                                    <stop offset="100%" stop-color="#D946EF"/>
                                </linearGradient>
                            </defs>
                        </svg>`;
                }

                if (items.includes("briefcase")) {
                    handSlot.innerHTML = `
                        <svg width="36" height="32" viewBox="0 0 36 32">
                            <path d="M12,9 L12,5 C12,3.5 13.5,3 15,3 L21,3 C22.5,3 24,3.5 24,5 L24,9" fill="none" stroke="#FBBF24" stroke-width="2.5"/>
                            <rect x="3" y="9" width="30" height="20" rx="4" fill="#78350F" stroke="#FBBF24" stroke-width="2"/>
                            <rect x="15" y="15" width="6" height="5" rx="1" fill="#FBBF24"/>
                        </svg>`;
                }

                if (items.includes("jetpack")) {
                    backSlot.innerHTML = `
                        <svg width="42" height="58" viewBox="0 0 42 58">
                            <rect x="8" y="6" width="18" height="34" rx="7" fill="#334155" stroke="#38BDF8" stroke-width="2"/>
                            <polygon points="10,40 17,56 24,40" fill="#F97316"/>
                            <polygon points="13,40 17,50 21,40" fill="#FDE047"/>
                        </svg>`;
                }
            }

            renderAccessories(DATA.equipped);

            // Tự động tách nền trắng ngoài viền ảnh sprite
            const transparentCache = {};
            function removeOuterWhiteBg(dataUrl, callback) {
                if (!dataUrl) { callback(""); return; }
                if (transparentCache[dataUrl]) { callback(transparentCache[dataUrl]); return; }

                const img = new Image();
                img.onload = () => {
                    const size = 280;
                    const cvs = document.createElement("canvas");
                    cvs.width = size;
                    cvs.height = size;
                    const ctx = cvs.getContext("2d");
                    ctx.drawImage(img, 0, 0, size, size);

                    const imgData = ctx.getImageData(0, 0, size, size);
                    const d = imgData.data;
                    const visited = new Uint8Array(size * size);
                    const queue = new Int32Array(size * size);
                    let head = 0, tail = 0;

                    function isBgWhite(idx) {
                        const p = idx * 4;
                        return d[p] >= 232 && d[p + 1] >= 232 && d[p + 2] >= 232;
                    }

                    function pushIfBg(x, y) {
                        if (x < 0 || x >= size || y < 0 || y >= size) return;
                        const idx = y * size + x;
                        if (!visited[idx] && isBgWhite(idx)) {
                            visited[idx] = 1;
                            queue[tail++] = idx;
                        }
                    }

                    for (let x = 0; x < size; x++) {
                        pushIfBg(x, 0);
                        pushIfBg(x, size - 1);
                    }
                    for (let y = 0; y < size; y++) {
                        pushIfBg(0, y);
                        pushIfBg(size - 1, y);
                    }

                    while (head < tail) {
                        const idx = queue[head++];
                        d[idx * 4 + 3] = 0;
                        const x = idx % size;
                        const y = (idx / size) | 0;
                        pushIfBg(x - 1, y);
                        pushIfBg(x + 1, y);
                        pushIfBg(x, y - 1);
                        pushIfBg(x, y + 1);
                    }

                    for (let y = 1; y < size - 1; y++) {
                        for (let x = 1; x < size - 1; x++) {
                            const idx = y * size + x;
                            if (!visited[idx]) {
                                const hasTransparentNeighbor =
                                    visited[idx - 1] || visited[idx + 1] ||
                                    visited[idx - size] || visited[idx + size];
                                if (hasTransparentNeighbor) {
                                    const p = idx * 4;
                                    const brightness = (d[p] + d[p + 1] + d[p + 2]) / 3;
                                    if (brightness > 195) {
                                        d[p + 3] = Math.max(0, Math.min(255, (255 - brightness) * 3.5));
                                    }
                                }
                            }
                        }
                    }

                    ctx.putImageData(imgData, 0, 0);
                    const cleanUrl = cvs.toDataURL("image/png");
                    transparentCache[dataUrl] = cleanUrl;
                    callback(cleanUrl);
                };
                img.src = dataUrl;
            }

            let currentMood = DATA.mood;
            function setCatSprite(moodKey) {
                currentMood = moodKey;
                moodBtns.forEach(b => b.classList.toggle("active", b.dataset.mood === moodKey));

                const rawSrc = DATA.sprites[moodKey] || DATA.sprites["npc_hi"] || "";
                const emojiMap = { npc_hi: "🐱", npc_cheer: "🦁", npc_sad: "😿", npc_rich: "😎" };

                if (!rawSrc) {
                    spriteBox.innerHTML = `<div class="cat-fallback">${emojiMap[moodKey] || "🐱"}</div>`;
                    return;
                }
                removeOuterWhiteBg(rawSrc, (cleanSrc) => {
                    spriteBox.innerHTML = `<img src="${cleanSrc}" class="cat-img" draggable="false" alt="Mèo Fin"/>`;
                });
            }

            setCatSprite(currentMood);

            let activeTimer = null;
            let currentFullHtml = DATA.msg;
            let isTyping = false;

            function playTypewriter(htmlStr) {
                if (activeTimer) clearInterval(activeTimer);
                currentFullHtml = htmlStr;
                const tokens = htmlStr.match(/(<[^>]+>|[^<])/g) || [];
                let idx = 0, out = "";
                isTyping = true;
                target.innerHTML = "";

                activeTimer = setInterval(() => {
                    if (idx >= tokens.length) {
                        clearInterval(activeTimer);
                        isTyping = false;
                        return;
                    }
                    out += tokens[idx++];
                    while (idx < tokens.length && tokens[idx].startsWith("<")) {
                        out += tokens[idx++];
                    }
                    target.innerHTML = out;
                }, 18);
            }

            playTypewriter(DATA.msg);

            bubble.addEventListener("click", () => {
                if (isTyping) {
                    clearInterval(activeTimer);
                    target.innerHTML = currentFullHtml;
                    isTyping = false;
                }
            });

            if (window.gsap) {
                gsap.from("#bubble-wrap", { scale: 0.94, opacity: 0, duration: 0.35, ease: "back.out(1.6)" });
                gsap.to("#cat-visual-rig", { y: -6, scaleY: 1.02, duration: 1.05, repeat: -1, yoyo: true, ease: "sine.inOut" });
                gsap.to("#tri-node", { y: 5, duration: 0.55, repeat: -1, yoyo: true, ease: "sine.inOut" });
            }

            function updateBubbleSide(catX) {
                const stageW = stage.clientWidth;
                if (catX > stageW * 0.46) {
                    bubble.style.left = "12px";
                    bubble.style.right = "186px";
                } else {
                    bubble.style.left = "186px";
                    bubble.style.right = "12px";
                }
            }

            function spawnEmotes(x, y, moodKey) {
                const iconSets = {
                    npc_hi: ["🐾", "✨", "💛"],
                    npc_cheer: ["🔥", "⭐", "🚀", "💪"],
                    npc_sad: ["💧", "💔", "🥺"],
                    npc_rich: ["💰", "💎", "👑", "✨"]
                };
                const icons = iconSets[moodKey] || ["💛", "✨", "🐾"];
                for (let i = 0; i < 4; i++) {
                    const el = document.createElement("div");
                    el.className = "emote-pop";
                    el.textContent = icons[(Math.random() * icons.length) | 0];
                    el.style.left = (x + 55 + (Math.random() - 0.5) * 45) + "px";
                    el.style.top = (y + 20) + "px";
                    stage.appendChild(el);
                    if (window.gsap) {
                        gsap.to(el, {
                            y: -52 - Math.random() * 25,
                            x: (Math.random() - 0.5) * 55,
                            opacity: 0,
                            scale: 1.35,
                            duration: 0.85,
                            ease: "power2.out",
                            onComplete: () => el.remove()
                        });
                    } else {
                        setTimeout(() => el.remove(), 800);
                    }
                }
            }

            function triggerMoodSwitch(moodKey, updateSpeech = true) {
                setCatSprite(moodKey);
                spawnEmotes(cat.offsetLeft, cat.offsetTop, moodKey);
                if (window.gsap) {
                    if (moodKey === "npc_cheer" || moodKey === "npc_rich") {
                        gsap.fromTo("#cat-visual-rig",
                            { y: 0, scale: 1 },
                            { y: -22, scale: 1.1, duration: 0.45, ease: "back.out(2)", clearProps: "scale" }
                        );
                    } else if (moodKey === "npc_sad") {
                        gsap.fromTo("#cat-visual-rig",
                            { x: -6 },
                            { x: 0, duration: 0.4, ease: "elastic.out(1, 0.3)" }
                        );
                    } else {
                        gsap.fromTo("#cat-visual-rig",
                            { rotation: -8 },
                            { rotation: 0, duration: 0.45, ease: "elastic.out(1, 0.4)" }
                        );
                    }
                }
                if (updateSpeech && DATA.moodReactions[moodKey]) {
                    playTypewriter(DATA.moodReactions[moodKey]);
                }
            }

            moodBtns.forEach(btn => {
                btn.addEventListener("click", () => triggerMoodSwitch(btn.dataset.mood, true));
            });

            const moodCycle = ["npc_hi", "npc_cheer", "npc_rich", "npc_sad"];
            let isDragging = false;
            let movedDist = 0;
            let startX = 0, startY = 0, origLeft = 16, origTop = 14;
            let patrolActive = false;
            let patrolTimer = null;
            let patrolDir = 1;

            function stopPatrol() {
                patrolActive = false;
                btnPatrol.classList.remove("active");
                btnPatrol.textContent = "🚶 Đi dạo";
                if (patrolTimer) clearInterval(patrolTimer);
            }

            function startPatrol() {
                patrolActive = true;
                btnPatrol.classList.add("active");
                btnPatrol.textContent = "🧍 Dừng";
                let stepToggle = false;
                patrolTimer = setInterval(() => {
                    if (isDragging) return;
                    const maxX = Math.max(20, stage.clientWidth - cat.offsetWidth - 16);
                    let nextX = cat.offsetLeft + patrolDir * 16;
                    if (nextX >= maxX) {
                        nextX = maxX;
                        patrolDir = -1;
                        rig.style.transform = "scaleX(-1)";
                    } else if (nextX <= 16) {
                        nextX = 16;
                        patrolDir = 1;
                        rig.style.transform = "scaleX(1)";
                    }
                    stepToggle = !stepToggle;
                    if (window.gsap) {
                        gsap.to(cat, {
                            left: nextX,
                            top: stepToggle ? 8 : 16,
                            duration: 0.26,
                            ease: "power1.out"
                        });
                    } else {
                        cat.style.left = nextX + "px";
                    }
                    updateBubbleSide(nextX);
                }, 280);
            }

            btnPatrol.addEventListener("click", () => {
                if (patrolActive) stopPatrol();
                else startPatrol();
            });

            function onPointerDown(clientX, clientY) {
                isDragging = true;
                movedDist = 0;
                startX = clientX;
                startY = clientY;
                origLeft = cat.offsetLeft;
                origTop = cat.offsetTop;
            }

            function onPointerMove(clientX, clientY) {
                if (!isDragging) return;
                const dx = clientX - startX;
                const dy = clientY - startY;
                movedDist = Math.hypot(dx, dy);

                const maxX = Math.max(10, stage.clientWidth - cat.offsetWidth - 10);
                const maxY = Math.max(6, stage.clientHeight - cat.offsetHeight - 28);
                const newLeft = Math.max(10, Math.min(maxX, origLeft + dx));
                const newTop = Math.max(4, Math.min(maxY, origTop + dy));

                if (dx > 2) rig.style.transform = "scaleX(1)";
                if (dx < -2) rig.style.transform = "scaleX(-1)";

                cat.style.left = newLeft + "px";
                cat.style.top = newTop + "px";
                updateBubbleSide(newLeft);
            }

            function onPointerUp() {
                if (!isDragging) return;
                isDragging = false;
                if (movedDist < 6) {
                    const nextIdx = (moodCycle.indexOf(currentMood) + 1) % moodCycle.length;
                    triggerMoodSwitch(moodCycle[nextIdx], true);
                } else {
                    spawnEmotes(cat.offsetLeft, cat.offsetTop, currentMood);
                }
            }

            cat.addEventListener("mousedown", (e) => {
                e.preventDefault();
                onPointerDown(e.clientX, e.clientY);
            });
            window.addEventListener("mousemove", (e) => onPointerMove(e.clientX, e.clientY));
            window.addEventListener("mouseup", onPointerUp);

            cat.addEventListener("touchstart", (e) => {
                const t = e.touches[0];
                onPointerDown(t.clientX, t.clientY);
            }, { passive: true });
            window.addEventListener("touchmove", (e) => {
                if (!isDragging) return;
                const t = e.touches[0];
                onPointerMove(t.clientX, t.clientY);
            }, { passive: true });
            window.addEventListener("touchend", onPointerUp);
        </script>
    </body>
    </html>
    """
    html_code = template.replace("__PAYLOAD__", payload)
    components.html(html_code, height=250)

# --- DỮ LIỆU 3 MỨC ĐỘ THỬ THÁCH ---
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

# --- HÀM TẠO SẴN KẾT QUẢ THỊ TRƯỜNG CHO VÒNG (ĐỂ THẺ TIN TÌNH BÁO HOẠT ĐỘNG TRUNG THỰC) ---
def roll_round_market(scenario):
    outcomes = {}
    for asset in ASSETS_CONFIG:
        k = asset["key"]
        eff_prob = max(0.10, min(0.96, asset["win_prob"] + scenario["prob_shift"].get(k, 0.0)))
        is_win = random.random() < eff_prob
        ret_rate = random.uniform(*asset["win_range"]) if is_win else random.uniform(*asset["lose_range"])
        outcomes[k] = {
            "name": asset["name"],
            "is_win": is_win,
            "ret_rate": ret_rate
        }
    return outcomes

# --- KHỞI TẠO SESSION STATE ---
if "stage" not in st.session_state:
    st.session_state.stage = "enter_name"
if "player_name" not in st.session_state:
    st.session_state.player_name = ""
if "intro_idx" not in st.session_state:
    st.session_state.intro_idx = 0
if "world_mood" not in st.session_state:
    st.session_state.world_mood = "neutral"
if "fin_coins" not in st.session_state:
    st.session_state.fin_coins = 25
if "owned_accessories" not in st.session_state:
    st.session_state.owned_accessories = []
if "equipped_accessories" not in st.session_state:
    st.session_state.equipped_accessories = []
if "active_drawer" not in st.session_state:
    st.session_state.active_drawer = None

def start_new_game(diff_key):
    cfg = DIFFICULTIES[diff_key]
    p_name = st.session_state.player_name
    scen = random.choice(MARKET_SCENARIOS)
    st.session_state.diff_key = diff_key
    st.session_state.diff_name = cfg["name"]
    st.session_state.initial_capital = cfg["capital"]
    st.session_state.current_capital = cfg["capital"]
    st.session_state.max_rounds = cfg["rounds"]
    st.session_state.target_profit = cfg["target_profit"]
    st.session_state.current_round = 1
    st.session_state.scenario = scen
    st.session_state.pre_rolled_outcomes = roll_round_market(scen)
    st.session_state.last_round_results = None
    st.session_state.world_mood = "neutral"
    st.session_state.npc_mood = "npc_cheer"
    st.session_state.cards_used = {"shield": False, "intel": False, "leverage": False}
    st.session_state.active_card = None
    st.session_state.intel_tip = None
    st.session_state.alloc_history = []
    st.session_state.active_drawer = None
    st.session_state.npc_msg = (
        f"Tiến lên nào <span class='hl-orange'>{p_name}</span>! Với mức <span class='hl-blue'>{cfg['name']}</span>, "
        f"bạn có <span class='hl-blue'>{fmt_tr(cfg['capital'])}</span>, <span class='hl-blue'>{cfg['rounds']} vòng</span> "
        f"và <span class='hl-green'>3 Thẻ Quyền Năng</span> để chinh phục mốc lãi <span class='hl-green'>+{fmt_tr(cfg['target_profit'])}</span>!"
    )
    st.session_state.history = [{
        "Vòng": 0,
        "Tổng vốn (triệu)": round(cfg["capital"] / 1_000_000, 2),
        "Mục tiêu (triệu)": round((cfg["capital"] + cfg["target_profit"]) / 1_000_000, 2)
    }]
    for asset in ASSETS_CONFIG:
        st.session_state[f"alloc_{asset['key']}"] = asset["default_pct"]
    st.session_state.stage = "playing"

# --- LUÔN RENDER NỀN ĐÔ THỊ CYBERPUNK 3D TOÀN MÀN HÌNH ---
growth_ratio = (
    st.session_state.current_capital / st.session_state.initial_capital
    if "current_capital" in st.session_state and "initial_capital" in st.session_state
    else 1.0
)
render_fullscreen_cyberpunk_city(mood_state=st.session_state.world_mood, growth_ratio=growth_ratio)

# ==============================================================================
# THANH TIỆN ÍCH TRÊN CÙNG: VÍ FINCOIN, CỬA HÀNG PHỤ KIỆN & BẢNG XẾP HẠNG CÁ MẬP
# ==============================================================================
if st.session_state.stage != "enter_name":
    top_c1, top_c2, top_c3, top_c4 = st.columns([1.8, 1.1, 1.1, 1.1])
    with top_c1:
        eq_count = len(st.session_state.equipped_accessories)
        st.markdown(
            f"<div style='padding:6px 12px; background:rgba(15,23,42,0.8); border-radius:12px; border:1px solid rgba(56,189,248,0.3); font-size:14px;'>"
            f"👤 <b>{st.session_state.player_name}</b> &nbsp;|&nbsp; 🐾 Phụ kiện đang đeo: <b>{eq_count}</b></div>",
            unsafe_allow_html=True
        )
    with top_c2:
        st.markdown(
            f"<div style='padding:6px 12px; background:rgba(120,53,15,0.75); border-radius:12px; border:1px solid #F59E0B; text-align:center; font-size:14px;'>"
            f"🪙 Ví FinCoin: <b style='color:#FDE047;'>{st.session_state.fin_coins} FC</b></div>",
            unsafe_allow_html=True
        )
    with top_c3:
        shop_label = "✖️ Đóng Cửa Hàng" if st.session_state.active_drawer == "shop" else "🛍️ Cửa Hàng Mèo Fin"
        if st.button(shop_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "shop" else "shop"
            st.rerun()
    with top_c4:
        lb_label = "✖️ Đóng BXH" if st.session_state.active_drawer == "leaderboard" else "🏆 BXH Cá Mập"
        if st.button(lb_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "leaderboard" else "leaderboard"
            st.rerun()

# --- NGĂN KÉO CỬA HÀNG PHỤ KIỆN CHO MÈO FIN ---
if st.session_state.active_drawer == "shop":
    with st.container(border=True):
        st.subheader(f"🛍️ Cửa Hàng Phụ Kiện Mèo Fin (Số dư: {st.session_state.fin_coins} 🪙 FC)")
        st.caption("Dùng FinCoin kiếm được từ lợi nhuận đầu tư để mua và trang bị phụ kiện trực tiếp lên Mèo Fin!")
        s_cols = st.columns(len(SHOP_ACCESSORIES))
        for idx, item in enumerate(SHOP_ACCESSORIES):
            with s_cols[idx]:
                with st.container(border=True):
                    st.markdown(f"**{item['name']}**")
                    st.caption(item["desc"])
                    owned = item["id"] in st.session_state.owned_accessories
                    equipped = item["id"] in st.session_state.equipped_accessories

                    if not owned:
                        can_buy = st.session_state.fin_coins >= item["price"]
                        if st.button(
                            f"Mua • {item['price']} 🪙",
                            key=f"buy_{item['id']}",
                            type="primary" if can_buy else "secondary",
                            disabled=not can_buy,
                            use_container_width=True
                        ):
                            st.session_state.fin_coins -= item["price"]
                            st.session_state.owned_accessories.append(item["id"])
                            # Nếu cùng slot (ví dụ mũ và vương miện), thay thế món cùng slot
                            for other in SHOP_ACCESSORIES:
                                if other["slot"] == item["slot"] and other["id"] in st.session_state.equipped_accessories:
                                    st.session_state.equipped_accessories.remove(other["id"])
                            st.session_state.equipped_accessories.append(item["id"])
                            st.rerun()
                    else:
                        if equipped:
                            if st.button("✅ Đang đeo (Tháo)", key=f"unequip_{item['id']}", use_container_width=True):
                                st.session_state.equipped_accessories.remove(item["id"])
                                st.rerun()
                        else:
                            if st.button("👕 Đeo ngay", key=f"equip_{item['id']}", type="primary", use_container_width=True):
                                for other in SHOP_ACCESSORIES:
                                    if other["slot"] == item["slot"] and other["id"] in st.session_state.equipped_accessories:
                                        st.session_state.equipped_accessories.remove(other["id"])
                                st.session_state.equipped_accessories.append(item["id"])
                                st.rerun()

# --- NGĂN KÉO BẢNG XẾP HẠNG CÁ MẬP ---
if st.session_state.active_drawer == "leaderboard":
    with st.container(border=True):
        st.subheader("🏆 Bảng Xếp Hạng Cá Mập Phố FIN-CITY")
        board = get_global_leaderboard()
        rows_display = []
        medals = ["🥇", "🥈", "🥉"]
        for i, entry in enumerate(board[:10]):
            rank_str = medals[i] if i < 3 else f"#{i + 1}"
            is_me = (entry["name"].lower() == st.session_state.player_name.lower())
            rows_display.append({
                "Hạng": rank_str,
                "Nhà Đầu Tư": f"⭐ {entry['name']} (Bạn)" if is_me else entry["name"],
                "Hệ Đầu Tư": entry["archetype"],
                "Mức Độ": entry["diff"],
                "Tiền Lãi": f"{entry['profit']:+,.0f} đ",
                "ROI (%)": f"{entry['roi']:+.1f}%"
            })
        st.dataframe(pd.DataFrame(rows_display), use_container_width=True, hide_index=True)

# ==============================================================================
# GIAI ĐOẠN 0: NHẬP TÊN NGƯỜI CHƠI TRƯỚC KHI VÀO LUẬT CHƠI
# ==============================================================================
if st.session_state.stage == "enter_name":
    render_interactive_meo_fin(
        "npc_hi",
        "Cư dân mới",
        "Xin chào lữ khách! Chào mừng đến với đô thị tài chính <span class='hl-blue'>FIN-CITY 2077</span>. Trước khi mình phổ biến luật chơi, hãy cho mình biết <span class='hl-orange'>tên (hoặc biệt danh)</span> của bạn nhé!",
        equipped_items=st.session_state.equipped_accessories,
        dialogue_id="name_prompt"
    )

    _, mid_col, _ = st.columns([1.1, 1.8, 1.1])
    with mid_col:
        with st.container(border=True):
            st.markdown("<h3 style='text-align:center; margin-bottom:4px;'>🪪 ĐĂNG KÝ DANH TÍNH CƯ DÂN</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#94A3B8; font-size:14px;'>Mèo Fin sẽ đồng hành, cổ vũ và gọi tên bạn xuyên suốt thử thách</p>", unsafe_allow_html=True)

            name_val = st.text_input(
                "Tên của bạn:",
                value=st.session_state.player_name,
                placeholder="Nhập tên của bạn (ví dụ: Minh Khôi, Cá Mập GenZ...)",
                label_visibility="collapsed"
            )

            st.write("")
            if st.button("🚀 XÁC NHẬN TÊN & XEM LUẬT CHƠI", type="primary", use_container_width=True):
                clean_name = name_val.strip()
                if len(clean_name) == 0:
                    st.warning("⚠️ Bạn hãy nhập tên trước khi tiếp tục nhé!")
                else:
                    st.session_state.player_name = clean_name
                    st.session_state.intro_idx = 0
                    st.session_state.stage = "intro"
                    st.rerun()

# ==============================================================================
# GIAI ĐOẠN 1: GIỚI THIỆU LUẬT CHƠI CÁ NHÂN HÓA THEO TÊN NGƯỜI CHƠI
# ==============================================================================
elif st.session_state.stage == "intro":
    p_name = st.session_state.player_name
    intro_dialogues = [
        (
            "npc_hi",
            f"Rất vui được gặp <span class='hl-orange'>{p_name}</span>! Mình là <span class='hl-blue'>Mèo Fin</span>. Bạn có thể <span class='hl-green'>kéo thả mình đi khắp sân khấu</span>, bật nút <span class='hl-orange'>Đi dạo</span> hoặc vào <span class='hl-blue'>Cửa Hàng</span> sắm phụ kiện cho mình!"
        ),
        (
            "npc_cheer",
            f"Luật chơi dành cho <span class='hl-orange'>{p_name}</span>: Bạn nhận vốn <span class='hl-blue'>100 triệu</span> và chia tỷ trọng vào 5 kênh đầu tư qua từng vòng. Mỗi trận bạn có <span class='hl-green'>3 Thẻ Quyền Năng</span> (Bảo Hiểm, Tin Tình Báo, Đòn Bẩy x1.5) để lật ngược tình thế!"
        ),
        (
            "npc_rich",
            f"Cuối trận, mình sẽ phân tích <span class='hl-orange'>Hệ Đầu Tư</span> của bạn, vinh danh trên <span class='hl-blue'>Bảng Xếp Hạng Cá Mập</span> và thưởng <span class='hl-green'>FinCoin</span>! Vượt chỉ tiêu để nhận danh hiệu nhé <span class='hl-orange'>{p_name}</span>!"
        )
    ]

    mood, text = intro_dialogues[st.session_state.intro_idx]
    render_interactive_meo_fin(
        mood,
        p_name,
        text,
        equipped_items=st.session_state.equipped_accessories,
        dialogue_id=f"intro_{st.session_state.intro_idx}"
    )

    st.write("")
    _, c_btn1, c_btn2, _ = st.columns([1.1, 1.4, 1.4, 1.1])
    if st.session_state.intro_idx < len(intro_dialogues) - 1:
        if c_btn1.button("Tiếp theo ➡️", type="primary", use_container_width=True):
            st.session_state.intro_idx += 1
            st.rerun()
        if c_btn2.button("Bỏ qua luật chơi ⏭️", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()
    else:
        if c_btn1.button(f"🎯 Chọn Mức Độ Ngay, {p_name}!", type="primary", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()
        if c_btn2.button("✏️ Đổi lại tên", use_container_width=True):
            st.session_state.stage = "enter_name"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 2: CHỌN 3 MỨC ĐỘ (DỄ - TRUNG BÌNH - KHÓ)
# ==============================================================================
elif st.session_state.stage == "select_difficulty":
    p_name = st.session_state.player_name
    st.session_state.world_mood = "neutral"
    render_interactive_meo_fin(
        "npc_cheer",
        p_name,
        f"Nào <span class='hl-orange'>{p_name}</span>, hãy chọn <span class='hl-blue'>cấp độ thử thách</span> phù hợp với bản lĩnh của bạn! Độ khó càng cao, tiền thưởng <span class='hl-green'>FinCoin</span> khi chiến thắng càng hậu hĩnh đó nha!",
        equipped_items=st.session_state.equipped_accessories,
        dialogue_id="select_diff"
    )

    st.subheader(f"🎯 Chọn Mức Độ Thử Thách Cho {p_name}")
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
# GIAI ĐOẠN 3: ĐANG CHƠI — PHÂN BỔ VỐN + THẺ QUYỀN NĂNG THEO TỪNG VÒNG
# ==============================================================================
elif st.session_state.stage == "playing":
    p_name = st.session_state.player_name
    render_interactive_meo_fin(
        st.session_state.npc_mood,
        p_name,
        st.session_state.npc_msg,
        equipped_items=st.session_state.equipped_accessories,
        dialogue_id=f"round_{st.session_state.current_round}"
    )

    cur_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    cur_profit = cur_cap - init_cap
    target_profit = st.session_state.target_profit

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("🔄 Vòng Hiện Tại", f"Vòng {st.session_state.current_round} / {st.session_state.max_rounds}")
    m2.metric(f"💰 Vốn Của {p_name}", fmt_tr(cur_cap))
    m3.metric(
        "📈 Tiền Lãi Tích Lũy",
        f"{cur_profit / 1_000_000:+,.2f} triệu",
        delta=f"Mục tiêu: +{target_profit / 1_000_000:,.0f} triệu"
    )
    progress_val = max(0.0, min(1.0, cur_profit / target_profit)) if target_profit > 0 else 1.0
    m4.metric("🎯 Hoàn Thành Chỉ Tiêu", f"{int(progress_val * 100)}%")

    scen = st.session_state.scenario
    st.markdown(
        f"<div class='news-banner'><b>{scen['headline']}</b><br>"
        f"<span style='color:#CBD5E1;'>💡 Gợi ý cho {p_name}: {scen['hint']}</span></div>",
        unsafe_allow_html=True
    )

    if st.session_state.intel_tip:
        st.markdown(f"<div class='intel-banner'>{st.session_state.intel_tip}</div>", unsafe_allow_html=True)

    # --- THANH BỘ 3 THẺ QUYỀN NĂNG CHIẾN THUẬT ---
    with st.container(border=True):
        st.markdown("#### 🃏 Bộ Thẻ Quyền Năng Chiến Thuật (Mỗi thẻ dùng 1 lần/trận)")
        tc1, tc2, tc3 = st.columns(3)

        # Thẻ 1: Bảo Hiểm Vốn
        with tc1:
            used_shield = st.session_state.cards_used["shield"]
            is_active_shield = (st.session_state.active_card == "shield")
            st.markdown("**🛡️ Thẻ Bảo Hiểm Vốn**")
            st.caption("Chặn mức lỗ tối đa của cả danh mục vòng này không vượt quá -5%.")
            if is_active_shield:
                st.success("✨ ĐANG KÍCH HOẠT CHO VÒNG NÀY")
            elif used_shield:
                st.button("Đã sử dụng", key="btn_card_shield_used", disabled=True, use_container_width=True)
            else:
                if st.button("Kích hoạt Bảo Hiểm 🛡️", key="btn_card_shield", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["shield"] = True
                    st.session_state.active_card = "shield"
                    st.rerun()

        # Thẻ 2: Tin Tình Báo
        with tc2:
            used_intel = st.session_state.cards_used["intel"]
            st.markdown("**🕵️ Thẻ Tin Tình Báo**")
            st.caption("Mèo Fin tiết lộ ngay 1 kênh chắc chắn tăng hoặc sập trong vòng này.")
            if used_intel:
                st.button("Đã sử dụng", key="btn_card_intel_used", disabled=True, use_container_width=True)
            else:
                if st.button("Dùng Tin Tình Báo 🕵️", key="btn_card_intel", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["intel"] = True
                    # Tìm kênh có biến động rõ rệt nhất từ kết quả đã gieo sẵn của vòng
                    outcomes = st.session_state.pre_rolled_outcomes
                    best_k = max(outcomes.keys(), key=lambda x: abs(outcomes[x]["ret_rate"]))
                    info = outcomes[best_k]
                    direction = "TĂNG MẠNH 📈" if info["ret_rate"] >= 0 else "GIẢM SÂU 📉"
                    st.session_state.intel_tip = (
                        f"🕵️ <b>MẬT BÁO ĐỘC QUYỀN TỪ MÈO FIN:</b> Dữ liệu nội bộ cho thấy ở vòng {st.session_state.current_round} này, "
                        f"kênh <b>{info['name']}</b> chắc chắn sẽ <b>{direction} ({info['ret_rate'] * 100:+.1f}%)</b>!"
                    )
                    st.rerun()

        # Thẻ 3: Đòn Bẩy x1.5
        with tc3:
            used_lev = st.session_state.cards_used["leverage"]
            is_active_lev = (st.session_state.active_card == "leverage")
            st.markdown("**⚡ Thẻ Đòn Bẩy x1.5**")
            st.caption("Nhân 1.5 lần biến động (cả lời lẫn lỗ) của kênh có tỷ trọng cao nhất.")
            if is_active_lev:
                st.success("⚡ ĐANG KÍCH HOẠT CHO VÒNG NÀY")
            elif used_lev:
                st.button("Đã sử dụng", key="btn_card_lev_used", disabled=True, use_container_width=True)
            else:
                if st.button("Kích hoạt Đòn Bẩy ⚡", key="btn_card_lev", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["leverage"] = True
                    st.session_state.active_card = "leverage"
                    st.rerun()

    col_left, col_right = st.columns([1.45, 1])

    with col_left:
        with st.container(border=True):
            st.subheader(f"⚖️ Phân Bổ Danh Mục Vòng {st.session_state.current_round} (Tổng phải bằng 100%)")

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
                # Lưu lịch sử phân bổ để phân tích "Hệ Đầu Tư" cuối trận
                st.session_state.alloc_history.append(dict(allocations))

                # Xác định kênh có tỷ trọng cao nhất (nếu bật Đòn Bẩy x1.5)
                top_asset_key = max(allocations.keys(), key=lambda x: allocations[x])
                active_card = st.session_state.active_card
                outcomes = st.session_state.pre_rolled_outcomes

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

                    ret_rate = outcomes[k]["ret_rate"]
                    note_tag = ""
                    if active_card == "leverage" and k == top_asset_key:
                        ret_rate = ret_rate * 1.5
                        note_tag = " ⚡x1.5"

                    end_val = max(0.0, invested * (1 + ret_rate))
                    pnl = end_val - invested
                    new_capital += end_val

                    round_results.append({
                        "Danh mục": asset["name"] + note_tag,
                        "Tỷ trọng": f"{pct}%",
                        "Vốn đặt": invested,
                        "Biến động": ret_rate * 100,
                        "Lời / Lỗ": pnl
                    })

                # Áp dụng Thẻ Bảo Hiểm Vốn (-5% tối đa) nếu được bật
                shield_saved = 0.0
                if active_card == "shield":
                    min_allowed_cap = cur_cap * 0.95
                    if new_capital < min_allowed_cap:
                        shield_saved = min_allowed_cap - new_capital
                        new_capital = min_allowed_cap
                        round_results.append({
                            "Danh mục": "🛡️ Lá Chắn Bảo Hiểm Vốn",
                            "Tỷ trọng": "Kích hoạt",
                            "Vốn đặt": cur_cap,
                            "Biến động": 0.0,
                            "Lời / Lỗ": shield_saved
                        })

                round_pnl = new_capital - cur_cap
                new_profit = new_capital - init_cap
                st.session_state.current_capital = new_capital
                st.session_state.last_round_results = round_results
                st.session_state.active_card = None
                st.session_state.intel_tip = None
                st.session_state.history.append({
                    "Vòng": st.session_state.current_round,
                    "Tổng vốn (triệu)": round(new_capital / 1_000_000, 2),
                    "Mục tiêu (triệu)": round((init_cap + target_profit) / 1_000_000, 2)
                })

                if st.session_state.current_round >= st.session_state.max_rounds or new_capital <= 1_000_000:
                    st.session_state.stage = "gameover"
                    st.rerun()
                else:
                    st.session_state.current_round += 1
                    next_scen = random.choice(MARKET_SCENARIOS)
                    st.session_state.scenario = next_scen
                    st.session_state.pre_rolled_outcomes = roll_round_market(next_scen)

                    if shield_saved > 0:
                        st.session_state.world_mood = "neutral"
                        st.session_state.npc_mood = "npc_cheer"
                        st.session_state.npc_msg = (
                            f"Hú hồn chưa <span class='hl-orange'>{p_name}</span>! <span class='hl-blue'>Thẻ Bảo Hiểm Vốn</span> vừa cứu bạn khỏi cú sập nặng và hoàn lại "
                            f"<span class='hl-green'>+{fmt_vnd(shield_saved)}</span>! Sẵn sàng cho vòng {st.session_state.current_round} nào!"
                        )
                    elif round_pnl >= 0:
                        st.session_state.world_mood = "bull"
                        if new_profit >= target_profit:
                            st.session_state.npc_mood = "npc_rich"
                            st.session_state.npc_msg = (
                                f"Đỉnh quá <span class='hl-orange'>{p_name}</span> ơi! Bạn đã vượt chỉ tiêu lãi (<span class='hl-green'>+{fmt_tr(new_profit)}</span>) rồi! "
                                f"Giữ vững phong độ trong các vòng còn lại để lập kỷ lục trên BXH Cá Mập nhé!"
                            )
                        else:
                            st.session_state.npc_mood = "npc_cheer"
                            st.session_state.npc_msg = (
                                f"Cố lên <span class='hl-orange'>{p_name}</span>! Vòng vừa rồi bạn lãi <span class='hl-green'>+{fmt_vnd(round_pnl)}</span>! "
                                f"Chỉ còn thiếu <span class='hl-blue'>{fmt_tr(target_profit - new_profit)}</span> nữa là chạm mốc chiến thắng ở vòng {st.session_state.current_round} rồi!"
                            )
                    else:
                        st.session_state.world_mood = "bear"
                        st.session_state.npc_mood = "npc_sad"
                        st.session_state.npc_msg = (
                            f"Huhu <span class='hl-orange'>{p_name}</span> ơi... Thị trường vừa quay xe khiến bạn lỗ <span class='hl-red'>{fmt_vnd(round_pnl)}</span> ở vòng trước. "
                            f"Đừng nản lòng nha, điều chỉnh lại tỷ trọng để lội ngược dòng ở vòng {st.session_state.current_round} nào!"
                        )
                    st.rerun()

    with col_right:
        with st.container(border=True):
            st.subheader("📊 Hành Trình Vốn & Mục Tiêu")
            df_hist = pd.DataFrame(st.session_state.history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Tổng vốn (triệu)"],
                mode="lines+markers",
                name=f"Vốn của {p_name}",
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
                plot_bgcolor="rgba(15,23,42,0.45)",
                font=dict(color="#F8FAFC"),
                height=250,
                margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig, use_container_width=True)

        if st.session_state.last_round_results is not None:
            with st.container(border=True):
                st.subheader(f"🧾 Kết Quả Chi Tiết Vòng {st.session_state.current_round - 1}")
                for r in st.session_state.last_round_results:
                    if r["Vốn đặt"] > 0:
                        color = "#34D399" if r["Lời / Lỗ"] >= 0 else "#F87171"
                        pct_txt = f"{r['Biến động']:+.1f}% " if r["Biến động"] != 0 else ""
                        st.markdown(
                            f"**{r['Danh mục']}** ({r['Tỷ trọng']}): "
                            f"<span style='color:{color}; font-weight:800;'>{pct_txt}({r['Lời / Lỗ']:+,.0f} đ)</span>",
                            unsafe_allow_html=True
                        )

        if st.button("🔄 Đổi mức độ / Chơi lại từ đầu", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 4: TỔNG KẾT — DANH HIỆU + PHÂN TÍCH HỆ ĐẦU TƯ + BXH CÁ MẬP + THƯỞNG FC
# ==============================================================================
elif st.session_state.stage == "gameover":
    p_name = st.session_state.player_name
    final_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    final_profit = final_cap - init_cap
    roi_pct = (final_profit / init_cap) * 100.0
    target_profit = st.session_state.target_profit
    diff_cfg = DIFFICULTIES[st.session_state.diff_key]
    is_victory = final_profit >= target_profit

    # Phân tích Hệ Đầu Tư & Ghi danh BXH Cá Mập (chỉ cộng thưởng FinCoin 1 lần cho mỗi trận)
    archetype = analyze_investment_archetype(st.session_state.alloc_history)
    if "reward_granted_round" not in st.session_state or st.session_state.reward_granted_round != id(st.session_state.alloc_history):
        earned_fc = max(5, int(max(0, final_profit) / 1_500_000) + (25 if is_victory else 5))
        st.session_state.fin_coins += earned_fc
        st.session_state.last_earned_fc = earned_fc
        st.session_state.reward_granted_round = id(st.session_state.alloc_history)
        record_to_leaderboard(p_name, archetype["title"], diff_cfg["name"], final_profit, roi_pct)

    earned_fc = st.session_state.get("last_earned_fc", 10)

    if is_victory:
        st.session_state.world_mood = "win"
        st.balloons()
        earned_title = "💎 ĐẾ VƯƠNG ĐẦU TƯ PHỐ FIN-CITY" if final_profit >= target_profit * 1.6 else diff_cfg["win_title"]

        render_interactive_meo_fin(
            "npc_rich",
            p_name,
            f"CHÚC MỪNG <span class='hl-orange'>{p_name.upper()}</span>! Bạn lãi <span class='hl-green'>+{fmt_tr(final_profit)}</span> ({roi_pct:+.1f}%), "
            f"nhận thưởng <span class='hl-orange'>+{earned_fc} 🪙 FinCoin</span> và chính thức ghi danh lên <span class='hl-blue'>Bảng Xếp Hạng Cá Mập</span>!",
            equipped_items=st.session_state.equipped_accessories,
            dialogue_id="win_dlg"
        )

        st.markdown(
            f"""
            <div class="win-banner">
                <div style="font-size:14px; letter-spacing:2px; color:#A7F3D0; font-weight:800;">🏆 CHỨNG NHẬN DANH HIỆU CHÍNH THỨC • VINH DANH {p_name.upper()}</div>
                <div style="font-size:30px; font-weight:900; color:#FBBF24; margin:8px 0;">{earned_title}</div>
                <div style="font-size:16px; color:#F8FAFC;">
                    Tổng vốn cuối kỳ: <b>{fmt_vnd(final_cap)}</b> • Tiền lãi: <b>+{fmt_vnd(final_profit)} ({roi_pct:+.1f}%)</b> • Thưởng: <b style="color:#FDE047;">+{earned_fc} 🪙 FinCoin</b>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.session_state.world_mood = "lose"
        shortfall = target_profit - final_profit
        render_interactive_meo_fin(
            "npc_sad",
            p_name,
            f"Tiếc quá <span class='hl-orange'>{p_name}</span> ơi... Bạn còn thiếu <span class='hl-red'>{fmt_tr(shortfall)}</span> so với mục tiêu, "
            f"nhưng mình vẫn tặng bạn <span class='hl-orange'>+{earned_fc} 🪙 FinCoin</span> khích lệ! Xem phân tích <span class='hl-blue'>Hệ Đầu Tư</span> bên dưới để phục thù nhé!",
            equipped_items=st.session_state.equipped_accessories,
            dialogue_id="lose_dlg"
        )

        st.markdown(
            f"""
            <div class="lose-banner">
                <div style="font-size:26px; font-weight:900; color:#FCA5A5;">💥 {p_name.upper()} CHƯA ĐẠT MỤC TIÊU LỢI NHUẬN</div>
                <p style="font-size:15.5px; color:#FEE2E2; margin-top:6px;">
                    Yêu cầu: <b>+{fmt_vnd(target_profit)}</b> • Kết quả của bạn: <b>{final_profit:+,.0f} đ ({roi_pct:+.1f}%)</b> • Thưởng khích lệ: <b style="color:#FDE047;">+{earned_fc} 🪙 FinCoin</b>
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    # --- KHU VỰC PHÂN TÍCH "HỆ ĐẦU TƯ" & BẢNG XẾP HẠNG CÁ MẬP ---
    col_arch, col_lb = st.columns([1.05, 1.25])

    with col_arch:
        st.markdown(
            f"""
            <div class="archetype-box">
                <div style="font-size:12.5px; letter-spacing:1.5px; color:#D8B4FE; font-weight:800;">🧬 HỒ SƠ PHÂN TÍCH TÍNH CÁCH TÀI CHÍNH</div>
                <div style="font-size:24px; font-weight:900; color:#FBBF24; margin:6px 0;">{archetype['title']}</div>
                <div style="font-size:14.5px; color:#E2E8F0; font-style:italic; margin-bottom:10px;">"{archetype['tagline']}"</div>
                <div style="font-size:14px; color:#CBD5E1; line-height:1.55;">
                    ✅ <b>Điểm mạnh:</b> {archetype['strength']}<br>
                    💡 <b>Lời khuyên từ Mèo Fin:</b> {archetype['advice']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.container(border=True):
            st.subheader(f"📈 Biểu Đồ Vốn Của {p_name}")
            df_hist = pd.DataFrame(st.session_state.history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Tổng vốn (triệu)"],
                mode="lines+markers",
                name=f"Vốn của {p_name}",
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
                plot_bgcolor="rgba(15,23,42,0.45)",
                font=dict(color="#F8FAFC"),
                height=210,
                margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)

    with col_lb:
        with st.container(border=True):
            st.subheader("🏆 Bảng Xếp Hạng Cá Mập FIN-CITY (Top ROI %)")
            board = get_global_leaderboard()
            medals = ["🥇", "🥈", "🥉"]
            lb_rows = []
            for i, entry in enumerate(board[:8]):
                rank_str = medals[i] if i < 3 else f"#{i + 1}"
                is_me = (entry["name"].lower() == p_name.lower())
                lb_rows.append({
                    "Hạng": rank_str,
                    "Nhà Đầu Tư": f"⭐ {entry['name']}" if is_me else entry["name"],
                    "Hệ Đầu Tư": entry["archetype"],
                    "Mức": entry["diff"],
                    "ROI": f"{entry['roi']:+.1f}%"
                })
            st.dataframe(pd.DataFrame(lb_rows), use_container_width=True, hide_index=True, height=345)

    b1, b2, b3 = st.columns([1.3, 1.3, 1.1])
    if b1.button("🔁 CHƠI LẠI MỨC NÀY NGAY", type="primary", use_container_width=True):
        start_new_game(st.session_state.diff_key)
        st.rerun()
    if b2.button("🎯 ĐỔI MỨC ĐỘ KHÁC", use_container_width=True):
        st.session_state.stage = "select_difficulty"
        st.rerun()
    if b3.button("🛍️ VÀO CỬA HÀNG MÈO FIN", use_container_width=True):
        st.session_state.active_drawer = "shop"
        st.rerun()
