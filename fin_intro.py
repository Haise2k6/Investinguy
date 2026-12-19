import streamlit.components.v1 as components

ANIME_INTRO_HTML = r"""
<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:ital,wght@0,700;1,700&family=JetBrains+Mono:wght@700;800&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
    user-select: none;
}
html, body {
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #06091e;
    font-family: 'Chakra Petch', system-ui, sans-serif;
}
#intro-root {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    background: radial-gradient(circle at 75% 24%, #1e1b5e 0%, #101238 42%, #050716 100%);
    transition: opacity 0.35s ease, transform 0.38s cubic-bezier(0.7, 0, 0.9, 0.4);
}
#intro-root.warp-out {
    opacity: 0;
    transform: scale(1.26);
    filter: brightness(2.2) saturate(1.4);
    pointer-events: none;
}
#fx-canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
    z-index: 2;
    cursor: pointer;
}
.halftone-overlay {
    position: absolute;
    inset: 0;
    z-index: 3;
    pointer-events: none;
    background-image:
        radial-gradient(rgba(103, 232, 249, 0.08) 1px, transparent 1px),
        linear-gradient(180deg, rgba(0, 0, 0, 0.25) 0%, transparent 18%, transparent 80%, rgba(4, 6, 20, 0.55) 100%);
    background-size: 22px 22px, 100% 100%;
}
.cutin-layer {
    position: absolute;
    inset: 0;
    z-index: 18;
    pointer-events: none;
    overflow: hidden;
}
.cutin-bar {
    position: absolute;
    left: -130%;
    width: 160%;
    padding: 12px 0;
    text-align: center;
    font-family: 'Chakra Petch', sans-serif;
    font-style: italic;
    font-weight: 700;
    font-size: clamp(22px, 4.2vw, 48px);
    letter-spacing: 6px;
    color: #ffffff;
    text-transform: uppercase;
    box-shadow: 0 0 38px rgba(34, 211, 238, 0.75);
    opacity: 0;
}
.cutin-bar.c1 {
    top: 32%;
    background: linear-gradient(90deg, transparent 0%, #0284c7 20%, #22d3ee 50%, #f472b6 80%, transparent 100%);
    border-top: 3px solid #ecfeff;
    border-bottom: 3px solid #fde047;
    transform: rotate(-7deg);
}
.cutin-bar.c2 {
    top: 56%;
    background: linear-gradient(90deg, transparent 0%, #9d174d 20%, #ec4899 52%, #fbbf24 84%, transparent 100%);
    border-top: 3px solid #fef08a;
    border-bottom: 3px solid #a5f3fc;
    transform: rotate(6deg);
}
.cutin-bar.fire-l {
    animation: cutinShootL 0.85s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
.cutin-bar.fire-r {
    animation: cutinShootR 0.85s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
@keyframes cutinShootL {
    0% { left: -140%; opacity: 0; }
    20% { opacity: 1; }
    50% { left: -30%; opacity: 1; }
    100% { left: 110%; opacity: 0; }
}
@keyframes cutinShootR {
    0% { left: 120%; opacity: 0; }
    20% { opacity: 1; }
    50% { left: -30%; opacity: 1; }
    100% { left: -150%; opacity: 0; }
}
#impact-flash {
    position: absolute;
    inset: 0;
    z-index: 25;
    pointer-events: none;
    opacity: 0;
    background: #ecfeff;
}
#slash-beam {
    position: absolute;
    left: -10%;
    top: 50%;
    width: 120%;
    height: 8px;
    z-index: 26;
    pointer-events: none;
    opacity: 0;
    transform: translateY(-50%) rotate(-9deg) scaleX(0);
    background: linear-gradient(90deg, transparent, #22d3ee, #ffffff, #f472b6, transparent);
    box-shadow: 0 0 28px 10px rgba(103, 232, 249, 0.9), 0 0 50px 14px rgba(244, 114, 182, 0.7);
}
#slash-beam.slice {
    animation: slashStrike 0.42s cubic-bezier(0.15, 0.9, 0.2, 1) forwards;
}
@keyframes slashStrike {
    0% { opacity: 1; transform: translateY(-50%) rotate(-9deg) scaleX(0.05) scaleY(3.2); }
    45% { opacity: 1; transform: translateY(-50%) rotate(-9deg) scaleX(1.05) scaleY(1.4); }
    100% { opacity: 0; transform: translateY(-50%) rotate(-9deg) scaleX(1.2) scaleY(0.1); }
}
.title-stage {
    position: absolute;
    inset: 0;
    z-index: 15;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    pointer-events: none;
    padding: 0 16px;
}
.title-kicker {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 5px 18px;
    margin-bottom: 10px;
    border-radius: 999px;
    background: rgba(9, 14, 42, 0.76);
    border: 1.5px solid rgba(103, 232, 249, 0.72);
    box-shadow: 0 0 20px rgba(34, 211, 238, 0.38);
    font-family: 'JetBrains Mono', monospace;
    font-size: clamp(10px, 1.45vw, 13.5px);
    font-weight: 800;
    letter-spacing: 3.4px;
    color: #e0f2fe;
    text-transform: uppercase;
    opacity: 0;
    transform: translateY(-28px) skewX(-10deg) scale(0.85);
    transition: all 0.45s cubic-bezier(0.2, 1.35, 0.35, 1);
}
.title-subtag {
    display: inline-block;
    padding: 3px 16px;
    margin-bottom: 8px;
    background: linear-gradient(90deg, rgba(14, 165, 233, 0.85), rgba(219, 39, 119, 0.85));
    border: 1px solid #fef08a;
    border-radius: 4px;
    box-shadow: 0 0 18px rgba(244, 114, 182, 0.55);
    font-family: 'JetBrains Mono', monospace;
    font-size: clamp(10px, 1.35vw, 13px);
    font-weight: 800;
    letter-spacing: 3px;
    color: #ffffff;
    transform: skewX(-14deg) scale(0.5);
    opacity: 0;
    transition: all 0.4s cubic-bezier(0.2, 1.5, 0.35, 1);
}
.title-main-wrap {
    position: relative;
    display: inline-block;
    opacity: 0;
    transform: scale(3.4) skewX(-14deg) rotate(-5deg);
    filter: blur(8px);
}
.title-main-wrap.slam {
    opacity: 1;
    filter: blur(0);
    animation: titleSlamIn 0.52s cubic-bezier(0.16, 1.32, 0.32, 1) forwards, titleFloat 3.0s ease-in-out 0.55s infinite;
}
@keyframes titleSlamIn {
    0% { transform: scale(3.4) skewX(-16deg) rotate(-6deg); opacity: 0; }
    55% { transform: scale(0.90) skewX(-6deg) rotate(1.5deg); opacity: 1; }
    78% { transform: scale(1.06) skewX(-9deg) rotate(-1deg); opacity: 1; }
    100% { transform: scale(1) skewX(-8deg) rotate(0deg); opacity: 1; }
}
@keyframes titleFloat {
    0%, 100% { transform: translateY(0px) skewX(-8deg) rotate(0deg); }
    50% { transform: translateY(-9px) skewX(-6.5deg) rotate(0.8deg); }
}
.title-main {
    position: relative;
    font-size: clamp(38px, 8.8vw, 118px);
    font-weight: 700;
    font-style: italic;
    letter-spacing: clamp(2px, 0.65vw, 9px);
    line-height: 1.0;
    white-space: nowrap;
    padding: 0 10px;
    text-shadow:
        0 6px 0 #091233,
        0 10px 26px rgba(34, 211, 238, 0.55),
        0 0 42px rgba(236, 72, 153, 0.38);
}
.t-fin {
    color: #ecfeff;
    text-shadow:
        0 5px 0 #073357,
        0 0 24px #22d3ee,
        0 0 54px rgba(56, 189, 248, 0.85);
}
.t-year {
    color: #fdf2f8;
    background: linear-gradient(180deg, #fef08a 0%, #f472b6 50%, #c026d3 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 5px 0 #4a0b48) drop-shadow(0 0 26px rgba(244, 114, 182, 0.92));
}
.title-glitch-r, .title-glitch-c {
    position: absolute;
    inset: 0;
    font-size: clamp(38px, 8.8vw, 118px);
    font-weight: 700;
    font-style: italic;
    letter-spacing: clamp(2px, 0.65vw, 9px);
    line-height: 1.0;
    white-space: nowrap;
    padding: 0 10px;
    opacity: 0;
    pointer-events: none;
}
.title-glitch-r { color: #ff2a85; mix-blend-mode: screen; }
.title-glitch-c { color: #00f5ff; mix-blend-mode: screen; }
.title-main-wrap.glitch .title-glitch-r {
    animation: glitchR 0.28s steps(2, end) 2;
}
.title-main-wrap.glitch .title-glitch-c {
    animation: glitchC 0.28s steps(2, end) 2;
}
@keyframes glitchR {
    0% { opacity: 0.9; transform: translate(-11px, -3px); clip-path: inset(12% 0 52% 0); }
    50% { opacity: 0.85; transform: translate(9px, 4px); clip-path: inset(58% 0 14% 0); }
    100% { opacity: 0; transform: translate(0, 0); }
}
@keyframes glitchC {
    0% { opacity: 0.9; transform: translate(11px, 3px); clip-path: inset(34% 0 28% 0); }
    50% { opacity: 0.85; transform: translate(-9px, -3px); clip-path: inset(8% 0 64% 0); }
    100% { opacity: 0; transform: translate(0, 0); }
}
.title-stage.revealed .title-kicker {
    opacity: 1;
    transform: translateY(0) skewX(-10deg) scale(1);
}
.title-stage.revealed .title-subtag {
    opacity: 1;
    transform: skewX(-14deg) scale(1);
    transition-delay: 0.08s;
}
.title-burst-badge {
    margin-top: 14px;
    padding: 4px 16px;
    border-radius: 999px;
    background: rgba(15, 23, 58, 0.72);
    border: 1px solid rgba(253, 224, 71, 0.68);
    color: #fef08a;
    font-family: 'JetBrains Mono', monospace;
    font-size: clamp(9.5px, 1.25vw, 12px);
    font-weight: 800;
    letter-spacing: 2.2px;
    opacity: 0;
    transform: translateY(18px);
    transition: all 0.5s ease 0.25s;
}
.title-stage.revealed .title-burst-badge {
    opacity: 1;
    transform: translateY(0);
}
.hud-top-left {
    position: absolute;
    top: 20px;
    left: 24px;
    z-index: 40;
    pointer-events: none;
    padding-left: 12px;
    border-left: 3px solid #22d3ee;
    text-shadow: 0 0 12px rgba(34, 211, 238, 0.7);
    font-family: 'JetBrains Mono', monospace;
    font-size: clamp(9.5px, 1.2vw, 11.5px);
    line-height: 1.55;
    letter-spacing: 1.8px;
    color: #cffafe;
}
.hud-top-left .hl {
    color: #fde047;
    font-weight: 800;
}
.hud-top-left .blink {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #84cc16;
    box-shadow: 0 0 10px #a3e635;
    margin-right: 6px;
    animation: dotBlink 1s infinite alternate;
}
@keyframes dotBlink {
    0% { opacity: 0.3; }
    100% { opacity: 1; }
}
.hud-top-right {
    position: absolute;
    top: 18px;
    right: 22px;
    z-index: 40;
    display: flex;
    align-items: center;
    gap: 10px;
}
.hud-btn {
    cursor: pointer;
    appearance: none;
    border: 1.5px solid rgba(165, 243, 252, 0.75);
    background: rgba(10, 14, 42, 0.72);
    backdrop-filter: blur(8px);
    color: #ecfeff;
    padding: 8px 16px;
    border-radius: 999px;
    font-family: 'Chakra Petch', sans-serif;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    box-shadow: 0 0 16px rgba(34, 211, 238, 0.25);
    transition: transform 0.16s ease, background 0.18s ease, box-shadow 0.18s ease;
}
.hud-btn:hover {
    transform: scale(1.06);
    background: rgba(14, 165, 233, 0.42);
    box-shadow: 0 0 24px rgba(34, 211, 238, 0.65);
}
.hud-btn.sfx-btn {
    padding: 8px 13px;
    border-color: rgba(244, 114, 182, 0.68);
    color: #fbcfe8;
}
.hud-btn.sfx-btn.on {
    background: rgba(219, 39, 119, 0.42);
    border-color: #fde047;
    color: #fef08a;
    box-shadow: 0 0 20px rgba(244, 114, 182, 0.62);
}
.hud-bottom {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 22px;
    z-index: 40;
    pointer-events: none;
    text-align: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: clamp(9.5px, 1.2vw, 12px);
    font-weight: 700;
    letter-spacing: 3.4px;
    color: rgba(224, 242, 254, 0.88);
    text-shadow: 0 0 12px rgba(34, 211, 238, 0.65);
}
.progress-track {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 4px;
    z-index: 42;
    background: rgba(255, 255, 255, 0.12);
}
#progress-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #22d3ee 0%, #a855f7 48%, #f472b6 76%, #fde047 100%);
    box-shadow: 0 0 14px #22d3ee;
}
@media (max-width: 640px) {
    .hud-top-left { top: 14px; left: 12px; font-size: 9px; }
    .hud-top-right { top: 14px; right: 12px; gap: 6px; }
    .hud-btn { padding: 6px 12px; font-size: 10.5px; }
    .title-kicker { letter-spacing: 1.8px; padding: 4px 12px; }
    .hud-bottom { letter-spacing: 1.8px; bottom: 16px; }
}
</style>
</head>
<body>
<div id="intro-root">
    <canvas id="fx-canvas"></canvas>
    <div class="halftone-overlay"></div>

    <div class="cutin-layer">
        <div id="cutin-1" class="cutin-bar c1">⚡ SYSTEM OVERDRIVE // 2077 ⚡</div>
        <div id="cutin-2" class="cutin-bar c2">★ FIN-EX / CENTRAL ★</div>
    </div>

    <div id="impact-flash"></div>
    <div id="slash-beam"></div>

    <div id="title-stage" class="title-stage">
        <div class="title-kicker">A NEW FINANCIAL WORLD IS RISING</div>
        <div class="title-subtag">FIN-EX / CENTRAL</div>
        <div id="title-wrap" class="title-main-wrap">
            <div class="title-main"><span class="t-fin">FIN-CITY</span> <span class="t-year">2077</span></div>
            <div class="title-glitch-r">FIN-CITY 2077</div>
            <div class="title-glitch-c">FIN-CITY 2077</div>
        </div>
        <div class="title-burst-badge">CHẠM MÀN HÌNH ĐỂ PHÁ ĐẢO HIỆU ỨNG ★</div>
    </div>

    <div class="hud-top-left">
        <div><span class="hl">YEAR 2077</span></div>
        <div>FINANCIAL DISTRICT</div>
        <div><span class="blink"></span>GLOBAL MARKET NETWORK // ONLINE</div>
    </div>

    <div class="hud-top-right">
        <button id="sfx-btn" class="hud-btn sfx-btn" type="button">🔇 SFX</button>
        <button id="skip-btn" class="hud-btn" type="button">BỎ QUA INTRO →</button>
    </div>

    <div class="hud-bottom">YOUR CITY &bull; YOUR CAPITAL &bull; YOUR RULES</div>
    <div class="progress-track"><div id="progress-fill"></div></div>
</div>

<script>
(function () {
    const DURATION = __DURATION__;

    // Phóng full-screen iframe đè lên trên cùng trong lúc chiếu intro
    try {
        if (window.frameElement) {
            window.frameElement.style.cssText =
                "position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; z-index: 999999; pointer-events: auto; border: none; background: transparent;";
        }
    } catch (e) {}

    const root = document.getElementById("intro-root");
    const canvas = document.getElementById("fx-canvas");
    const ctx = canvas.getContext("2d");
    const progressFill = document.getElementById("progress-fill");
    const titleStage = document.getElementById("title-stage");
    const titleWrap = document.getElementById("title-wrap");
    const cutin1 = document.getElementById("cutin-1");
    const cutin2 = document.getElementById("cutin-2");
    const impactFlash = document.getElementById("impact-flash");
    const slashBeam = document.getElementById("slash-beam");
    const skipBtn = document.getElementById("skip-btn");
    const sfxBtn = document.getElementById("sfx-btn");

// --- ANIME OPENING AUDIO ENGINE (132 BPM synth + riser + drop) ---
    let audioCtx = null;
    let sfxOn = true; // Mặc định bật; tự phát ngay khi chạm màn hình hoặc nếu trình duyệt cho phép
    let introBeatTimer = null;
    let introStep = 0;
    let introAudioStopped = false;
    const INTRO_NOTES = [220, 261.63, 329.63, 440, 392, 329.63, 293.66, 329.63];

    function ensureAudio() {
        if (!audioCtx) {
            const AC = window.AudioContext || window.webkitAudioContext;
            if (AC) audioCtx = new AC();
        }
        if (audioCtx && audioCtx.state === "suspended") {
            audioCtx.resume().catch(() => {});
        }
    }
    function startIntroBeat() {
        if (introBeatTimer || introAudioStopped || !sfxOn) return;
        ensureAudio();
        if (!audioCtx) return;
        const stepMs = 60000 / 132 / 2; // 8th notes dồn dập
        introBeatTimer = setInterval(() => {
            if (introAudioStopped || !sfxOn || !audioCtx || audioCtx.state !== "running") return;
            const now = audioCtx.currentTime;
            // Bass kick dồn nhịp
            if (introStep % 2 === 0) {
                const k = audioCtx.createOscillator();
                const kg = audioCtx.createGain();
                k.type = "sine";
                k.frequency.setValueAtTime(160, now);
                k.frequency.exponentialRampToValueAtTime(38, now + 0.12);
                kg.gain.setValueAtTime(0.20, now);
                kg.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
                k.connect(kg); kg.connect(audioCtx.destination);
                k.start(now); k.stop(now + 0.15);
            }
            // Lead synth anime
            const f = INTRO_NOTES[introStep % INTRO_NOTES.length];
            const osc = audioCtx.createOscillator();
            const flt = audioCtx.createBiquadFilter();
            const g = audioCtx.createGain();
            osc.type = "sawtooth";
            osc.frequency.setValueAtTime(f * (introStep >= 16 ? 2 : 1), now);
            flt.type = "lowpass";
            flt.frequency.value = 1800;
            g.gain.setValueAtTime(0.055, now);
            g.gain.exponentialRampToValueAtTime(0.001, now + stepMs / 1000 * 1.4);
            osc.connect(flt); flt.connect(g); g.connect(audioCtx.destination);
            osc.start(now); osc.stop(now + stepMs / 1000 * 1.5);
            introStep++;
        }, stepMs);
    }
    function stopIntroAudio() {
        introAudioStopped = true;
        if (introBeatTimer) {
            clearInterval(introBeatTimer);
            introBeatTimer = null;
        }
    }
    function playWhoosh(freqStart, freqEnd, dur) {
        if (!sfxOn || !audioCtx || audioCtx.state !== "running") return;
        try {
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = "sawtooth";
            osc.frequency.setValueAtTime(freqStart, audioCtx.currentTime);
            osc.frequency.exponentialRampToValueAtTime(freqEnd, audioCtx.currentTime + dur);
            gain.gain.setValueAtTime(0.08, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
            osc.connect(gain); gain.connect(audioCtx.destination);
            osc.start(); osc.stop(audioCtx.currentTime + dur);
        } catch (e) {}
    }
    function playBoom() {
        if (!sfxOn || !audioCtx || audioCtx.state !== "running") return;
        try {
            const now = audioCtx.currentTime;
            // Sub drop + hợp âm bùng nổ kiểu anime title slam
            [180, 220, 329.63, 440].forEach((hz, i) => {
                const osc = audioCtx.createOscillator();
                const gain = audioCtx.createGain();
                osc.type = i === 0 ? "triangle" : "sawtooth";
                osc.frequency.setValueAtTime(hz, now);
                osc.frequency.exponentialRampToValueAtTime(i === 0 ? 28 : hz * 0.98, now + (i === 0 ? 0.55 : 0.65));
                gain.gain.setValueAtTime(i === 0 ? 0.30 : 0.045, now);
                gain.gain.exponentialRampToValueAtTime(0.001, now + 0.70);
                osc.connect(gain); gain.connect(audioCtx.destination);
                osc.start(now); osc.stop(now + 0.72);
            });
        } catch (e) {}
    }
    function playPing(freq) {
        if (!sfxOn || !audioCtx || audioCtx.state !== "running") return;
        try {
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = "sine";
            osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
            osc.frequency.exponentialRampToValueAtTime(freq * 1.5, audioCtx.currentTime + 0.14);
            gain.gain.setValueAtTime(0.09, audioCtx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.16);
            osc.connect(gain); gain.connect(audioCtx.destination);
            osc.start(); osc.stop(audioCtx.currentTime + 0.18);
        } catch (e) {}
    }
    sfxBtn.textContent = "🔊 SFX";
    sfxBtn.classList.add("on");
    sfxBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        sfxOn = !sfxOn;
        sfxBtn.textContent = sfxOn ? "🔊 SFX" : "🔇 SFX";
        sfxBtn.classList.toggle("on", sfxOn);
        if (sfxOn) {
            ensureAudio();
            startIntroBeat();
            playPing(660);
        } else if (introBeatTimer) {
            clearInterval(introBeatTimer);
            introBeatTimer = null;
        }
    });
    // Tự bật nhạc ngay cú chạm đầu tiên ở bất kỳ đâu trên màn hình intro
    root.addEventListener("pointerdown", () => {
        if (sfxOn) { ensureAudio(); startIntroBeat(); }
    }, { once: true });
    // Thử chạy luôn nếu trình duyệt cho phép
    ensureAudio();
    startIntroBeat();

    // --- KÍCH THƯỚC CANVAS ---
    let W = window.innerWidth;
    let H = window.innerHeight;
    let DPR = Math.min(window.devicePixelRatio || 1, 2);
    function roundRectPath(x, y, w, h, r) {
        const rr = Math.min(r, w / 2, h / 2);
        ctx.beginPath();
        ctx.moveTo(x + rr, y);
        ctx.lineTo(x + w - rr, y);
        ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
        ctx.lineTo(x + w, y + h - rr);
        ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
        ctx.lineTo(x + rr, y + h);
        ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
        ctx.lineTo(x, y + rr);
        ctx.quadraticCurveTo(x, y, x + rr, y);
        ctx.closePath();
    }

    const stars = [];
    const speedLines = [];
    const buildings = [];
    const cars = [];
    const coins = [];
    const candles = [];
    const sparks = [];
    const rings = [];
    const popups = [];
    const meteors = [];

    const PALETTE = ["#22d3ee", "#f472b6", "#fde047", "#a855f7", "#34d399", "#fb923c"];
    const SYMBOLS = ["₿", "₫", "▲", "⚡", "★", "+$", "↗"];
    const ONOMATOPOEIA = ["ZOOM!", "BÙM!", "ẢO MA!", "STONKS ↗", "ドドド", "OVERDRIVE!", "MEOW!", "MAX SPEED!"];

    function initScene() {
        stars.length = 0;
        for (let i = 0; i < 95; i++) {
            const ang = Math.random() * Math.PI * 2;
            const dist = 0.05 + Math.random() * 0.95;
            stars.push({
                ang,
                dist,
                spd: 0.4 + Math.random() * 1.4,
                size: 1 + Math.random() * 2.4,
                col: PALETTE[i % 4]
            });
        }

        speedLines.length = 0;
        for (let i = 0; i < 56; i++) {
            speedLines.push({
                ang: (i / 56) * Math.PI * 2 + Math.random() * 0.08,
                len: 0.14 + Math.random() * 0.34,
                off: Math.random(),
                spd: 1.4 + Math.random() * 2.2,
                w: 1 + Math.random() * 3.2,
                col: i % 3 === 0 ? "#22d3ee" : (i % 3 === 1 ? "#f472b6" : "#ffffff")
            });
        }

        buildings.length = 0;
        const bCount = Math.max(11, Math.floor(W / 92));
        for (let i = 0; i < bCount; i++) {
            const layer = i % 3;
            const bw = (layer === 0 ? 64 : layer === 1 ? 84 : 106) + Math.random() * 52;
            const bh = (layer === 0 ? 0.44 : layer === 1 ? 0.34 : 0.24) * H + Math.random() * (H * 0.20);
            buildings.push({
                x: (i / bCount) * (W + 140) - 70,
                w: bw,
                h: bh,
                layer,
                col: PALETTE[i % 4],
                phase: Math.random() * Math.PI * 2,
                delay: Math.random() * 0.14,
                spire: Math.random() > 0.45,
                cols: Math.max(3, Math.floor(bw / 16)),
                rows: Math.max(5, Math.floor(bh / 19))
            });
        }
        buildings.sort((a, b) => a.layer - b.layer);

        cars.length = 0;
        const carCount = W < 680 ? 8 : 14;
        for (let i = 0; i < carCount; i++) {
            const dir = i % 2 === 0 ? 1 : -1;
            cars.push({
                x: Math.random() * W,
                baseY: H * (0.14 + Math.random() * 0.68),
                vx: dir * (280 + Math.random() * 520),
                amp: 14 + Math.random() * 44,
                freq: 2.2 + Math.random() * 4.0,
                phase: Math.random() * Math.PI * 2,
                scale: 0.45 + Math.random() * 0.85,
                col1: i % 2 === 0 ? "#22d3ee" : "#f472b6",
                col2: i % 2 === 0 ? "#f472b6" : "#fde047",
                trail: []
            });
        }

        meteors.length = 0;
        for (let i = 0; i < 6; i++) {
            meteors.push({
                x: Math.random() * W * 1.2,
                y: -Math.random() * H * 0.5,
                vx: -480 - Math.random() * 420,
                vy: 220 + Math.random() * 240,
                len: 90 + Math.random() * 140,
                col: i % 2 === 0 ? "#a5f3fc" : "#fbcfe8"
            });
        }

        coins.length = 0;
        candles.length = 0;
    }

    function resize() {
        W = window.innerWidth;
        H = window.innerHeight;
        DPR = Math.min(window.devicePixelRatio || 1, 2);
        canvas.width = Math.floor(W * DPR);
        canvas.height = Math.floor(H * DPR);
        ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
        initScene();
    }
    window.addEventListener("resize", resize);
    resize();

    // --- MÈO FIN NINJA BAY NHẢY ---
    const cat = {
        x: -80,
        y: H * 0.55,
        vx: 440,
        vy: -560,
        rot: 0,
        spin: 8,
        scarf: [],
        ghosts: [],
        jumpTimer: 0
    };

    function spawnBurst(x, y, count, col) {
        for (let i = 0; i < count; i++) {
            const ang = Math.random() * Math.PI * 2;
            const spd = 90 + Math.random() * 340;
            sparks.push({
                x, y,
                vx: Math.cos(ang) * spd,
                vy: Math.sin(ang) * spd - 60,
                life: 0.45 + Math.random() * 0.45,
                maxLife: 0.9,
                size: 2.5 + Math.random() * 4.5,
                col: col || PALETTE[i % PALETTE.length]
            });
        }
        rings.push({ x, y, r: 10, maxR: 90 + Math.random() * 90, life: 0.55, col: col || "#22d3ee" });
    }

    function spawnCoinStorm(x, y, count) {
        for (let i = 0; i < count; i++) {
            const ang = -Math.PI * (0.1 + Math.random() * 0.8);
            const spd = 190 + Math.random() * 430;
            coins.push({
                x, y,
                vx: Math.cos(ang) * spd + (Math.random() - 0.5) * 180,
                vy: Math.sin(ang) * spd,
                rot: Math.random() * Math.PI * 2,
                vRot: (Math.random() - 0.5) * 14,
                size: 13 + Math.random() * 14,
                sym: SYMBOLS[i % SYMBOLS.length],
                col: PALETTE[i % PALETTE.length],
                life: 2.8 + Math.random() * 1.4
            });
        }
    }

    function spawnCandleStorm(count) {
        for (let i = 0; i < count; i++) {
            const bull = Math.random() > 0.3;
            candles.push({
                x: Math.random() * W,
                y: H + Math.random() * 120,
                vx: (Math.random() - 0.5) * 120,
                vy: -260 - Math.random() * 380,
                h: 24 + Math.random() * 44,
                w: 9 + Math.random() * 8,
                rot: (Math.random() - 0.5) * 1.2,
                vRot: (Math.random() - 0.5) * 5,
                col: bull ? "#34d399" : "#f43f5e",
                life: 3.0 + Math.random()
            });
        }
    }

    function spawnPopup(x, y, text, col) {
        popups.push({
            x: Math.max(90, Math.min(W - 90, x)),
            y: Math.max(80, Math.min(H - 90, y)),
            text: text || ONOMATOPOEIA[Math.floor(Math.random() * ONOMATOPOEIA.length)],
            col: col || PALETTE[Math.floor(Math.random() * 4)],
            rot: (Math.random() - 0.5) * 0.42,
            life: 0.95,
            maxLife: 0.95
        });
    }

    // Chạm/click nổ hiệu ứng ảo ma
    canvas.addEventListener("pointerdown", (ev) => {
        ensureAudio();
        const rect = canvas.getBoundingClientRect();
        const mx = ev.clientX - rect.left;
        const my = ev.clientY - rect.top;
        spawnBurst(mx, my, 20);
        spawnCoinStorm(mx, my, 8);
        spawnPopup(mx, my - 24);
        shakeMag = Math.max(shakeMag, 10);
        playPing(520 + Math.random() * 360);
    });

    // --- VẼ TỪNG LỚP ---
    function drawMoon(t, p) {
        const mx = W * 0.78;
        const my = H * 0.24 + Math.sin(t * 1.4) * 14;
        const rad = Math.min(W, H) * 0.145 * (1 + Math.sin(t * 3.2) * 0.03);

        // Hào quang lớn
        const halo = ctx.createRadialGradient(mx, my, rad * 0.5, mx, my, rad * 2.5);
        halo.addColorStop(0, "rgba(103, 232, 249, 0.55)");
        halo.addColorStop(0.45, "rgba(168, 85, 247, 0.24)");
        halo.addColorStop(1, "rgba(0, 0, 0, 0)");
        ctx.fillStyle = halo;
        ctx.beginPath();
        ctx.arc(mx, my, rad * 2.5, 0, Math.PI * 2);
        ctx.fill();

        // Quả cầu hành tinh cyan
        const grad = ctx.createRadialGradient(mx - rad * 0.35, my - rad * 0.3, rad * 0.1, mx, my, rad);
        grad.addColorStop(0, "#ecfeff");
        grad.addColorStop(0.32, "#67e8f9");
        grad.addColorStop(0.75, "#0284c7");
        grad.addColorStop(1, "#1e1b4b");
        ctx.save();
        ctx.beginPath();
        ctx.arc(mx, my, rad, 0, Math.PI * 2);
        ctx.fillStyle = grad;
        ctx.fill();
        ctx.clip();

        // Dải sóng năng lượng trôi trên bề mặt hành tinh
        ctx.strokeStyle = "rgba(255, 255, 255, 0.22)";
        ctx.lineWidth = 3;
        for (let i = -2; i <= 2; i++) {
            const yy = my + i * (rad * 0.28) + ((t * 28) % (rad * 0.28));
            ctx.beginPath();
            ctx.ellipse(mx, yy, rad * 1.1, rad * 0.14, -0.22, 0, Math.PI * 2);
            ctx.stroke();
        }
        ctx.restore();

        // 2 vòng quỹ đạo neon 3D quay ngược chiều
        ctx.save();
        ctx.translate(mx, my);
        ctx.rotate(-0.34 + Math.sin(t * 1.1) * 0.08);
        ctx.strokeStyle = "#a5f3fc";
        ctx.lineWidth = 3;
        ctx.shadowColor = "#22d3ee";
        ctx.shadowBlur = 18;
        ctx.beginPath();
        ctx.ellipse(0, 0, rad * 1.48, rad * 0.34, 0, 0, Math.PI * 2);
        ctx.stroke();
        const a1 = t * 2.8;
        ctx.fillStyle = "#ffffff";
        ctx.beginPath();
        ctx.arc(Math.cos(a1) * rad * 1.48, Math.sin(a1) * rad * 0.34, 6.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();

        ctx.save();
        ctx.translate(mx, my);
        ctx.rotate(0.45 + Math.cos(t * 0.9) * 0.08);
        ctx.strokeStyle = "#f472b6";
        ctx.lineWidth = 2.2;
        ctx.shadowColor = "#ec4899";
        ctx.shadowBlur = 15;
        ctx.setLineDash([12, 10]);
        ctx.lineDashOffset = -t * 70;
        ctx.beginPath();
        ctx.ellipse(0, 0, rad * 1.72, rad * 0.42, 0, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
    }

    function drawSpeedLines(t, intensity) {
        const cx = W * 0.5;
        const cy = H * 0.5;
        const maxR = Math.hypot(W, H) * 0.65;
        ctx.save();
        for (const l of speedLines) {
            const prog = (l.off + t * l.spd * (0.6 + intensity * 1.4)) % 1;
            const r1 = maxR * (0.14 + prog * 0.78);
            const r2 = r1 + maxR * l.len * (0.4 + intensity * 0.9);
            ctx.strokeStyle = l.col;
            ctx.globalAlpha = (1 - prog) * (0.28 + intensity * 0.55);
            ctx.lineWidth = l.w * (0.7 + intensity * 0.9);
            ctx.beginPath();
            ctx.moveTo(cx + Math.cos(l.ang) * r1, cy + Math.sin(l.ang) * r1);
            ctx.lineTo(cx + Math.cos(l.ang) * r2, cy + Math.sin(l.ang) * r2);
            ctx.stroke();
        }
        ctx.restore();
    }

    function drawBuildings(t, p) {
        const groundY = H - 36;
        // Lưới phối cảnh cyber ở đáy đường
        const gGrad = ctx.createLinearGradient(0, groundY - 40, 0, H);
        gGrad.addColorStop(0, "rgba(34, 211, 238, 0.0)");
        gGrad.addColorStop(1, "rgba(192, 38, 211, 0.36)");
        ctx.fillStyle = gGrad;
        ctx.fillRect(0, groundY - 40, W, 80);

        for (const b of buildings) {
            const riseT = Math.max(0, Math.min(1, (p - b.delay) / 0.24));
            // Overshoot bounce (easeOutBack)
            const c1 = 1.9;
            const c3 = c1 + 1;
            const eased = riseT === 0 ? 0 : 1 + c3 * Math.pow(riseT - 1, 3) + c1 * Math.pow(riseT - 1, 2);
            const beat = p > 0.38 ? (1 + Math.sin(t * 7.5 + b.phase) * 0.06) : 1;
            const bh = b.h * Math.max(0.02, eased) * beat;
            const parallax = Math.sin(t * 1.1) * (b.layer + 1) * 14;
            const bx = b.x + parallax;
            const by = groundY - bh;

            ctx.save();
            // Thân nhà gradient đậm để chữ phía trên nổi rõ
            const fillG = ctx.createLinearGradient(bx, by, bx, groundY);
            if (b.layer === 0) {
                fillG.addColorStop(0, "#1d1a4b");
                fillG.addColorStop(1, "#090d26");
            } else if (b.layer === 1) {
                fillG.addColorStop(0, "#23144a");
                fillG.addColorStop(1, "#080b20");
            } else {
                fillG.addColorStop(0, "#10183a");
                fillG.addColorStop(1, "#050716");
            }
            ctx.fillStyle = fillG;
            ctx.fillRect(bx, by, b.w, bh);

            // Viền neon trên mái và 2 bên
            ctx.strokeStyle = b.col;
            ctx.lineWidth = b.layer === 2 ? 2.2 : 1.3;
            ctx.globalAlpha = b.layer === 0 ? 0.55 : 0.85;
            ctx.shadowColor = b.col;
            ctx.shadowBlur = 12;
            ctx.strokeRect(bx, by, b.w, bh);

            // Cột ăng-ten chớp đèn
            if (b.spire && riseT > 0.7) {
                ctx.beginPath();
                ctx.moveTo(bx + b.w * 0.5, by);
                ctx.lineTo(bx + b.w * 0.5, by - 28);
                ctx.stroke();
                ctx.fillStyle = "#fde047";
                ctx.beginPath();
                ctx.arc(bx + b.w * 0.5, by - 28, 3.2 + Math.sin(t * 12 + b.phase) * 1.4, 0, Math.PI * 2);
                ctx.fill();
            }

            // Cửa sổ nhảy equalizer theo nhịp
            ctx.shadowBlur = 0;
            const cw = (b.w - 14) / b.cols;
            const ch = Math.max(8, (b.h - 16) / b.rows);
            for (let r = 0; r < b.rows; r++) {
                const wy = by + 10 + r * ch;
                if (wy > groundY - 12) break;
                const rowBeat = Math.sin(t * 6.5 + b.phase + r * 0.45);
                for (let c = 0; c < b.cols; c++) {
                    if (Math.sin(b.phase * 3 + r * 2.1 + c * 3.7 + Math.floor(t * 5) * 0.35) > 0.12) {
                        ctx.fillStyle = rowBeat > 0.3 ? b.col : "#fde047";
                        ctx.globalAlpha = b.layer === 0 ? 0.20 : 0.38;
                        ctx.fillRect(bx + 8 + c * cw, wy, cw - 5, ch - 6);
                    }
                }
            }
            ctx.restore();
        }

        // Đường cao tốc ánh sáng dưới đáy
        ctx.save();
        ctx.fillStyle = "#040717";
        ctx.fillRect(0, groundY, W, H - groundY);
        ctx.strokeStyle = "#22d3ee";
        ctx.lineWidth = 3;
        ctx.shadowColor = "#22d3ee";
        ctx.shadowBlur = 16;
        ctx.beginPath();
        ctx.moveTo(0, groundY);
        ctx.lineTo(W, groundY);
        ctx.stroke();

        // Vạch đường phóng vù vù
        ctx.strokeStyle = "#fde047";
        ctx.lineWidth = 3;
        ctx.setLineDash([40, 36]);
        ctx.lineDashOffset = -t * 560;
        ctx.beginPath();
        ctx.moveTo(0, groundY + 14);
        ctx.lineTo(W, groundY + 14);
        ctx.stroke();
        ctx.restore();
    }

    function drawCat(x, y, rot, alpha, isGhost, ghostCol) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(rot);
        ctx.globalAlpha = alpha;
        if (isGhost) {
            ctx.fillStyle = ghostCol;
            ctx.beginPath();
            ctx.arc(0, 0, 22, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
            return;
        }
        // Đuôi ngoe nguẩy
        ctx.strokeStyle = "#fb923c";
        ctx.lineWidth = 6;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(-14, 10);
        ctx.quadraticCurveTo(-36, -6 + Math.sin(performance.now() * 0.03) * 14, -44, -22);
        ctx.stroke();

        // Thân mini ninja
        ctx.fillStyle = "#fb923c";
        ctx.shadowColor = "#22d3ee";
        ctx.shadowBlur = 18;
        ctx.beginPath();
        ctx.ellipse(0, 12, 16, 13, 0, 0, Math.PI * 2);
        ctx.fill();

        // Đầu mèo
        const headG = ctx.createRadialGradient(-6, -10, 3, 0, -4, 24);
        headG.addColorStop(0, "#fef08a");
        headG.addColorStop(0.55, "#fb923c");
        headG.addColorStop(1, "#ea580c");
        ctx.fillStyle = headG;
        ctx.beginPath();
        ctx.arc(0, -4, 21, 0, Math.PI * 2);
        ctx.fill();

        // Hai tai nhọn neon
        ctx.fillStyle = "#fb923c";
        ctx.beginPath();
        ctx.moveTo(-18, -14); ctx.lineTo(-22, -36); ctx.lineTo(-4, -22); ctx.closePath(); ctx.fill();
        ctx.beginPath();
        ctx.moveTo(18, -14); ctx.lineTo(22, -36); ctx.lineTo(4, -22); ctx.closePath(); ctx.fill();
        ctx.fillStyle = "#f472b6";
        ctx.beginPath();
        ctx.moveTo(-15, -17); ctx.lineTo(-18, -29); ctx.lineTo(-8, -22); ctx.closePath(); ctx.fill();
        ctx.beginPath();
        ctx.moveTo(15, -17); ctx.lineTo(18, -29); ctx.lineTo(8, -22); ctx.closePath(); ctx.fill();

        // Kính visor / mắt anime sao chớp
        ctx.fillStyle = "#080f2c";
        roundRectPath(-17, -11, 34, 13, 6);
        ctx.fill();
        ctx.strokeStyle = "#22d3ee";
        ctx.lineWidth = 2;
        ctx.stroke();

        // Tia mắt phát sáng chữ thập
        ctx.fillStyle = "#fef08a";
        ctx.shadowColor = "#fef08a";
        ctx.shadowBlur = 12;
        ctx.beginPath(); ctx.arc(-7, -4.5, 3.6, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(7, -4.5, 3.6, 0, Math.PI * 2); ctx.fill();

        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(-2, -4.5); ctx.lineTo(16, -4.5);
        ctx.moveTo(7, -12); ctx.lineTo(7, 3);
        ctx.stroke();

        ctx.restore();
    }

    function drawCars(t, dt) {
        for (const c of cars) {
            c.x += c.vx * dt;
            const cy = c.baseY + Math.sin(t * c.freq + c.phase) * c.amp;
            const tilt = Math.cos(t * c.freq + c.phase) * 0.24 * (c.vx > 0 ? 1 : -1);

            if (c.vx > 0 && c.x > W + 140) { c.x = -120; c.trail.length = 0; c.baseY = H * (0.14 + Math.random() * 0.68); }
            if (c.vx < 0 && c.x < -140) { c.x = W + 120; c.trail.length = 0; c.baseY = H * (0.14 + Math.random() * 0.68); }

            c.trail.push({ x: c.x, y: cy });
            if (c.trail.length > 16) c.trail.shift();

            // Dải plasma đuôi xe
            if (c.trail.length > 2) {
                ctx.save();
                ctx.strokeStyle = c.col1;
                ctx.lineCap = "round";
                for (let i = 1; i < c.trail.length; i++) {
                    const a = i / c.trail.length;
                    ctx.globalAlpha = a * 0.65;
                    ctx.lineWidth = a * 12 * c.scale;
                    ctx.beginPath();
                    ctx.moveTo(c.trail[i - 1].x, c.trail[i - 1].y);
                    ctx.lineTo(c.trail[i].x, c.trail[i].y);
                    ctx.stroke();
                }
                ctx.restore();
            }

            // Thân phi thuyền / xe bay
            ctx.save();
            ctx.translate(c.x, cy);
            ctx.rotate(tilt);
            ctx.scale(c.scale * (c.vx > 0 ? 1 : -1), c.scale);
            ctx.shadowColor = c.col2;
            ctx.shadowBlur = 18;
            const hullG = ctx.createLinearGradient(-34, -10, 34, 10);
            hullG.addColorStop(0, c.col2);
            hullG.addColorStop(1, c.col1);
            ctx.fillStyle = hullG;
            ctx.beginPath();
            ctx.moveTo(-36, 4);
            ctx.lineTo(-14, -11);
            ctx.lineTo(22, -6);
            ctx.lineTo(42, 4);
            ctx.lineTo(18, 10);
            ctx.lineTo(-28, 10);
            ctx.closePath();
            ctx.fill();

            ctx.fillStyle = "#ecfeff";
            ctx.beginPath();
            ctx.ellipse(2, -4, 13, 5, 0, Math.PI, 0);
            ctx.fill();

            ctx.restore();
        }
    }

    // --- VÒNG LẶP CHÍNH ---
    const startTime = performance.now();
    let lastTime = startTime;
    let rafId = null;
    let closing = false;
    let closed = false;
    let shakeMag = 0;
    let firedCutin1 = false;
    let firedCutin2 = false;
    let firedSlam = false;
    let firedCandles = false;
    let glitchTimer = 0;

    function hideIframe() {
        stopIntroAudio();
        if (closed) return;
        closed = true;
        if (rafId) cancelAnimationFrame(rafId);
        try {
            if (window.frameElement) {
                window.frameElement.style.cssText =
                    "display: none; width: 0; height: 0; border: none; pointer-events: none;";
            }
        } catch (e) {}
        root.style.display = "none";
    }

    function closeIntro() {
        stopIntroAudio();
        if (closing || closed) return;
        closing = true;
        playWhoosh(420, 1400, 0.32);
        root.classList.add("warp-out");
        setTimeout(hideIframe, 380);
    }

    skipBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        closeIntro();
    });

    // Phòng hờ tab chạy nền làm chậm rAF
    setTimeout(() => { if (!closed) closeIntro(); }, DURATION + 1400);

    function frame(now) {
        if (closed) return;
        const dt = Math.min(0.05, (now - lastTime) / 1000);
        lastTime = now;
        const elapsed = now - startTime;
        const t = elapsed / 1000;
        const p = Math.min(1, elapsed / DURATION);

        progressFill.style.width = (p * 100).toFixed(1) + "%";

        // --- MỐC KỊCH BẢN ANIME ---
        if (!firedCutin1 && p >= 0.04) {
            firedCutin1 = true;
            cutin1.classList.add("fire-l");
            playWhoosh(240, 960, 0.34);
            spawnPopup(W * 0.25, H * 0.36, "OVERDRIVE!", "#22d3ee");
        }
        if (!firedCutin2 && p >= 0.17) {
            firedCutin2 = true;
            cutin2.classList.add("fire-r");
            playWhoosh(980, 260, 0.32);
            spawnCandleStorm(14);
        }
        if (!firedCandles && p >= 0.30) {
            firedCandles = true;
            spawnCoinStorm(W * 0.5, H * 0.72, 22);
            spawnPopup(W * 0.72, H * 0.44, "ẢO MA!", "#fde047");
        }
        if (!firedSlam && p >= 0.40) {
            firedSlam = true;
            titleStage.classList.add("revealed");
            titleWrap.classList.add("slam", "glitch");
            slashBeam.classList.add("slice");
            shakeMag = 24;
            playBoom();
            playPing(880);
            spawnBurst(W * 0.5, H * 0.5, 42, "#22d3ee");
            spawnBurst(W * 0.5, H * 0.5, 32, "#f472b6");
            spawnCoinStorm(W * 0.5, H * 0.5, 20);
            spawnCandleStorm(18);
            spawnPopup(W * 0.18, H * 0.54, "BÙM!", "#f472b6");
            spawnPopup(W * 0.80, H * 0.62, "STONKS ↗", "#34d399");
        }

        // Glitch micro lặp lại kiểu cyberpunk
        if (p > 0.56 && p < 0.90) {
            glitchTimer += dt;
            if (glitchTimer > 1.35) {
                glitchTimer = 0;
                titleWrap.classList.remove("glitch");
                void titleWrap.offsetWidth;
                titleWrap.classList.add("glitch");
            }
        }

        // Impact flash đúng khoảnh khắc Title đập xuống
        if (p >= 0.398 && p <= 0.432) {
            const flashK = 1 - Math.abs(p - 0.412) / 0.02;
            impactFlash.style.opacity = String(Math.max(0, flashK * 0.85));
            impactFlash.style.background = (Math.floor(t * 60) % 2 === 0) ? "#ecfeff" : "#f472b6";
        } else {
            impactFlash.style.opacity = "0";
        }

        // Rung lắc camera lò xo
        shakeMag *= Math.pow(0.06, dt);
        const sx = (Math.random() - 0.5) * shakeMag * 2;
        const sy = (Math.random() - 0.5) * shakeMag * 2;

        ctx.save();
        ctx.clearRect(0, 0, W, H);
        ctx.translate(sx, sy);

        // Nền sao phóng hyper-warp
        const warpAmt = p < 0.40 ? 1.0 : 0.45;
        const cx = W * 0.5, cy = H * 0.48;
        const maxR = Math.hypot(W, H) * 0.62;
        for (const s of stars) {
            s.dist += s.spd * dt * (0.28 + warpAmt * 0.9);
            if (s.dist > 1) s.dist = 0.04;
            const r1 = s.dist * maxR;
            const r0 = Math.max(0, r1 - (8 + warpAmt * 26) * s.spd);
            ctx.strokeStyle = s.col;
            ctx.globalAlpha = Math.min(1, s.dist * 1.4);
            ctx.lineWidth = s.size;
            ctx.beginPath();
            ctx.moveTo(cx + Math.cos(s.ang) * r0, cy + Math.sin(s.ang) * r0);
            ctx.lineTo(cx + Math.cos(s.ang) * r1, cy + Math.sin(s.ang) * r1);
            ctx.stroke();
        }
        ctx.globalAlpha = 1;

        // Sao băng cắt chéo bầu trời
        for (const m of meteors) {
            m.x += m.vx * dt;
            m.y += m.vy * dt;
            if (m.y > H + 80 || m.x < -220) {
                m.x = W * (0.3 + Math.random() * 0.95);
                m.y = -40 - Math.random() * 200;
            }
            const mg = ctx.createLinearGradient(m.x, m.y, m.x - m.vx * 0.14, m.y - m.vy * 0.14);
            mg.addColorStop(0, "#ffffff");
            mg.addColorStop(0.35, m.col);
            mg.addColorStop(1, "rgba(0,0,0,0)");
            ctx.strokeStyle = mg;
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.moveTo(m.x, m.y);
            ctx.lineTo(m.x - m.vx * 0.14, m.y - m.vy * 0.14);
            ctx.stroke();
        }

        // Đường tốc độ anime
        drawSpeedLines(t, p < 0.45 ? 0.95 : 0.42);

        // Hành tinh neon quay vòng quỹ đạo
        drawMoon(t, p);

        // Dãy nhà bật nhảy equalizer
        drawBuildings(t, p);

        // Nến Nhật bay lượn
        for (let i = candles.length - 1; i >= 0; i--) {
            const c = candles[i];
            c.x += c.vx * dt;
            c.y += c.vy * dt;
            c.vy += 420 * dt;
            c.rot += c.vRot * dt;
            c.life -= dt;
            if (c.life <= 0) { candles.splice(i, 1); continue; }
            ctx.save();
            ctx.translate(c.x, c.y);
            ctx.rotate(c.rot);
            ctx.globalAlpha = Math.min(1, c.life * 0.85);
            ctx.strokeStyle = c.col;
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(0, -c.h * 0.72);
            ctx.lineTo(0, c.h * 0.72);
            ctx.stroke();
            ctx.fillStyle = c.col;
            ctx.shadowColor = c.col;
            ctx.shadowBlur = 10;
            ctx.fillRect(-c.w / 2, -c.h / 2, c.w, c.h);
            ctx.restore();
        }

        // Đoàn xe bay plasma uốn lượn
        drawCars(t, dt);

        // Đồng FinCoin / ký hiệu nảy tưng tưng
        const floorY = H - 46;
        for (let i = coins.length - 1; i >= 0; i--) {
            const cn = coins[i];
            cn.vy += 680 * dt;
            cn.x += cn.vx * dt;
            cn.y += cn.vy * dt;
            cn.rot += cn.vRot * dt;
            cn.life -= dt;
            if (cn.y > floorY) {
                cn.y = floorY;
                cn.vy = -Math.abs(cn.vy) * 0.68;
                cn.vx *= 0.88;
            }
            if (cn.x < 20 || cn.x > W - 20) cn.vx = -cn.vx;
            if (cn.life <= 0) { coins.splice(i, 1); continue; }
            ctx.save();
            ctx.translate(cn.x, cn.y);
            ctx.rotate(cn.rot);
            ctx.scale(Math.max(0.25, Math.abs(Math.cos(cn.rot * 0.7))), 1);
            ctx.globalAlpha = Math.min(1, cn.life);
            ctx.fillStyle = cn.col;
            ctx.shadowColor = cn.col;
            ctx.shadowBlur = 14;
            ctx.beginPath();
            ctx.arc(0, 0, cn.size, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillStyle = "#080d29";
            ctx.font = `800 ${Math.round(cn.size * 1.05)}px 'JetBrains Mono', monospace`;
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(cn.sym, 0, 1);
            ctx.restore();
        }

        // --- MÈO FIN NINJA BAY NHẢY LUNG TUNG ---
        cat.vy += 760 * dt;
        cat.x += cat.vx * dt;
        cat.y += cat.vy * dt;
        cat.rot += cat.spin * dt;
        cat.jumpTimer += dt;
        if (cat.y > H - 78) {
            cat.y = H - 78;
            cat.vy = -520 - Math.random() * 240;
            cat.vx = (cat.vx > 0 ? 1 : -1) * (320 + Math.random() * 220);
            cat.spin = (Math.random() > 0.5 ? 1 : -1) * (7 + Math.random() * 6);
            spawnBurst(cat.x, cat.y + 18, 12, "#fde047");
            if (Math.random() > 0.45) spawnPopup(cat.x, cat.y - 44, Math.random() > 0.5 ? "ZOOM!" : "ドドド", "#a5f3fc");
            playPing(440 + Math.random() * 240);
        }
        // Double-jump giữa không trung cho ảo ma!
        if (cat.jumpTimer > 0.92 && cat.y > H * 0.25) {
            cat.jumpTimer = 0;
            cat.vy = -440 - Math.random() * 140;
            rings.push({ x: cat.x, y: cat.y + 12, r: 8, maxR: 72, life: 0.45, col: "#f472b6" });
        }
        if (cat.x > W + 60) { cat.x = -50; cat.scarf.length = 0; }
        if (cat.x < -60) { cat.x = W + 50; cat.scarf.length = 0; }

        cat.ghosts.push({ x: cat.x, y: cat.y, rot: cat.rot });
        if (cat.ghosts.length > 5) cat.ghosts.shift();
        for (let i = 0; i < cat.ghosts.length - 1; i++) {
            const g = cat.ghosts[i];
            drawCat(g.x, g.y, g.rot, (i + 1) * 0.11, true, i % 2 === 0 ? "#22d3ee" : "#f472b6");
        }

        // Khăn choàng cyber neon
        cat.scarf.push({ x: cat.x, y: cat.y + 8 });
        if (cat.scarf.length > 18) cat.scarf.shift();
        if (cat.scarf.length > 2) {
            ctx.save();
            ctx.strokeStyle = "#f472b6";
            ctx.lineCap = "round";
            for (let i = 1; i < cat.scarf.length; i++) {
                const k = i / cat.scarf.length;
                ctx.globalAlpha = k * 0.85;
                ctx.lineWidth = k * 14;
                ctx.beginPath();
                ctx.moveTo(cat.scarf[i - 1].x, cat.scarf[i - 1].y);
                ctx.lineTo(cat.scarf[i].x, cat.scarf[i].y);
                ctx.stroke();
            }
            ctx.restore();
        }
        drawCat(cat.x, cat.y, cat.rot, 1, false, "");

        // Vòng sóng xung kích
        for (let i = rings.length - 1; i >= 0; i--) {
            const rg = rings[i];
            rg.r += (rg.maxR - rg.r) * Math.min(1, dt * 10);
            rg.life -= dt;
            if (rg.life <= 0) { rings.splice(i, 1); continue; }
            ctx.save();
            ctx.strokeStyle = rg.col;
            ctx.globalAlpha = Math.max(0, rg.life * 1.6);
            ctx.lineWidth = 4 * rg.life + 1;
            ctx.shadowColor = rg.col;
            ctx.shadowBlur = 14;
            ctx.beginPath();
            ctx.arc(rg.x, rg.y, rg.r, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
        }

        // Tia lửa / hạt nổ
        for (let i = sparks.length - 1; i >= 0; i--) {
            const sp = sparks[i];
            sp.x += sp.vx * dt;
            sp.y += sp.vy * dt;
            sp.vy += 260 * dt;
            sp.life -= dt;
            if (sp.life <= 0) { sparks.splice(i, 1); continue; }
            ctx.save();
            ctx.fillStyle = sp.col;
            ctx.globalAlpha = Math.max(0, sp.life / sp.maxLife);
            ctx.shadowColor = sp.col;
            ctx.shadowBlur = 10;
            ctx.beginPath();
            ctx.arc(sp.x, sp.y, sp.size, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
        }

        // Chữ comic bay lên (ZOOM!, BÙM!, ẢO MA!, ドドド)
        for (let i = popups.length - 1; i >= 0; i--) {
            const pp = popups[i];
            pp.y -= 55 * dt;
            pp.life -= dt;
            if (pp.life <= 0) { popups.splice(i, 1); continue; }
            const k = pp.life / pp.maxLife;
            ctx.save();
            ctx.translate(pp.x, pp.y);
            ctx.rotate(pp.rot);
            ctx.scale(0.85 + (1 - k) * 0.45, 0.85 + (1 - k) * 0.45);
            ctx.globalAlpha = Math.min(1, k * 1.6);
            ctx.font = "italic 800 28px 'Chakra Petch', sans-serif";
            ctx.textAlign = "center";
            ctx.lineWidth = 5;
            ctx.strokeStyle = "#06091e";
            ctx.strokeText(pp.text, 0, 0);
            ctx.fillStyle = pp.col;
            ctx.shadowColor = pp.col;
            ctx.shadowBlur = 14;
            ctx.fillText(pp.text, 0, 0);
            ctx.restore();
        }

        ctx.restore();

        // Tự động chuyển mượt vào game khi chạy xong
        if (p >= 0.94 && !closing) {
            closeIntro();
        }

        rafId = requestAnimationFrame(frame);
    }
    rafId = requestAnimationFrame(frame);
})();
</script>
</body>
</html>
"""


def play_anime_intro(duration_ms=6500):
    """Phát cutscene mở đầu phong cách anime tốc độ cao (đè full-screen, tự đóng mượt)."""
    html_code = ANIME_INTRO_HTML.replace("__DURATION__", str(int(duration_ms)))
    components.html(html_code, height=0)
