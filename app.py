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
    padding-top: 1.1rem !important;
}

div[data-testid="stMetric"] {
    background: rgba(11, 17, 32, 0.78) !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1.5px solid rgba(56, 189, 248, 0.35);
    border-radius: 18px;
    padding: 14px 18px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
}
div[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 800 !important;
    color: #38BDF8 !important;
    font-size: 1.4rem !important;
}
div[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
    font-weight: 700 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(11, 17, 32, 0.80) !important;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(56, 189, 248, 0.25) !important;
    border-radius: 20px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
}

.stButton > button {
    border-radius: 14px !important;
    font-family: 'Nunito', sans-serif !important;
    font-weight: 800 !important;
    font-size: 15px !important;
    padding: 10px 18px !important;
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
    background: rgba(15, 23, 42, 0.9) !important;
    color: #F8FAFC !important;
    border: 2px solid #38BDF8 !important;
    border-radius: 14px !important;
    font-size: 17px !important;
    font-weight: 800 !important;
    padding: 12px 16px !important;
    text-align: center;
}

.news-banner {
    background: rgba(14, 24, 48, 0.82);
    backdrop-filter: blur(12px);
    border: 1.5px solid #38BDF8;
    border-radius: 16px;
    padding: 14px 18px;
    margin: 8px 0 14px 0;
    font-size: 15px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
}

.lose-banner {
    background: rgba(69, 10, 10, 0.88);
    backdrop-filter: blur(12px);
    border: 2px solid #F87171;
    border-radius: 22px;
    padding: 24px;
    text-align: center;
    margin: 14px 0;
    box-shadow: 0 10px 30px rgba(239, 68, 68, 0.35);
}

.win-banner {
    background: rgba(6, 78, 59, 0.88);
    backdrop-filter: blur(12px);
    border: 2px solid #FBBF24;
    border-radius: 22px;
    padding: 24px;
    text-align: center;
    margin: 14px 0;
    box-shadow: 0 10px 35px rgba(251, 191, 36, 0.35);
}
</style>
""", unsafe_allow_html=True)

# --- HÀM FORMAT TIỀN TỆ ---
def fmt_vnd(val):
    return f"{val:,.0f} đ"

def fmt_tr(val):
    return f"{val / 1_000_000:,.2f} triệu"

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
    # Dự phòng nếu chưa có npc_sad thì dùng tạm npc_warn nếu có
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

# --- COMPONENT 2: MÈO FIN TOÀN THÂN TƯƠNG TÁC + ĐA BIỂU CẢM + HỘP THOẠI ---
def render_interactive_meo_fin(npc_mood, player_name, message_html, dialogue_id="dlg_0"):
    sprites = load_all_npc_sprites()
    safe_name = player_name if player_name else "Bạn"

    mood_reactions = {
        "npc_hi": f"Chào <span class='hl-orange'>{safe_name}</span>! Mèo Fin đã sẵn sàng cùng bạn chinh phục phố tài chính!",
        "npc_cheer": f"Cố lên <span class='hl-orange'>{safe_name}</span> ơi!! Tin vào chiến lược của mình, cú bứt phá đang ở ngay phía trước!",
        "npc_sad": f"Huhu đừng buồn nha <span class='hl-orange'>{safe_name}</span>... Thị trường có lúc thăng trầm, vòng sau tụi mình làm lại!",
        "npc_rich": f"Đỉnh nóc kịch trần luôn <span class='hl-orange'>{safe_name}</span>! Phong thái của một bậc thầy đầu tư đích thực!"
    }

    payload = json.dumps({
        "mood": npc_mood if npc_mood in sprites else "npc_hi",
        "sprites": sprites,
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
            height: 245px;
            max-width: 1180px;
            margin: 0 auto;
        }
        /* Nhân vật Mèo Fin toàn thân (đủ tay chân) */
        #cat-actor {
            position: absolute;
            left: 16px;
            top: 12px;
            width: 156px;
            height: 176px;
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
            width: 136px;
            height: 136px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(56,189,248,0.34) 0%, rgba(15,23,42,0) 72%);
            pointer-events: none;
        }
        .cat-shadow {
            width: 84px;
            height: 14px;
            background: rgba(0, 0, 0, 0.55);
            border-radius: 50%;
            margin-top: -8px;
            filter: blur(2px);
            pointer-events: none;
        }
        .cat-img {
            width: 148px;
            height: 148px;
            object-fit: contain;
            filter: drop-shadow(0 8px 14px rgba(0,0,0,0.5));
            pointer-events: none;
        }
        .cat-fallback {
            font-size: 88px;
            pointer-events: none;
        }
        /* Thanh điều khiển hành động & biểu cảm của Mèo Fin */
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
        /* Khung thoại Animal Crossing tự động né vị trí Mèo Fin */
        #bubble-wrap {
            position: absolute;
            top: 28px;
            left: 184px;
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
                <div id="cat-sprite"></div>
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
                <div class="name-pill" id="speaker-badge">🐾 Mèo Fin</div>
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
            const spriteBox = document.getElementById("cat-sprite");
            const bubble = document.getElementById("bubble-wrap");
            const target = document.getElementById("speech-txt");
            const btnPatrol = document.getElementById("btn-patrol");
            const moodBtns = document.querySelectorAll(".mood-btn");

            // Tự động tách nền trắng ngoài viền ảnh sprite (giữ nguyên lông trắng & mắt)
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

                    // Làm mượt viền răng cưa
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

            // Hiệu ứng chạy chữ Typewriter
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

            // Chuyển động nhún thở tự nhiên bằng GSAP
            if (window.gsap) {
                gsap.from("#bubble-wrap", { scale: 0.94, opacity: 0, duration: 0.35, ease: "back.out(1.6)" });
                gsap.to("#cat-sprite", { y: -6, scaleY: 1.02, duration: 1.05, repeat: -1, yoyo: true, ease: "sine.inOut" });
                gsap.to("#tri-node", { y: 5, duration: 0.55, repeat: -1, yoyo: true, ease: "sine.inOut" });
            }

            function updateBubbleSide(catX) {
                const stageW = stage.clientWidth;
                if (catX > stageW * 0.46) {
                    bubble.style.left = "12px";
                    bubble.style.right = "184px";
                } else {
                    bubble.style.left = "184px";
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
                        gsap.fromTo("#cat-sprite",
                            { y: 0, scale: 1 },
                            { y: -22, scale: 1.1, duration: 0.45, ease: "back.out(2)", clearProps: "scale" }
                        );
                    } else if (moodKey === "npc_sad") {
                        gsap.fromTo("#cat-sprite",
                            { x: -6 },
                            { x: 0, duration: 0.4, ease: "elastic.out(1, 0.3)" }
                        );
                    } else {
                        gsap.fromTo("#cat-sprite",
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

            // Kéo thả tự do + chạm để xoay vòng biểu cảm
            const moodCycle = ["npc_hi", "npc_cheer", "npc_rich", "npc_sad"];
            let isDragging = false;
            let movedDist = 0;
            let startX = 0, startY = 0, origLeft = 16, origTop = 12;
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
                        spriteBox.style.transform = "scaleX(-1)";
                    } else if (nextX <= 16) {
                        nextX = 16;
                        patrolDir = 1;
                        spriteBox.style.transform = "scaleX(1)";
                    }
                    stepToggle = !stepToggle;
                    if (window.gsap) {
                        gsap.to(cat, {
                            left: nextX,
                            top: stepToggle ? 8 : 14,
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

                if (dx > 2) spriteBox.style.transform = "scaleX(1)";
                if (dx < -2) spriteBox.style.transform = "scaleX(-1)";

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
    components.html(html_code, height=248)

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

# --- KHỞI TẠO SESSION STATE ---
if "stage" not in st.session_state:
    st.session_state.stage = "enter_name"
if "player_name" not in st.session_state:
    st.session_state.player_name = ""
if "intro_idx" not in st.session_state:
    st.session_state.intro_idx = 0
if "world_mood" not in st.session_state:
    st.session_state.world_mood = "neutral"

def start_new_game(diff_key):
    cfg = DIFFICULTIES[diff_key]
    p_name = st.session_state.player_name
    st.session_state.diff_key = diff_key
    st.session_state.diff_name = cfg["name"]
    st.session_state.initial_capital = cfg["capital"]
    st.session_state.current_capital = cfg["capital"]
    st.session_state.max_rounds = cfg["rounds"]
    st.session_state.target_profit = cfg["target_profit"]
    st.session_state.current_round = 1
    st.session_state.scenario = random.choice(MARKET_SCENARIOS)
    st.session_state.last_round_results = None
    st.session_state.world_mood = "neutral"
    st.session_state.npc_mood = "npc_cheer"
    st.session_state.npc_msg = (
        f"Tiến lên nào <span class='hl-orange'>{p_name}</span>! Với thử thách <span class='hl-blue'>{cfg['name']}</span>, "
        f"bạn có <span class='hl-blue'>{fmt_tr(cfg['capital'])}</span> và <span class='hl-blue'>{cfg['rounds']} vòng</span> "
        f"để đạt ít nhất <span class='hl-green'>+{fmt_tr(cfg['target_profit'])}</span> tiền lãi. Mình luôn cổ vũ cho bạn!"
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
# GIAI ĐOẠN 0: NHẬP TÊN NGƯỜI CHƠI TRƯỚC KHI VÀO LUẬT CHƠI
# ==============================================================================
if st.session_state.stage == "enter_name":
    render_interactive_meo_fin(
        "npc_hi",
        "Cư dân mới",
        "Xin chào lữ khách! Chào mừng đến với đô thị tài chính <span class='hl-blue'>FIN-CITY 2077</span>. Trước khi mình phổ biến luật chơi, hãy cho mình biết <span class='hl-orange'>tên (hoặc biệt danh)</span> của bạn nhé!",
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
            f"Rất vui được gặp <span class='hl-orange'>{p_name}</span>! Mình là <span class='hl-blue'>Mèo Fin</span>. Bạn có thể <span class='hl-green'>kéo thả mình đi khắp sân khấu</span>, bật nút <span class='hl-orange'>Đi dạo</span> hoặc bấm các nút biểu cảm bên dưới chân mình!"
        ),
        (
            "npc_cheer",
            f"Luật chơi dành cho <span class='hl-orange'>{p_name}</span>: Bạn sẽ chọn 1 trong 3 mức độ (<span class='hl-green'>Dễ</span>, <span class='hl-orange'>Trung bình</span>, <span class='hl-red'>Khó</span>), nhận vốn <span class='hl-blue'>100 triệu</span> và tự do chia tỷ trọng vào 5 kênh đầu tư qua từng vòng."
        ),
        (
            "npc_rich",
            f"Quy luật thực tế tại FIN-CITY: Danh mục <span class='hl-red'>rủi ro càng cao</span> thì tỷ lệ thua càng lớn, nhưng khi thắng lợi nhuận sẽ <span class='hl-green'>bứt phá vượt trội</span>! Vượt mốc tiền lãi yêu cầu để nhận danh hiệu nhé <span class='hl-orange'>{p_name}</span>!"
        )
    ]

    mood, text = intro_dialogues[st.session_state.intro_idx]
    render_interactive_meo_fin(mood, p_name, text, dialogue_id=f"intro_{st.session_state.intro_idx}")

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
        f"Nào <span class='hl-orange'>{p_name}</span>, hãy chọn <span class='hl-blue'>cấp độ thử thách</span> phù hợp với bản lĩnh của bạn! Độ khó càng cao, số vòng càng ít và <span class='hl-red'>mục tiêu tiền lãi</span> càng khốc liệt đó nha!",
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
# GIAI ĐOẠN 3: ĐANG CHƠI — PHÂN BỔ VỐN THEO TỪNG VÒNG
# ==============================================================================
elif st.session_state.stage == "playing":
    p_name = st.session_state.player_name
    render_interactive_meo_fin(
        st.session_state.npc_mood,
        p_name,
        st.session_state.npc_msg,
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

                    eff_prob = max(0.10, min(0.96, asset["win_prob"] + scen["prob_shift"].get(k, 0.0)))
                    is_win = random.random() < eff_prob
                    ret_rate = random.uniform(*asset["win_range"]) if is_win else random.uniform(*asset["lose_range"])

                    end_val = max(0.0, invested * (1 + ret_rate))
                    pnl = end_val - invested
                    new_capital += end_val

                    round_results.append({
                        "Danh mục": asset["name"],
                        "Tỷ trọng": f"{pct}%",
                        "Vốn đặt": invested,
                        "Biến động": ret_rate * 100,
                        "Lời / Lỗ": pnl
                    })

                round_pnl = new_capital - cur_cap
                new_profit = new_capital - init_cap
                st.session_state.current_capital = new_capital
                st.session_state.last_round_results = round_results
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
                    st.session_state.scenario = random.choice(MARKET_SCENARIOS)
                    if round_pnl >= 0:
                        st.session_state.world_mood = "bull"
                        if new_profit >= target_profit:
                            st.session_state.npc_mood = "npc_rich"
                            st.session_state.npc_msg = (
                                f"Đỉnh quá <span class='hl-orange'>{p_name}</span> ơi! Bạn đã vượt chỉ tiêu lãi (<span class='hl-green'>+{fmt_tr(new_profit)}</span>) rồi! "
                                f"Giữ vững phong độ trong các vòng còn lại để lập kỷ lục mới nhé!"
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
                        st.markdown(
                            f"**{r['Danh mục']}** ({r['Tỷ trọng']}): "
                            f"<span style='color:{color}; font-weight:800;'>{r['Biến động']:+.1f}% ({r['Lời / Lỗ']:+,.0f} đ)</span>",
                            unsafe_allow_html=True
                        )

        if st.button("🔄 Đổi mức độ / Chơi lại từ đầu", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 4: TỔNG KẾT — THẮNG NHẬN DANH HIỆU / THUA HIỆN KHUNG CHƠI LẠI
# ==============================================================================
elif st.session_state.stage == "gameover":
    p_name = st.session_state.player_name
    final_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    final_profit = final_cap - init_cap
    target_profit = st.session_state.target_profit
    diff_cfg = DIFFICULTIES[st.session_state.diff_key]
    is_victory = final_profit >= target_profit

    if is_victory:
        st.session_state.world_mood = "win"
        st.balloons()
        earned_title = "💎 ĐẾ VƯƠNG ĐẦU TƯ PHỐ FIN-CITY" if final_profit >= target_profit * 1.6 else diff_cfg["win_title"]

        render_interactive_meo_fin(
            "npc_rich",
            p_name,
            f"CHÚC MỪNG <span class='hl-orange'>{p_name.upper()}</span>! Bạn đã đạt tiền lãi <span class='hl-green'>+{fmt_tr(final_profit)}</span> "
            f"(vượt mốc <span class='hl-blue'>+{fmt_tr(target_profit)}</span>) và chính thức nhận danh hiệu <span class='hl-orange'>{earned_title}</span>!",
            dialogue_id="win_dlg"
        )

        st.markdown(
            f"""
            <div class="win-banner">
                <div style="font-size:14px; letter-spacing:2px; color:#A7F3D0; font-weight:800;">🏆 CHỨNG NHẬN DANH HIỆU CHÍNH THỨC • VINH DANH {p_name.upper()}</div>
                <div style="font-size:32px; font-weight:900; color:#FBBF24; margin:10px 0;">{earned_title}</div>
                <div style="font-size:17px; color:#F8FAFC;">
                    Nhà đầu tư: <b>{p_name}</b> • Mức độ: <b>{diff_cfg['name']}</b><br>
                    Tổng vốn cuối kỳ: <b>{fmt_vnd(final_cap)}</b> • Tiền lãi ròng: <b>+{fmt_vnd(final_profit)}</b>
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
            f"Tiếc quá <span class='hl-orange'>{p_name}</span> ơi... Sau {st.session_state.max_rounds} vòng, tiền lãi của bạn là <span class='hl-orange'>{final_profit / 1_000_000:+,.2f} triệu</span>, "
            f"vẫn còn thiếu <span class='hl-red'>{fmt_tr(shortfall)}</span> so với mục tiêu. Bấm <span class='hl-blue'>Chơi Lại</span> để phục thù nhé!",
            dialogue_id="lose_dlg"
        )

        st.markdown(
            f"""
            <div class="lose-banner">
                <div style="font-size:28px; font-weight:900; color:#FCA5A5;">💥 {p_name.upper()} CHƯA ĐẠT MỤC TIÊU LỢI NHUẬN</div>
                <p style="font-size:16px; color:#FEE2E2; margin-top:8px;">
                    Bạn cần đạt lãi tối thiểu <b>+{fmt_vnd(target_profit)}</b> nhưng kết thúc ở mức <b>{final_profit:+,.0f} đ</b>.<br>
                    Hãy thử điều chỉnh lại tỷ trọng giữa các kênh an toàn và bứt phá để chiến thắng nhé!
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    c_chart, c_last = st.columns([1.4, 1])
    with c_chart:
        with st.container(border=True):
            st.subheader(f"📈 Biểu Đồ Biến Động Vốn Của {p_name}")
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
                height=260,
                margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)

    with c_last:
        if st.session_state.last_round_results is not None:
            with st.container(border=True):
                st.subheader("🧾 Kết Quả Vòng Cuối Cùng")
                for r in st.session_state.last_round_results:
                    if r["Vốn đặt"] > 0:
                        color = "#34D399" if r["Lời / Lỗ"] >= 0 else "#F87171"
                        st.markdown(
                            f"**{r['Danh mục']}** ({r['Tỷ trọng']}): "
                            f"<span style='color:{color}; font-weight:800;'>{r['Biến động']:+.1f}% ({r['Lời / Lỗ']:+,.0f} đ)</span>",
                            unsafe_allow_html=True
                        )

    b1, b2, b3 = st.columns([1.3, 1.3, 1])
    if b1.button("🔁 CHƠI LẠI MỨC NÀY NGAY", type="primary", use_container_width=True):
        start_new_game(st.session_state.diff_key)
        st.rerun()
    if b2.button("🎯 ĐỔI MỨC ĐỘ KHÁC", use_container_width=True):
        st.session_state.stage = "select_difficulty"
        st.rerun()
    if b3.button("✏️ Đổi tên người chơi", use_container_width=True):
        st.session_state.stage = "enter_name"
        st.rerun()
