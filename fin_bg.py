import re
import streamlit as st

COSMIC_BG_CSS = """
html, body {
    background-color: #090c26 !important;
    overflow-x: hidden !important;
}
.stApp {
    background-color: #090c26 !important;
    background-image: none !important;
    isolation: isolate !important;
    overflow-x: hidden !important;
}
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section[data-testid="stMain"],
.main,
[data-testid="stMainBlockContainer"],
.block-container,
[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"],
[data-testid="stColumn"] {
    background: transparent !important;
    background-image: none !important;
}
div[data-testid="stElementContainer"]:has(.fcb-cosmic-scene),
div.element-container:has(.fcb-cosmic-scene) {
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    width: 0 !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
    z-index: -1 !important;
    overflow: visible !important;
    pointer-events: none !important;
}
.fcb-cosmic-scene {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    z-index: -1;
    pointer-events: none;
    overflow: hidden;
    background-color: #090c26;
}
.fcb-sky {
    position: absolute;
    inset: 0;
    z-index: 0;
    background: linear-gradient(
        180deg,
        #090c26 0%,
        #131744 20%,
        #261c5a 44%,
        #532875 64%,
        #9e347a 78%,
        #df626a 85%,
        #24163e 93%,
        #0f1230 100%
    );
}
.fcb-nebula {
    position: absolute;
    inset: -6% -8%;
    width: 116%;
    height: 112%;
    z-index: 1;
    opacity: 0.78;
    animation: fcbNebulaDrift 22s ease-in-out infinite alternate;
    will-change: transform;
}
@keyframes fcbNebulaDrift {
    0% { transform: translate3d(-1.5%, 0%, 0) scale(1); }
    100% { transform: translate3d(1.8%, -1.6%, 0) scale(1.04); }
}
.fcb-horizon-glow {
    position: absolute;
    left: 22%;
    right: 6%;
    bottom: 8vh;
    height: 36vh;
    z-index: 1;
    background: radial-gradient(
        ellipse at 58% 72%,
        rgba(251, 146, 60, 0.56) 0%,
        rgba(236, 72, 153, 0.42) 34%,
        rgba(126, 34, 206, 0.20) 60%,
        transparent 78%
    );
    animation: fcbHorizonPulse 7.5s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
@keyframes fcbHorizonPulse {
    0% { opacity: 0.80; transform: scale(0.96); }
    100% { opacity: 1; transform: scale(1.06); }
}
.fcb-stars {
    position: absolute;
    inset: 0 0 28vh 0;
    z-index: 2;
}
.fcb-star {
    position: absolute;
    border-radius: 50%;
    animation: fcbTwinkle ease-in-out infinite alternate;
    will-change: transform, opacity;
}
@keyframes fcbTwinkle {
    0% { opacity: 0.20; transform: scale(0.65); }
    100% { opacity: 1; transform: scale(1.38); }
}
.fcb-meteors {
    position: absolute;
    inset: 0 0 38vh 0;
    z-index: 2;
    overflow: hidden;
}
.fcb-meteor {
    position: absolute;
    height: 2px;
    border-radius: 999px;
    opacity: 0;
    will-change: transform, opacity;
}
.fcb-meteor.m1 {
    top: 12vh;
    left: -220px;
    width: 200px;
    background: linear-gradient(90deg, transparent 0%, rgba(56, 189, 248, 0.65) 56%, #cffafe 88%, #ffffff 100%);
    box-shadow: 0 0 12px rgba(103, 232, 249, 0.9);
    animation: fcbShootLR 8.5s linear infinite;
}
.fcb-meteor.m2 {
    top: 26vh;
    left: -240px;
    width: 170px;
    background: linear-gradient(90deg, transparent 0%, rgba(244, 114, 182, 0.62) 56%, #fde2e8 88%, #ffffff 100%);
    box-shadow: 0 0 10px rgba(244, 114, 182, 0.85);
    animation: fcbShootLR 11.4s linear infinite 3.8s;
}
.fcb-meteor.m3 {
    top: 18vh;
    right: -210px;
    width: 185px;
    background: linear-gradient(270deg, transparent 0%, rgba(34, 211, 238, 0.62) 55%, #ecfeff 90%, #ffffff 100%);
    box-shadow: 0 0 10px rgba(34, 211, 238, 0.85);
    animation: fcbShootRL 13.2s linear infinite 6.2s;
}
@keyframes fcbShootLR {
    0% { transform: rotate(16deg) translate3d(0, 0, 0); opacity: 0; }
    3% { opacity: 1; }
    16% { opacity: 0.9; }
    21% { transform: rotate(16deg) translate3d(130vw, 0, 0); opacity: 0; }
    100% { transform: rotate(16deg) translate3d(130vw, 0, 0); opacity: 0; }
}
@keyframes fcbShootRL {
    0% { transform: rotate(-14deg) translate3d(0, 0, 0); opacity: 0; }
    3% { opacity: 0.95; }
    16% { opacity: 0.85; }
    21% { transform: rotate(-14deg) translate3d(-130vw, 0, 0); opacity: 0; }
    100% { transform: rotate(-14deg) translate3d(-130vw, 0, 0); opacity: 0; }
}
.fcb-planet-wrap {
    position: absolute;
    top: -11vh;
    right: 3vw;
    width: clamp(270px, 34vw, 490px);
    height: clamp(270px, 34vw, 490px);
    z-index: 3;
    overflow: visible;
    animation: fcbPlanetBob 12s ease-in-out infinite;
    will-change: transform;
}
.fcb-planet-halo {
    position: absolute;
    inset: -16%;
    border-radius: 50%;
    background: radial-gradient(
        circle,
        rgba(103, 232, 249, 0.36) 0%,
        rgba(14, 165, 233, 0.22) 38%,
        rgba(99, 102, 241, 0.12) 56%,
        transparent 74%
    );
    animation: fcbHaloPulse 6s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
.fcb-planet-svg {
    position: relative;
    z-index: 2;
    display: block;
    width: 100%;
    height: 100%;
    overflow: visible;
    filter: drop-shadow(-14px 12px 32px rgba(34, 211, 238, 0.36));
}
.fcb-planet-clouds {
    animation: fcbCloudBand 28s ease-in-out infinite alternate;
    will-change: transform;
}
@keyframes fcbCloudBand {
    0% { transform: translateX(-18px); }
    100% { transform: translateX(18px); }
}
.fcb-orbit-tilt {
    position: absolute;
    inset: -14%;
    z-index: 3;
    transform: perspective(900px) rotateX(74deg) rotateY(-18deg);
    transform-style: preserve-3d;
}
.fcb-orbit-spin {
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    border: 2px solid rgba(165, 243, 252, 0.28);
    border-top-color: rgba(165, 243, 252, 0.85);
    border-right-color: rgba(56, 189, 248, 0.60);
    box-shadow: 0 0 18px rgba(34, 211, 238, 0.28);
    animation: fcbOrbitSpin 16s linear infinite;
    will-change: transform;
}
.fcb-orbit-moon {
    position: absolute;
    top: -7px;
    left: 50%;
    width: 14px;
    height: 14px;
    margin-left: -7px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #ecfeff 0%, #67e8f9 55%, #0284c7 100%);
    box-shadow: 0 0 18px 6px rgba(103, 232, 249, 0.82);
}
@keyframes fcbOrbitSpin {
    0% { transform: rotateZ(0deg); }
    100% { transform: rotateZ(360deg); }
}
@keyframes fcbPlanetBob {
    0%, 100% { transform: translate3d(0, 0, 0); }
    50% { transform: translate3d(0, -14px, 0); }
}
@keyframes fcbHaloPulse {
    0% { transform: scale(0.95); opacity: 0.78; }
    100% { transform: scale(1.06); opacity: 1; }
}
.fcb-terrain-far {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    width: 100%;
    height: 62vh;
    z-index: 4;
}
.fcb-shards {
    position: absolute;
    inset: 0;
    z-index: 5;
}
.fcb-shard {
    position: absolute;
    clip-path: polygon(16% 12%, 78% 4%, 96% 52%, 62% 96%, 12% 76%);
    background: linear-gradient(145deg, #f472b6 0%, #701a75 44%, #1e133b 100%);
    box-shadow: 0 6px 16px rgba(9, 12, 38, 0.52);
    will-change: transform;
}
.fcb-sh-1 { left: 17vw; bottom: 26vh; width: 16px; height: 22px; animation: fcbShardA 6.4s ease-in-out infinite; }
.fcb-sh-2 { left: 24vw; bottom: 38vh; width: 11px; height: 14px; animation: fcbShardB 5.2s ease-in-out infinite -1.5s; }
.fcb-sh-3 { left: 79vw; bottom: 31vh; width: 18px; height: 28px; animation: fcbShardA 7.2s ease-in-out infinite -2.1s; }
.fcb-sh-4 { left: 84vw; bottom: 44vh; width: 13px; height: 17px; animation: fcbShardB 5.8s ease-in-out infinite -0.7s; }
.fcb-sh-5 { left: 93vw; bottom: 36vh; width: 15px; height: 20px; animation: fcbShardA 6.8s ease-in-out infinite -3.0s; }
.fcb-sh-6 { left: 60vw; bottom: 24vh; width: 12px; height: 15px; animation: fcbShardB 6.0s ease-in-out infinite -1.8s; }
@keyframes fcbShardA {
    0%, 100% { transform: translate3d(0, 4px, 0) rotate(-6deg); }
    50% { transform: translate3d(5px, -16px, 0) rotate(8deg); }
}
@keyframes fcbShardB {
    0%, 100% { transform: translate3d(0, 0, 0) rotate(5deg); }
    50% { transform: translate3d(-6px, -12px, 0) rotate(-10deg); }
}
.fcb-mist {
    position: absolute;
    left: -15%;
    right: -15%;
    bottom: 6vh;
    height: 22vh;
    z-index: 5;
    background: radial-gradient(
        ellipse at 52% 66%,
        rgba(232, 121, 249, 0.24) 0%,
        rgba(251, 113, 133, 0.16) 36%,
        rgba(56, 189, 248, 0.08) 62%,
        transparent 78%
    );
    animation: fcbMistSlide 14s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
@keyframes fcbMistSlide {
    0% { transform: translate3d(-4%, 0, 0) scaleX(0.95); opacity: 0.72; }
    100% { transform: translate3d(4%, -10px, 0) scaleX(1.06); opacity: 1; }
}
.fcb-terrain-fg {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    width: 100%;
    height: 68vh;
    z-index: 6;
}
.fcb-beacon {
    animation: fcbBeaconPulse 2.4s ease-in-out infinite alternate;
    transform-box: fill-box;
    transform-origin: center;
}
.fcb-beacon.b2 {
    animation-delay: -1.1s;
    animation-duration: 3.1s;
}
@keyframes fcbBeaconPulse {
    0% { opacity: 0.45; transform: scale(0.88); }
    100% { opacity: 1; transform: scale(1.18); }
}
.fcb-spores {
    position: absolute;
    inset: 0;
    z-index: 7;
    overflow: hidden;
}
.fcb-spore {
    position: absolute;
    bottom: 4vh;
    border-radius: 50%;
    opacity: 0;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
    will-change: transform, opacity;
}
.fcb-spore.sa { animation-name: fcbSporeA; }
.fcb-spore.sb { animation-name: fcbSporeB; }
@keyframes fcbSporeA {
    0% { transform: translate3d(0, 0, 0) scale(0.6); opacity: 0; }
    15% { opacity: 0.92; }
    52% { transform: translate3d(22px, -46vh, 0) scale(1.14); opacity: 0.80; }
    86% { opacity: 0.45; }
    100% { transform: translate3d(-14px, -90vh, 0) scale(0.75); opacity: 0; }
}
@keyframes fcbSporeB {
    0% { transform: translate3d(0, 0, 0) scale(0.65); opacity: 0; }
    16% { opacity: 0.90; }
    50% { transform: translate3d(-20px, -44vh, 0) scale(1.16); opacity: 0.78; }
    85% { opacity: 0.42; }
    100% { transform: translate3d(16px, -90vh, 0) scale(0.80); opacity: 0; }
}
.fcb-vignette {
    position: absolute;
    inset: 0;
    z-index: 8;
    background: radial-gradient(
        ellipse at 50% 44%,
        transparent 46%,
        rgba(7, 9, 26, 0.56) 100%
    );
}
@media (max-width: 900px) {
    .fcb-planet-wrap {
        top: -6vh;
        right: -12vw;
        width: 260px;
        height: 260px;
    }
    .fcb-terrain-far, .fcb-terrain-fg {
        height: 52vh;
    }
}
@media (prefers-reduced-motion: reduce) {
    .fcb-cosmic-scene * {
        animation: none !important;
    }
}
"""

COSMIC_BG_HTML = """
<div class="fcb-cosmic-scene" aria-hidden="true">
    <div class="fcb-sky"></div>
    <svg class="fcb-nebula" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="fcbBgNeb1" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#1e3a8a" stop-opacity="0.45"/>
                <stop offset="50%" stop-color="#4c1d95" stop-opacity="0.34"/>
                <stop offset="100%" stop-color="#9d174d" stop-opacity="0.22"/>
            </linearGradient>
            <linearGradient id="fcbBgNeb2" x1="100%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#0e7490" stop-opacity="0.32"/>
                <stop offset="55%" stop-color="#312e81" stop-opacity="0.28"/>
                <stop offset="100%" stop-color="#581c87" stop-opacity="0.16"/>
            </linearGradient>
        </defs>
        <path d="M-40,120 Q280,220 460,520 Q680,820 1120,640 L1480,740 L1480,940 L-40,940 Z" fill="url(#fcbBgNeb1)"/>
        <path d="M360,-40 Q580,180 760,340 Q1060,580 1480,380 L1480,-40 Z" fill="url(#fcbBgNeb2)"/>
        <path d="M80,280 Q240,180 390,340 T690,460 T1180,380 L1180,680 L80,680 Z" fill="#3b2170" fill-opacity="0.24"/>
    </svg>
    <div class="fcb-horizon-glow"></div>
    <div class="fcb-stars">
        <span class="fcb-star" style="left:6%;top:11%;width:3px;height:3px;background:#ffffff;box-shadow:0 0 8px #bae6fd;animation-duration:2.6s;"></span>
        <span class="fcb-star" style="left:11%;top:23%;width:2px;height:2px;background:#a5f3fc;box-shadow:0 0 6px #22d3ee;animation-duration:3.4s;animation-delay:0.8s;"></span>
        <span class="fcb-star" style="left:15%;top:8%;width:2px;height:2px;background:#fda4af;box-shadow:0 0 6px #fb7185;animation-duration:2.9s;animation-delay:1.4s;"></span>
        <span class="fcb-star" style="left:21%;top:17%;width:3.5px;height:3.5px;background:#ffffff;box-shadow:0 0 10px #67e8f9;animation-duration:2.2s;animation-delay:0.3s;"></span>
        <span class="fcb-star" style="left:25%;top:31%;width:2px;height:2px;background:#e9d5ff;box-shadow:0 0 6px #c084fc;animation-duration:3.9s;animation-delay:1.9s;"></span>
        <span class="fcb-star" style="left:30%;top:9%;width:2.5px;height:2.5px;background:#e0f2fe;box-shadow:0 0 7px #38bdf8;animation-duration:3.1s;animation-delay:0.6s;"></span>
        <span class="fcb-star" style="left:34%;top:22%;width:2px;height:2px;background:#ffffff;box-shadow:0 0 6px #ffffff;animation-duration:2.5s;animation-delay:2.1s;"></span>
        <span class="fcb-star" style="left:38%;top:14%;width:3px;height:3px;background:#a5f3fc;box-shadow:0 0 8px #22d3ee;animation-duration:3.6s;animation-delay:1.1s;"></span>
        <span class="fcb-star" style="left:41%;top:36%;width:2.5px;height:2.5px;background:#fbcfe8;box-shadow:0 0 7px #f472b6;animation-duration:2.8s;animation-delay:0.4s;"></span>
        <span class="fcb-star" style="left:45%;top:6%;width:2px;height:2px;background:#ffffff;box-shadow:0 0 6px #bae6fd;animation-duration:3.3s;animation-delay:1.6s;"></span>
        <span class="fcb-star" style="left:48%;top:27%;width:3.5px;height:3.5px;background:#ffffff;box-shadow:0 0 10px #a5f3fc;animation-duration:2.4s;animation-delay:0.9s;"></span>
        <span class="fcb-star" style="left:51%;top:15%;width:2px;height:2px;background:#fed7aa;box-shadow:0 0 6px #fb923c;animation-duration:3.7s;animation-delay:2.3s;"></span>
        <span class="fcb-star" style="left:55%;top:39%;width:2.5px;height:2.5px;background:#e0f2fe;box-shadow:0 0 8px #38bdf8;animation-duration:2.7s;animation-delay:0.2s;"></span>
        <span class="fcb-star" style="left:58%;top:20%;width:2px;height:2px;background:#ffffff;box-shadow:0 0 6px #e9d5ff;animation-duration:3.2s;animation-delay:1.5s;"></span>
        <span class="fcb-star" style="left:62%;top:45%;width:3px;height:3px;background:#fda4af;box-shadow:0 0 8px #fb7185;animation-duration:2.9s;animation-delay:2.0s;"></span>
        <span class="fcb-star" style="left:66%;top:32%;width:2px;height:2px;background:#a5f3fc;box-shadow:0 0 7px #22d3ee;animation-duration:3.5s;animation-delay:0.7s;"></span>
        <span class="fcb-star" style="left:70%;top:48%;width:2px;height:2px;background:#ffffff;box-shadow:0 0 6px #bae6fd;animation-duration:2.6s;animation-delay:1.8s;"></span>
        <span class="fcb-star" style="left:74%;top:37%;width:2.5px;height:2.5px;background:#e9d5ff;box-shadow:0 0 7px #c084fc;animation-duration:4.1s;animation-delay:0.5s;"></span>
        <span class="fcb-star" style="left:82%;top:42%;width:2px;height:2px;background:#ffffff;box-shadow:0 0 6px #a5f3fc;animation-duration:2.8s;animation-delay:1.2s;"></span>
        <span class="fcb-star" style="left:88%;top:33%;width:3px;height:3px;background:#a5f3fc;box-shadow:0 0 9px #22d3ee;animation-duration:3.0s;animation-delay:2.4s;"></span>
        <span class="fcb-star" style="left:93%;top:14%;width:2.5px;height:2.5px;background:#ffffff;box-shadow:0 0 8px #bae6fd;animation-duration:2.3s;animation-delay:0.9s;"></span>
        <span class="fcb-star" style="left:96%;top:29%;width:2px;height:2px;background:#fbcfe8;box-shadow:0 0 6px #f472b6;animation-duration:3.4s;animation-delay:1.7s;"></span>
        <span class="fcb-star" style="left:28%;top:46%;width:2px;height:2px;background:#ffffff;box-shadow:0 0 6px #67e8f9;animation-duration:3.8s;animation-delay:0.4s;"></span>
        <span class="fcb-star" style="left:36%;top:51%;width:2px;height:2px;background:#fed7aa;box-shadow:0 0 6px #fb923c;animation-duration:2.9s;animation-delay:1.3s;"></span>
        <span class="fcb-star" style="left:19%;top:44%;width:2.5px;height:2.5px;background:#a5f3fc;box-shadow:0 0 7px #22d3ee;animation-duration:3.1s;animation-delay:2.2s;"></span>
        <span class="fcb-star" style="left:43%;top:42%;width:1.8px;height:1.8px;background:#ffffff;box-shadow:0 0 5px #ffffff;animation-duration:2.7s;animation-delay:1.0s;"></span>
        <span class="fcb-star" style="left:53%;top:52%;width:2px;height:2px;background:#f5d0fe;box-shadow:0 0 6px #e879f9;animation-duration:3.3s;animation-delay:0.6s;"></span>
        <span class="fcb-star" style="left:7%;top:35%;width:2px;height:2px;background:#bae6fd;box-shadow:0 0 6px #38bdf8;animation-duration:2.5s;animation-delay:1.6s;"></span>
    </div>
    <div class="fcb-meteors">
        <span class="fcb-meteor m1"></span>
        <span class="fcb-meteor m2"></span>
        <span class="fcb-meteor m3"></span>
    </div>
    <div class="fcb-planet-wrap">
        <div class="fcb-planet-halo"></div>
        <svg class="fcb-planet-svg" viewBox="0 0 420 420" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <radialGradient id="fcbBgPlanetBase" cx="24%" cy="66%" r="82%">
                    <stop offset="0%" stop-color="#e0f2fe"/>
                    <stop offset="22%" stop-color="#67e8f9"/>
                    <stop offset="48%" stop-color="#0ea5e9"/>
                    <stop offset="76%" stop-color="#2563eb"/>
                    <stop offset="100%" stop-color="#1e1b4b"/>
                </radialGradient>
                <radialGradient id="fcbBgPlanetShade" cx="80%" cy="22%" r="72%">
                    <stop offset="0%" stop-color="#1e1b4b" stop-opacity="0.58"/>
                    <stop offset="55%" stop-color="#1e3a8a" stop-opacity="0.18"/>
                    <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
                </radialGradient>
                <clipPath id="fcbBgPlanetClip">
                    <circle cx="210" cy="210" r="182"/>
                </clipPath>
            </defs>
            <circle cx="210" cy="210" r="182" fill="url(#fcbBgPlanetBase)"/>
            <g clip-path="url(#fcbBgPlanetClip)">
                <g fill="#0369a1" fill-opacity="0.34">
                    <polygon points="70,130 140,86 196,120 172,188 106,196 58,166"/>
                    <polygon points="220,74 300,66 346,136 296,192 240,164 212,118"/>
                    <polygon points="154,234 226,214 274,268 232,334 156,314 134,274"/>
                    <polygon points="288,248 362,226 384,302 324,352 278,310"/>
                </g>
                <g fill="#1d4ed8" fill-opacity="0.38">
                    <polygon points="246,118 294,104 316,144 278,168 242,148"/>
                    <polygon points="94,256 146,242 162,292 122,326 84,296"/>
                    <polygon points="312,186 356,174 374,218 332,238"/>
                </g>
                <g fill="#a5f3fc" fill-opacity="0.46">
                    <polygon points="48,220 96,192 126,232 94,278 44,262"/>
                    <polygon points="122,326 176,312 204,356 154,386 112,366"/>
                    <ellipse cx="92" cy="148" rx="18" ry="12" transform="rotate(-24 92 148)"/>
                    <circle cx="176" cy="264" r="14"/>
                </g>
                <g class="fcb-planet-clouds" fill="#ecfeff" fill-opacity="0.22">
                    <ellipse cx="140" cy="158" rx="92" ry="12" transform="rotate(-12 140 158)"/>
                    <ellipse cx="250" cy="224" rx="112" ry="14" transform="rotate(-10 250 224)"/>
                    <ellipse cx="182" cy="306" rx="84" ry="10" transform="rotate(-14 182 306)"/>
                </g>
                <circle cx="210" cy="210" r="182" fill="url(#fcbBgPlanetShade)"/>
                <path d="M52,124 A180,180 0 0 0 184,386 A164,166 0 0 1 82,110 Z" fill="#cffafe" fill-opacity="0.54"/>
            </g>
            <circle cx="210" cy="210" r="182" fill="none" stroke="#67e8f9" stroke-opacity="0.48" stroke-width="2.5"/>
        </svg>
        <div class="fcb-orbit-tilt"><div class="fcb-orbit-spin"><span class="fcb-orbit-moon"></span></div></div>
    </div>
    <svg class="fcb-terrain-far" viewBox="0 0 1440 540" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="fcbBgFarSpire" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#4c1d95" stop-opacity="0.72"/>
                <stop offset="100%" stop-color="#1e133b" stop-opacity="0.96"/>
            </linearGradient>
        </defs>
        <polygon points="0,540 0,340 82,318 148,376 234,344 304,398 370,322 418,292 444,358 492,390 572,340 606,240 634,268 656,198 678,292 710,368 790,346 832,276 858,320 916,382 1020,344 1094,284 1148,342 1244,316 1352,278 1440,328 1440,540" fill="url(#fcbBgFarSpire)"/>
        <polygon points="656,198 678,292 666,390 644,360" fill="#a21caf" fill-opacity="0.34"/>
        <polygon points="832,276 858,320 842,392 818,354" fill="#db2777" fill-opacity="0.30"/>
    </svg>
    <div class="fcb-shards">
        <span class="fcb-shard fcb-sh-1"></span>
        <span class="fcb-shard fcb-sh-2"></span>
        <span class="fcb-shard fcb-sh-3"></span>
        <span class="fcb-shard fcb-sh-4"></span>
        <span class="fcb-shard fcb-sh-5"></span>
        <span class="fcb-shard fcb-sh-6"></span>
    </div>
    <div class="fcb-mist"></div>
    <svg class="fcb-terrain-fg" viewBox="0 0 1440 620" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="fcbBgSpireL" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#170e30"/>
                <stop offset="68%" stop-color="#3b1754"/>
                <stop offset="100%" stop-color="#c026d3"/>
            </linearGradient>
            <linearGradient id="fcbBgSpireR" x1="100%" y1="0%" x2="0%" y2="0%">
                <stop offset="0%" stop-color="#180e32"/>
                <stop offset="56%" stop-color="#4a1d5e"/>
                <stop offset="100%" stop-color="#fb7185"/>
            </linearGradient>
            <linearGradient id="fcbBgGround" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#221740"/>
                <stop offset="32%" stop-color="#5c2164"/>
                <stop offset="56%" stop-color="#e05c76"/>
                <stop offset="68%" stop-color="#fb923c"/>
                <stop offset="86%" stop-color="#6b2564"/>
                <stop offset="100%" stop-color="#1c1338"/>
            </linearGradient>
            <linearGradient id="fcbBgPodHull" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#38bdf8"/>
                <stop offset="46%" stop-color="#0284c7"/>
                <stop offset="100%" stop-color="#0c2a54"/>
            </linearGradient>
            <radialGradient id="fcbBgBeaconGlow" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stop-color="#ffe4e6"/>
                <stop offset="42%" stop-color="#fb7185"/>
                <stop offset="78%" stop-color="#e11d48" stop-opacity="0.55"/>
                <stop offset="100%" stop-color="#e11d48" stop-opacity="0"/>
            </radialGradient>
        </defs>
        <polygon points="18,620 42,418 58,292 78,214 90,118 106,42 124,108 148,186 172,276 204,352 248,478 272,620" fill="url(#fcbBgSpireL)"/>
        <polygon points="106,42 124,108 148,186 134,306 106,246" fill="#e11d74" fill-opacity="0.62"/>
        <polygon points="134,306 172,276 204,352 178,430 144,392" fill="#f472b6" fill-opacity="0.54"/>
        <polygon points="42,418 90,296 122,420 82,530 18,540" fill="#120b28"/>
        <polygon points="1160,620 1184,486 1208,358 1228,266 1262,196 1296,244 1328,312 1368,426 1412,516 1440,564 1440,620" fill="url(#fcbBgSpireR)"/>
        <polygon points="1228,266 1262,196 1272,296 1236,392 1208,358" fill="#fb923c" fill-opacity="0.56"/>
        <polygon points="1208,358 1236,392 1222,494 1184,486" fill="#f472b6" fill-opacity="0.52"/>
        <polygon points="1296,244 1328,312 1368,426 1330,492 1284,380" fill="#1b1138"/>
        <polygon points="884,548 906,438 934,376 968,412 992,496 1018,548" fill="#3a1752"/>
        <polygon points="906,438 934,376 942,448 908,494" fill="#fb7185" fill-opacity="0.62"/>
        <path d="M0,498 Q240,486 440,508 Q680,536 860,516 Q1060,488 1280,468 L1440,456 L1440,620 L0,620 Z" fill="url(#fcbBgGround)"/>
        <path d="M0,554 Q300,538 610,562 Q940,582 1440,534 L1440,620 L0,620 Z" fill="#14183a"/>
        <polygon points="310,518 358,504 388,522 332,530" fill="#3b1b54"/>
        <polygon points="590,542 642,530 684,546 626,554" fill="#6b215e"/>
        <polygon points="782,532 848,518 892,534 816,544" fill="#fdba74" fill-opacity="0.68"/>
        <g>
            <path d="M-20,564 Q64,518 148,548 L194,592 L180,620 L-20,620 Z" fill="url(#fcbBgPodHull)"/>
            <path d="M12,554 Q76,528 134,552" fill="none" stroke="#a5f3fc" stroke-width="3.2" stroke-linecap="round"/>
            <ellipse cx="144" cy="588" rx="46" ry="26" fill="#0f254f" stroke="#38bdf8" stroke-width="2"/>
            <path d="M202,620 Q232,576 286,584 L322,620 Z" fill="#133a6e" stroke="#38bdf8" stroke-width="1.6"/>
        </g>
        <g>
            <path d="M1044,620 Q1058,538 1146,516 Q1242,498 1304,562 L1318,620 Z" fill="url(#fcbBgPodHull)"/>
            <path d="M1076,552 Q1148,514 1236,532" fill="none" stroke="#a5f3fc" stroke-width="3.6" stroke-linecap="round"/>
            <path d="M1044,578 Q1018,544 1034,514" fill="none" stroke="#0c4a6e" stroke-width="7" stroke-linecap="round"/>
            <ellipse cx="1142" cy="554" rx="22" ry="12" transform="rotate(-14 1142 554)" fill="#0c2548" stroke="#67e8f9" stroke-width="1.8"/>
            <rect x="1194" y="544" width="38" height="22" rx="6" transform="rotate(14 1194 544)" fill="#0f2854" stroke="#38bdf8" stroke-width="1.6"/>
            <path d="M1274,620 L1278,568 Q1340,554 1396,574 L1440,620 Z" fill="#153c6e" stroke="#38bdf8" stroke-width="1.8"/>
            <circle cx="1364" cy="596" r="16" fill="#091a3b" stroke="#67e8f9" stroke-width="2"/>
            <g class="fcb-beacon">
                <circle cx="1096" cy="592" r="24" fill="url(#fcbBgBeaconGlow)"/>
                <circle cx="1096" cy="592" r="7" fill="#ffe4e6"/>
            </g>
            <g class="fcb-beacon b2">
                <circle cx="1146" cy="594" r="22" fill="url(#fcbBgBeaconGlow)"/>
                <circle cx="1146" cy="594" r="6" fill="#ffe4e6"/>
            </g>
        </g>
    </svg>
    <div class="fcb-spores">
        <span class="fcb-spore sa" style="left:8%;width:5px;height:5px;background:#67e8f9;box-shadow:0 0 10px #22d3ee;animation-duration:10.5s;animation-delay:0s;"></span>
        <span class="fcb-spore sb" style="left:16%;width:4px;height:4px;background:#f472b6;box-shadow:0 0 10px #ec4899;animation-duration:12.2s;animation-delay:1.8s;"></span>
        <span class="fcb-spore sa" style="left:24%;width:3px;height:3px;background:#ecfeff;box-shadow:0 0 8px #67e8f9;animation-duration:11.6s;animation-delay:3.1s;"></span>
        <span class="fcb-spore sb" style="left:33%;width:4px;height:4px;background:#fdba74;box-shadow:0 0 10px #fb923c;animation-duration:9.8s;animation-delay:0.9s;"></span>
        <span class="fcb-spore sa" style="left:41%;width:5px;height:5px;background:#a5f3fc;box-shadow:0 0 10px #0ea5e9;animation-duration:13.0s;animation-delay:2.4s;"></span>
        <span class="fcb-spore sb" style="left:49%;width:4px;height:4px;background:#fda4af;box-shadow:0 0 10px #f43f5e;animation-duration:10.8s;animation-delay:4.2s;"></span>
        <span class="fcb-spore sa" style="left:57%;width:5px;height:5px;background:#67e8f9;box-shadow:0 0 11px #22d3ee;animation-duration:11.2s;animation-delay:1.3s;"></span>
        <span class="fcb-spore sb" style="left:65%;width:3.5px;height:3.5px;background:#fef3c7;box-shadow:0 0 9px #fb923c;animation-duration:9.4s;animation-delay:3.6s;"></span>
        <span class="fcb-spore sa" style="left:72%;width:5px;height:5px;background:#f9a8d4;box-shadow:0 0 10px #ec4899;animation-duration:12.6s;animation-delay:0.5s;"></span>
        <span class="fcb-spore sb" style="left:79%;width:4px;height:4px;background:#a5f3fc;box-shadow:0 0 10px #38bdf8;animation-duration:10.2s;animation-delay:2.8s;"></span>
        <span class="fcb-spore sa" style="left:86%;width:6px;height:6px;background:#67e8f9;box-shadow:0 0 12px #22d3ee;animation-duration:11.8s;animation-delay:1.6s;"></span>
        <span class="fcb-spore sb" style="left:92%;width:4px;height:4px;background:#fda4af;box-shadow:0 0 9px #fb7185;animation-duration:13.4s;animation-delay:3.9s;"></span>
        <span class="fcb-spore sa" style="left:12%;width:3px;height:3px;background:#e9d5ff;box-shadow:0 0 8px #a855f7;animation-duration:8.8s;animation-delay:4.6s;"></span>
        <span class="fcb-spore sb" style="left:61%;width:3px;height:3px;background:#ecfeff;box-shadow:0 0 8px #22d3ee;animation-duration:9.2s;animation-delay:5.1s;"></span>
    </div>
    <div class="fcb-vignette"></div>
</div>
"""


def _compact(raw_text):
    return re.sub(r"\s+", " ", raw_text).strip()


def inject_cosmic_bg():
    """Chèn nền hành tinh vũ trụ động (khớp tông xanh cyan–tím–hồng cam của FIN-CITY 2077)."""
    css = re.sub(r"/\*.*?\*/", "", COSMIC_BG_CSS, flags=re.S)
    css = _compact(css)
    scene = _compact(COSMIC_BG_HTML)
    st.markdown(f"<style>{css}</style>{scene}", unsafe_allow_html=True)
