import base64
import json
from pathlib import Path
import streamlit.components.v1 as components

MOOD_ALIASES = {
    "npc_cheer": "npc_cheer",
    "cheer": "npc_cheer",
    "npc_rich": "npc_rich",
    "rich": "npc_rich",
    "npc_sad": "npc_sad",
    "sad": "npc_sad",
    "neutral": "neutral",
    "idle": "neutral",
}

MOOD_BADGES = {
    "npc_cheer": ("CỔ VŨ", "#22d3ee", "rgba(34, 211, 238, 0.16)"),
    "npc_rich":  ("ĐẠI GIA", "#fde047", "rgba(253, 224, 71, 0.16)"),
    "npc_sad":   ("AN ỦI", "#fb7185", "rgba(251, 113, 133, 0.16)"),
    "neutral":   ("CỐ VẤN", "#c084fc", "rgba(192, 132, 252, 0.16)"),
}

MOOD_INT_MAP = {
    "neutral": 0,
    "npc_cheer": 1,
    "npc_rich": 2,
    "npc_sad": 3,
}

CAT_CARD_HTML = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=Nunito:wght@600;700;800&display=swap');
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
    width: 100%;
    height: 100%;
    background: transparent;
    overflow: hidden;
    font-family: 'Nunito', sans-serif;
}
.cat-card {
    position: relative;
    display: flex;
    align-items: center;
    gap: 14px;
    width: 100%;
    min-height: 148px;
    padding: 12px 16px;
    border-radius: 18px;
    background: linear-gradient(135deg, rgba(13, 19, 48, 0.90) 0%, rgba(28, 17, 56, 0.88) 100%);
    border: 1.5px solid rgba(56, 189, 248, 0.48);
    box-shadow: 0 12px 30px rgba(4, 6, 20, 0.56), inset 0 0 24px rgba(56, 189, 248, 0.10);
    backdrop-filter: blur(12px);
    overflow: hidden;
}
.cat-card[data-mood="npc_rich"] {
    border-color: rgba(253, 224, 71, 0.65);
    box-shadow: 0 12px 30px rgba(4, 6, 20, 0.58), inset 0 0 28px rgba(251, 191, 36, 0.14);
}
.cat-card[data-mood="npc_sad"] {
    border-color: rgba(251, 113, 133, 0.56);
    box-shadow: 0 12px 30px rgba(4, 6, 20, 0.58), inset 0 0 26px rgba(244, 63, 94, 0.12);
}
.cat-card[data-mood="npc_cheer"] {
    border-color: rgba(74, 222, 128, 0.58);
    box-shadow: 0 12px 30px rgba(4, 6, 20, 0.58), inset 0 0 26px rgba(34, 211, 238, 0.14);
}
.cat-stage {
    position: relative;
    flex-shrink: 0;
    width: 122px;
    height: 122px;
    border-radius: 16px;
    background: radial-gradient(circle at 50% 62%, rgba(56, 189, 248, 0.22) 0%, rgba(15, 23, 42, 0.68) 74%);
    border: 1px solid rgba(148, 163, 184, 0.22);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    user-select: none;
    overflow: hidden;
}
.cat-stage.pet-pop {
    animation: catPetPop 0.42s cubic-bezier(0.22, 1, 0.36, 1);
}
@keyframes catPetPop {
    0%   { transform: scale(1); }
    35%  { transform: scale(0.91) rotate(-4deg); }
    70%  { transform: scale(1.08) rotate(3deg); }
    100% { transform: scale(1) rotate(0deg); }
}
#fin-cat-rive, #fin-cat-lottie {
    width: 100%;
    height: 100%;
    display: none;
}
#fin-cat-rive { display: none; }
#fin-cat-svg {
    width: 118px;
    height: 118px;
    display: block;
    overflow: visible;
}
/* Ẩn/hiện chi tiết khuôn mặt theo tâm trạng */
.mood-layer { display: none; }
.cat-card[data-mood="neutral"]   .layer-neutral { display: inline; }
.cat-card[data-mood="npc_cheer"] .layer-cheer   { display: inline; }
.cat-card[data-mood="npc_rich"]  .layer-rich    { display: inline; }
.cat-card[data-mood="npc_sad"]   .layer-sad     { display: inline; }

/* Chuyển động riêng từng bộ phận */
.cat-body-group {
    transform-origin: 60px 104px;
    animation: catBreath 2.8s ease-in-out infinite;
}
.cat-card[data-mood="npc_cheer"] .cat-body-group {
    animation: catJump 0.72s cubic-bezier(0.36, 0.07, 0.19, 0.97) infinite alternate;
}
.cat-card[data-mood="npc_rich"] .cat-body-group {
    animation: catVibing 1.2s ease-in-out infinite;
}
.cat-card[data-mood="npc_sad"] .cat-body-group {
    animation: catDroop 3.2s ease-in-out infinite;
}
@keyframes catBreath {
    0%, 100% { transform: translateY(0) scaleY(1); }
    50%      { transform: translateY(-2px) scaleY(1.02); }
}
@keyframes catJump {
    0%   { transform: translateY(2px) scaleX(1.04) scaleY(0.95); }
    100% { transform: translateY(-7px) scaleX(0.97) scaleY(1.04); }
}
@keyframes catVibing {
    0%, 100% { transform: rotate(-2.5deg) translateY(0); }
    50%      { transform: rotate(2.5deg) translateY(-4px); }
}
@keyframes catDroop {
    0%, 100% { transform: translateY(2px) rotate(-1deg); }
    50%      { transform: translateY(4px) rotate(1deg); }
}
.cat-tail {
    transform-origin: 83px 88px;
    animation: tailWag 2.0s ease-in-out infinite alternate;
}
.cat-card[data-mood="npc_cheer"] .cat-tail,
.cat-card[data-mood="npc_rich"]  .cat-tail {
    animation-duration: 0.45s;
}
.cat-card[data-mood="npc_sad"] .cat-tail {
    animation: tailSlow 3.6s ease-in-out infinite alternate;
}
@keyframes tailWag {
    0%   { transform: rotate(-8deg); }
    100% { transform: rotate(16deg); }
}
@keyframes tailSlow {
    0%   { transform: rotate(-22deg); }
    100% { transform: rotate(-12deg); }
}
.cat-ear-l { transform-origin: 39px 41px; }
.cat-ear-r { transform-origin: 81px 41px; }
.cat-card[data-mood="npc_sad"] .cat-ear-l { transform: rotate(-22deg) translateY(3px); }
.cat-card[data-mood="npc_sad"] .cat-ear-r { transform: rotate(22deg) translateY(3px); }
.eye-blink {
    transform-origin: 60px 58px;
    animation: catBlink 4.2s infinite;
}
@keyframes catBlink {
    0%, 92%, 100% { transform: scaleY(1); }
    95%           { transform: scaleY(0.12); }
}
.tear-drop {
    animation: tearFall 1.6s ease-in infinite;
}
.tear-drop.t2 { animation-delay: 0.8s; }
@keyframes tearFall {
    0%   { transform: translateY(0); opacity: 0; }
    20%  { opacity: 0.95; }
    100% { transform: translateY(20px); opacity: 0; }
}
.coin-float {
    animation: coinRise 1.8s ease-out infinite;
    transform-box: fill-box;
    transform-origin: center;
}
.coin-float.c2 { animation-delay: 0.6s; }
.coin-float.c3 { animation-delay: 1.2s; }
@keyframes coinRise {
    0%   { transform: translateY(8px) scale(0.7); opacity: 0; }
    25%  { opacity: 1; }
    100% { transform: translateY(-18px) scale(1.1); opacity: 0; }
}
.sparkle-pop {
    animation: spkPulse 1.1s ease-in-out infinite alternate;
    transform-box: fill-box;
    transform-origin: center;
}
.sparkle-pop.s2 { animation-delay: -0.55s; }
@keyframes spkPulse {
    0%   { transform: scale(0.6) rotate(0deg); opacity: 0.45; }
    100% { transform: scale(1.22) rotate(22deg); opacity: 1; }
}
.shades-gleam {
    animation: gleamSlide 2.6s ease-in-out infinite;
}
@keyframes gleamSlide {
    0%, 60% { transform: translateX(-18px); opacity: 0; }
    78%     { opacity: 0.8; }
    100%    { transform: translateX(30px); opacity: 0; }
}
.pet-fx {
    position: absolute;
    font-size: 15px;
    font-weight: 800;
    pointer-events: none;
    animation: petFloat 0.85s ease-out forwards;
}
@keyframes petFloat {
    0%   { transform: translate(-50%, 0) scale(0.6); opacity: 1; }
    100% { transform: translate(-50%, -44px) scale(1.2); opacity: 0; }
}
/* Phần hội thoại bên phải */
.cat-content {
    flex: 1 1 auto;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 7px;
}
.cat-header {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
}
.cat-name {
    font-family: 'Chakra Petch', sans-serif;
    font-size: 15.5px;
    font-weight: 700;
    letter-spacing: 0.8px;
    color: #f8fafc;
}
.cat-badge {
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
}
.cat-hint {
    margin-left: auto;
    font-size: 10px;
    color: #94a3b8;
    letter-spacing: 0.3px;
}
.cat-msg {
    font-size: 13.5px;
    line-height: 1.5;
    font-weight: 600;
    color: #e2e8f0;
    word-break: break-word;
}
/* Khớp sẵn các thẻ màu từ app.py */
.hl-orange { color: #fb923c; font-weight: 800; }
.hl-green  { color: #4ade80; font-weight: 800; text-shadow: 0 0 10px rgba(74, 222, 128, 0.38); }
.hl-blue   { color: #38bdf8; font-weight: 800; text-shadow: 0 0 10px rgba(56, 189, 248, 0.38); }
.hl-red    { color: #fb7185; font-weight: 800; text-shadow: 0 0 10px rgba(251, 113, 133, 0.38); }
</style>
</head>
<body>
<div class="cat-card" id="cat-card" data-mood="neutral">
    <div class="cat-stage" id="cat-stage" title="Chạm để cưng nựng Mèo Fin">
        <canvas id="fin-cat-rive" width="244" height="244"></canvas>
        <div id="fin-cat-lottie"></div>
        <svg id="fin-cat-svg" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" aria-label="Mèo Fin">
            <defs>
                <radialGradient id="catHalo" cx="50%" cy="55%" r="52%">
                    <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.42"/>
                    <stop offset="100%" stop-color="#0f172a" stop-opacity="0"/>
                </radialGradient>
                <linearGradient id="catFur" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#f8fafc"/>
                    <stop offset="100%" stop-color="#cbd5e1"/>
                </linearGradient>
                <linearGradient id="catJacket" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#312e81"/>
                    <stop offset="100%" stop-color="#0f172a"/>
                </linearGradient>
                <clipPath id="shadesClip">
                    <path d="M 33 50 H 56 L 54 62 Q 44 65 35 60 Z M 64 50 H 87 L 85 60 Q 76 65 66 62 Z"/>
                </clipPath>
            </defs>
            <circle cx="60" cy="64" r="52" fill="url(#catHalo)"/>

            <!-- Hiệu ứng bay theo tâm trạng -->
            <g class="mood-layer layer-cheer">
                <path class="sparkle-pop" d="M 18 28 L 20 22 L 22 28 L 28 30 L 22 32 L 20 38 L 18 32 L 12 30 Z" fill="#4ade80"/>
                <path class="sparkle-pop s2" d="M 101 24 L 102.5 19 L 104 24 L 109 25.5 L 104 27 L 102.5 32 L 101 27 L 96 25.5 Z" fill="#fde047"/>
            </g>
            <g class="mood-layer layer-rich">
                <g class="coin-float">
                    <circle cx="20" cy="40" r="7" fill="#fbbf24" stroke="#fef08a" stroke-width="1.5"/>
                    <text x="20" y="43" text-anchor="middle" font-size="7" font-weight="800" fill="#78350f">$</text>
                </g>
                <g class="coin-float c2">
                    <circle cx="101" cy="36" r="6.5" fill="#fbbf24" stroke="#fef08a" stroke-width="1.5"/>
                    <text x="101" y="39" text-anchor="middle" font-size="6.5" font-weight="800" fill="#78350f">$</text>
                </g>
                <g class="coin-float c3">
                    <circle cx="60" cy="18" r="5.5" fill="#fde047" stroke="#ffffff" stroke-width="1"/>
                </g>
            </g>

            <!-- Toàn thân Mèo Fin -->
            <g class="cat-body-group">
                <!-- Đuôi -->
                <path class="cat-tail" d="M 80 88 Q 102 82 104 64 Q 104 56 97 59" fill="none" stroke="#e2e8f0" stroke-width="9" stroke-linecap="round"/>
                <path class="cat-tail" d="M 97 65 Q 102 58 97 59" fill="none" stroke="#22d3ee" stroke-width="3" stroke-linecap="round"/>

                <!-- Thân & áo cyber -->
                <path d="M 38 78 Q 60 72 82 78 L 87 109 Q 60 116 33 109 Z" fill="url(#catJacket)" stroke="#38bdf8" stroke-width="1.8"/>
                <path d="M 52 78 L 60 92 L 68 78" fill="#0f172a" stroke="#22d3ee" stroke-width="1.4"/>
                <!-- Vòng cổ coin vàng -->
                <circle cx="60" cy="86" r="6.5" fill="#fbbf24" stroke="#fef08a" stroke-width="1.4"/>
                <text x="60" y="88.5" text-anchor="middle" font-size="6.2" font-weight="800" fill="#78350f">FC</text>

                <!-- Tai trái / phải -->
                <g class="cat-ear-l">
                    <polygon points="30,49 26,18 52,36" fill="url(#catFur)" stroke="#94a3b8" stroke-width="1.2"/>
                    <polygon points="33,44 31,26 47,36" fill="#f472b6"/>
                </g>
                <g class="cat-ear-r">
                    <polygon points="90,49 94,18 68,36" fill="url(#catFur)" stroke="#94a3b8" stroke-width="1.2"/>
                    <polygon points="87,44 89,26 73,36" fill="#f472b6"/>
                </g>

                <!-- Đầu -->
                <ellipse cx="60" cy="56" rx="33" ry="27" fill="url(#catFur)" stroke="#94a3b8" stroke-width="1.2"/>
                <!-- Trán sọc cyber -->
                <path d="M 52 31 L 55 39 M 60 29 L 60 39 M 68 31 L 65 39" stroke="#38bdf8" stroke-width="2.4" stroke-linecap="round"/>

                <!-- Tai nghe neon -->
                <rect x="22" y="48" width="8" height="16" rx="4" fill="#0f172a" stroke="#22d3ee" stroke-width="1.8"/>
                <rect x="90" y="48" width="8" height="16" rx="4" fill="#0f172a" stroke="#f472b6" stroke-width="1.8"/>

                <!-- Má hồng -->
                <ellipse cx="38" cy="63" rx="6" ry="3.2" fill="#f472b6" opacity="0.45"/>
                <ellipse cx="82" cy="63" rx="6" ry="3.2" fill="#f472b6" opacity="0.45"/>

                <!-- Mắt Neutral -->
                <g class="mood-layer layer-neutral eye-blink">
                    <ellipse cx="46" cy="55" rx="5" ry="6" fill="#0f172a"/>
                    <ellipse cx="74" cy="55" rx="5" ry="6" fill="#0f172a"/>
                    <circle cx="47.5" cy="53" r="2" fill="#67e8f9"/>
                    <circle cx="75.5" cy="53" r="2" fill="#67e8f9"/>
                </g>
                <!-- Mắt Cheer -->
                <g class="mood-layer layer-cheer">
                    <path d="M 39 57 Q 46 47 53 57" fill="none" stroke="#0f172a" stroke-width="3.6" stroke-linecap="round"/>
                    <path d="M 67 57 Q 74 47 81 57" fill="none" stroke="#0f172a" stroke-width="3.6" stroke-linecap="round"/>
                </g>
                <!-- Kính râm Rich -->
                <g class="mood-layer layer-rich">
                    <path d="M 27 52 H 93" stroke="#0f172a" stroke-width="3"/>
                    <path d="M 33 50 H 56 L 54 62 Q 44 65 35 60 Z" fill="#0f172a" stroke="#fde047" stroke-width="1.8"/>
                    <path d="M 64 50 H 87 L 85 60 Q 76 65 66 62 Z" fill="#0f172a" stroke="#fde047" stroke-width="1.8"/>
                    <path d="M 56 53 H 64" stroke="#fde047" stroke-width="2"/>
                    <g clip-path="url(#shadesClip)">
                        <rect class="shades-gleam" x="30" y="46" width="12" height="22" transform="skewX(-24)" fill="#fef08a"/>
                    </g>
                </g>
                <!-- Mắt Sad -->
                <g class="mood-layer layer-sad">
                    <ellipse cx="46" cy="56" rx="5.5" ry="6.2" fill="#1e293b"/>
                    <ellipse cx="74" cy="56" rx="5.5" ry="6.2" fill="#1e293b"/>
                    <circle cx="48" cy="54" r="2.2" fill="#e0f2fe"/>
                    <circle cx="76" cy="54" r="2.2" fill="#e0f2fe"/>
                    <path d="M 39 48 L 51 45" stroke="#475569" stroke-width="2" stroke-linecap="round"/>
                    <path d="M 81 48 L 69 45" stroke="#475569" stroke-width="2" stroke-linecap="round"/>
                    <circle class="tear-drop" cx="42" cy="63" r="3" fill="#38bdf8"/>
                    <circle class="tear-drop t2" cx="78" cy="63" r="2.8" fill="#38bdf8"/>
                </g>

                <!-- Mũi & miệng -->
                <polygon points="57.5,61 62.5,61 60,64.5" fill="#fb7185"/>
                <g class="mood-layer layer-neutral">
                    <path d="M 54 67 Q 57 70 60 66 Q 63 70 66 67" fill="none" stroke="#334155" stroke-width="2" stroke-linecap="round"/>
                </g>
                <g class="mood-layer layer-cheer">
                    <path d="M 53 66 Q 60 75 67 66 Z" fill="#fb7185" stroke="#334155" stroke-width="1.6"/>
                </g>
                <g class="mood-layer layer-rich">
                    <path d="M 53 67 Q 60 73 68 65" fill="none" stroke="#0f172a" stroke-width="2.2" stroke-linecap="round"/>
                </g>
                <g class="mood-layer layer-sad">
                    <path d="M 54 71 Q 60 65 66 71" fill="none" stroke="#334155" stroke-width="2" stroke-linecap="round"/>
                </g>

                <!-- Ria mèo -->
                <g stroke="#94a3b8" stroke-width="1.4" stroke-linecap="round">
                    <line x1="25" y1="60" x2="36" y2="61"/>
                    <line x1="24" y1="65" x2="36" y2="64.5"/>
                    <line x1="84" y1="61" x2="95" y2="60"/>
                    <line x1="84" y1="64.5" x2="96" y2="65"/>
                </g>

                <!-- Tay giơ lên khi cổ vũ -->
                <g class="mood-layer layer-cheer">
                    <circle cx="29" cy="78" r="7" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.2"/>
                    <circle cx="91" cy="78" r="7" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.2"/>
                </g>
            </g>
        </svg>
    </div>

    <div class="cat-content">
        <div class="cat-header">
            <span class="cat-name">MÈO FIN</span>
            <span class="cat-badge" id="cat-badge">CỐ VẤN</span>
            <span class="cat-hint">Chạm Mèo Fin thử nha</span>
        </div>
        <div class="cat-msg" id="cat-msg"></div>
    </div>
</div>

<script>
(function () {
    const CFG = __CONFIG__;
    const card = document.getElementById("cat-card");
    const stage = document.getElementById("cat-stage");
    const badge = document.getElementById("cat-badge");
    const msgEl = document.getElementById("cat-msg");
    const svgEl = document.getElementById("fin-cat-svg");
    const lottieEl = document.getElementById("fin-cat-lottie");
    const riveCanvas = document.getElementById("fin-cat-rive");

    card.dataset.mood = CFG.mood;
    badge.textContent = CFG.badgeText;
    badge.style.color = CFG.badgeColor;
    badge.style.background = CFG.badgeBg;
    badge.style.border = `1px solid ${CFG.badgeColor}`;
    msgEl.innerHTML = CFG.messageHtml;

    // Chạm/click Mèo Fin -> nảy nhẹ + thả icon bay
    stage.addEventListener("click", (ev) => {
        stage.classList.remove("pet-pop");
        void stage.offsetWidth;
        stage.classList.add("pet-pop");

        const rect = stage.getBoundingClientRect();
        const symbols = CFG.mood === "npc_rich" ? ["$", "✦", "FC"] : (CFG.mood === "npc_sad" ? ["♥", "✦", "+1"] : ["♥", "✦", "▲"]);
        const color = CFG.badgeColor || "#22d3ee";
        for (let i = 0; i < 3; i++) {
            const p = document.createElement("span");
            p.className = "pet-fx";
            p.textContent = symbols[i % symbols.length];
            p.style.left = `${(ev.clientX - rect.left) + (i - 1) * 18}px`;
            p.style.top = `${Math.max(24, ev.clientY - rect.top)}px`;
            p.style.color = color;
            p.style.textShadow = `0 0 8px ${color}`;
            stage.appendChild(p);
            setTimeout(() => p.remove(), 860);
        }
    });

    function showSvgFallback() {
        riveCanvas.style.display = "none";
        lottieEl.style.display = "none";
        svgEl.style.display = "block";
    }

    function loadScript(src, onload, onerror) {
        const sc = document.createElement("script");
        sc.src = src;
        sc.async = true;
        sc.onload = onload;
        sc.onerror = onerror;
        document.head.appendChild(sc);
    }

    function b64ToBuf(b64) {
        const bin = atob(b64);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        return bytes.buffer;
    }

    // 1. Chế độ Rive (.riv)
    if (CFG.mode === "rive" && (CFG.riveB64 || CFG.riveUrl)) {
        loadScript(
            "https://unpkg.com/@rive-app/canvas",
            () => {
                if (!window.rive) { showSvgFallback(); return; }
                try {
                    svgEl.style.display = "none";
                    riveCanvas.style.display = "block";
                    const opts = {
                        canvas: riveCanvas,
                        autoplay: true,
                        layout: new window.rive.Layout({
                            fit: window.rive.Fit.Contain,
                            alignment: window.rive.Alignment.Center
                        }),
                        onLoadError: showSvgFallback
                    };
                    if (CFG.riveB64) opts.buffer = b64ToBuf(CFG.riveB64);
                    else opts.src = CFG.riveUrl;

                    if (CFG.riveStateMachine) opts.stateMachines = CFG.riveStateMachine;
                    else opts.animations = CFG.mood;

                    const r = new window.rive.Rive({
                        ...opts,
                        onLoad: () => {
                            try {
                                r.resizeDrawingSurfaceToCanvas();
                                if (CFG.riveStateMachine) {
                                    const inputs = r.stateMachineInputs(CFG.riveStateMachine) || [];
                                    const moodIn = inputs.find((it) => it.name === CFG.riveMoodInput);
                                    if (moodIn) moodIn.value = CFG.moodInt;
                                    const trig = inputs.find((it) => it.name === CFG.mood);
                                    if (trig && typeof trig.fire === "function") trig.fire();
                                }
                            } catch (e) {}
                        }
                    });
                } catch (e) {
                    showSvgFallback();
                }
            },
            showSvgFallback
        );
        return;
    }

    // 2. Chế độ Lottie (.json)
    if (CFG.mode === "lottie" && (CFG.lottieData || CFG.lottieUrl)) {
        loadScript(
            "https://cdn.jsdelivr.net/npm/lottie-web/build/player/lottie.min.js",
            () => {
                if (!window.lottie) { showSvgFallback(); return; }
                try {
                    svgEl.style.display = "none";
                    lottieEl.style.display = "block";
                    const opts = {
                        container: lottieEl,
                        renderer: "svg",
                        loop: true,
                        autoplay: true
                    };
                    if (CFG.lottieData) opts.animationData = CFG.lottieData;
                    else opts.path = CFG.lottieUrl;

                    const anim = window.lottie.loadAnimation(opts);
                    anim.addEventListener("data_failed", showSvgFallback);
                } catch (e) {
                    showSvgFallback();
                }
            },
            showSvgFallback
        );
    }
})();
</script>
</body>
</html>
"""


def _read_local_json(src):
    if not src or src.startswith(("http://", "https://")):
        return None
    p = Path(src)
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return None


def _read_local_b64(src):
    if not src or src.startswith(("http://", "https://")):
        return None
    p = Path(src)
    if p.is_file():
        return base64.b64encode(p.read_bytes()).decode("ascii")
    return None


def render_fin_cat(
    mood="neutral",
    message="",
    engine="auto",
    height=158,
    lottie_sources=None,
    rive_src=None,
    rive_state_machine="CatState",
    rive_mood_input="mood",
):
    """Hiển thị Mèo Fin động (hỗ trợ Rive .riv, Lottie .json, hoặc Cyber-Cat SVG có sẵn).

    - lottie_sources: dict theo tâm trạng, ví dụ:
        {"npc_cheer": "assets/cat/cheer.json", "npc_rich": "assets/cat/rich.json", "npc_sad": "assets/cat/sad.json"}
    - rive_src: đường dẫn file .riv local (vd "assets/cat/fin_cat.riv") hoặc URL https://...
    """
    norm_mood = MOOD_ALIASES.get(str(mood or "neutral").strip().lower(), "neutral")
    badge_text, badge_color, badge_bg = MOOD_BADGES[norm_mood]

    cfg = {
        "mood": norm_mood,
        "moodInt": MOOD_INT_MAP[norm_mood],
        "badgeText": badge_text,
        "badgeColor": badge_color,
        "badgeBg": badge_bg,
        "messageHtml": str(message or ""),
        "mode": "svg",
        "riveUrl": "",
        "riveB64": "",
        "riveStateMachine": rive_state_machine,
        "riveMoodInput": rive_mood_input,
        "lottieUrl": "",
        "lottieData": None,
    }

    # Ưu tiên Rive nếu có
    if engine in ("auto", "rive") and rive_src:
        if str(rive_src).startswith(("http://", "https://")):
            cfg["mode"] = "rive"
            cfg["riveUrl"] = str(rive_src)
        else:
            b64 = _read_local_b64(str(rive_src))
            if b64:
                cfg["mode"] = "rive"
                cfg["riveB64"] = b64

    # Nếu chưa dùng Rive thì thử Lottie
    if cfg["mode"] == "svg" and engine in ("auto", "lottie") and isinstance(lottie_sources, dict):
        src = lottie_sources.get(norm_mood) or lottie_sources.get("neutral")
        if src:
            src = str(src)
            if src.startswith(("http://", "https://")):
                cfg["mode"] = "lottie"
                cfg["lottieUrl"] = src
            else:
                data = _read_local_json(src)
                if data is not None:
                    cfg["mode"] = "lottie"
                    cfg["lottieData"] = data

    payload = json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")
    html_code = CAT_CARD_HTML.replace("__CONFIG__", payload)
    components.html(html_code, height=height, scrolling=False)
