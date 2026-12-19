import streamlit.components.v1 as components

FULL_COSMIC_HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
*, *::before, *::after {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}
html, body {
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #090c26;
}
.fcb-cosmic-scene {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    height: 100dvh;
    overflow: hidden;
    pointer-events: none;
    background-color: #090c26;
}
.fcb-px {
    position: absolute;
    inset: 0;
    pointer-events: none;
    will-change: transform;
}
.fcb-sky {
    position: absolute;
    inset: 0;
    z-index: 0;
    background: linear-gradient(
        180deg,
        #070a22 0%,
        #111542 22%,
        #221957 46%,
        #4e2672 68%,
        #9a3276 82%,
        #d95c68 90%,
        #1d1338 100%
    );
}
/* 2 lớp chuyển sắc bầu trời khi cuộn từ đầu → giữa → cuối trang */
.fcb-mood-purple {
    position: absolute;
    inset: 0;
    z-index: 0;
    opacity: 0;
    background: linear-gradient(
        180deg,
        #130830 0%,
        #2e1065 36%,
        #701a75 68%,
        #c026d3 88%,
        #1f123d 100%
    );
    will-change: opacity;
}
.fcb-mood-sunset {
    position: absolute;
    inset: 0;
    z-index: 0;
    opacity: 0;
    background: linear-gradient(
        180deg,
        #150a30 0%,
        #4c1d5e 38%,
        #be185d 68%,
        #fb923c 90%,
        #26143b 100%
    );
    will-change: opacity;
}
.px-nebula { z-index: 1; transform-origin: 50% 45%; }
.fcb-nebula {
    position: absolute;
    inset: -14% -12%;
    width: 124%;
    height: 128%;
    opacity: 0.82;
    animation: fcbNebulaDrift 22s ease-in-out infinite alternate;
    will-change: transform;
}
@keyframes fcbNebulaDrift {
    0% { transform: translate3d(-1.5%, 0%, 0) scale(1); }
    100% { transform: translate3d(1.8%, -1.8%, 0) scale(1.05); }
}
.px-glow { z-index: 1; will-change: transform, opacity; }
.fcb-horizon-glow {
    position: absolute;
    left: 10%;
    right: 6%;
    bottom: 4vh;
    height: 44vh;
    background: radial-gradient(
        ellipse at 56% 72%,
        rgba(251, 146, 60, 0.68) 0%,
        rgba(236, 72, 153, 0.48) 36%,
        rgba(126, 34, 206, 0.24) 62%,
        transparent 80%
    );
    animation: fcbHorizonPulse 7s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
@keyframes fcbHorizonPulse {
    0% { opacity: 0.78; transform: scale(0.95); }
    100% { opacity: 1; transform: scale(1.08); }
}
.px-stars { z-index: 2; transform-origin: 50% 35%; }
.fcb-stars {
    position: absolute;
    inset: -14vh -6vw 16vh -6vw;
}
.fcb-star {
    position: absolute;
    border-radius: 50%;
    animation: fcbTwinkle ease-in-out infinite alternate;
    will-change: transform, opacity;
}
@keyframes fcbTwinkle {
    0% { opacity: 0.22; transform: scale(0.65); }
    100% { opacity: 1; transform: scale(1.42); }
}
.px-meteors { z-index: 2; }
.fcb-meteors {
    position: absolute;
    inset: -8vh -6vw 26vh -6vw;
    overflow: hidden;
}
.fcb-meteor {
    position: absolute;
    height: 2.5px;
    border-radius: 999px;
    opacity: 0;
    will-change: transform, opacity;
}
.fcb-meteor.m1 {
    top: 15vh;
    left: -220px;
    width: 220px;
    background: linear-gradient(90deg, transparent 0%, rgba(56, 189, 248, 0.75) 56%, #cffafe 88%, #ffffff 100%);
    box-shadow: 0 0 14px rgba(103, 232, 249, 0.95);
    animation: fcbShootLR 7.2s linear infinite;
}
.fcb-meteor.m2 {
    top: 30vh;
    left: -240px;
    width: 190px;
    background: linear-gradient(90deg, transparent 0%, rgba(244, 114, 182, 0.72) 56%, #fde2e8 88%, #ffffff 100%);
    box-shadow: 0 0 12px rgba(244, 114, 182, 0.90);
    animation: fcbShootLR 9.8s linear infinite 3.1s;
}
.fcb-meteor.m3 {
    top: 22vh;
    right: -210px;
    width: 205px;
    background: linear-gradient(270deg, transparent 0%, rgba(34, 211, 238, 0.72) 55%, #ecfeff 90%, #ffffff 100%);
    box-shadow: 0 0 12px rgba(34, 211, 238, 0.90);
    animation: fcbShootRL 11.2s linear infinite 5.4s;
}
@keyframes fcbShootLR {
    0% { transform: rotate(16deg) translate3d(0, 0, 0); opacity: 0; }
    3% { opacity: 1; }
    17% { opacity: 0.92; }
    23% { transform: rotate(16deg) translate3d(135vw, 0, 0); opacity: 0; }
    100% { transform: rotate(16deg) translate3d(135vw, 0, 0); opacity: 0; }
}
@keyframes fcbShootRL {
    0% { transform: rotate(-14deg) translate3d(0, 0, 0); opacity: 0; }
    3% { opacity: 0.95; }
    17% { opacity: 0.88; }
    23% { transform: rotate(-14deg) translate3d(-135vw, 0, 0); opacity: 0; }
    100% { transform: rotate(-14deg) translate3d(-135vw, 0, 0); opacity: 0; }
}
/* Hành tinh lớn: tâm xoay đặt ngay giữa hành tinh để phóng to + xoay mượt */
.px-planet {
    z-index: 3;
    top: -10vh;
    right: 2vw;
    left: auto;
    bottom: auto;
    width: clamp(270px, 34vw, 490px);
    height: clamp(270px, 34vw, 490px);
    transform-origin: center center;
}
.fcb-planet-wrap {
    position: relative;
    width: 100%;
    height: 100%;
    overflow: visible;
    animation: fcbPlanetBob 11s ease-in-out infinite;
    will-change: transform;
}
.fcb-planet-halo {
    position: absolute;
    inset: -20%;
    border-radius: 50%;
    background: radial-gradient(
        circle,
        rgba(103, 232, 249, 0.42) 0%,
        rgba(14, 165, 233, 0.25) 38%,
        rgba(168, 85, 247, 0.14) 58%,
        transparent 75%
    );
    animation: fcbHaloPulse 5.5s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
.fcb-planet-svg {
    position: relative;
    z-index: 2;
    display: block;
    width: 100%;
    height: 100%;
    overflow: visible;
    filter: drop-shadow(-14px 12px 34px rgba(34, 211, 238, 0.42));
}
.fcb-planet-clouds {
    animation: fcbCloudBand 24s ease-in-out infinite alternate;
    will-change: transform;
}
@keyframes fcbCloudBand {
    0% { transform: translateX(-18px); }
    100% { transform: translateX(18px); }
}
.fcb-orbit-tilt {
    position: absolute;
    inset: -16%;
    z-index: 3;
    transform: perspective(900px) rotateX(74deg) rotateY(-18deg);
    transform-style: preserve-3d;
    will-change: transform;
}
.fcb-orbit-spin {
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    border: 2.5px solid rgba(165, 243, 252, 0.34);
    border-top-color: rgba(165, 243, 252, 0.95);
    border-right-color: rgba(244, 114, 182, 0.72);
    box-shadow: 0 0 22px rgba(34, 211, 238, 0.38);
    animation: fcbOrbitSpin 13s linear infinite;
    will-change: transform;
}
.fcb-orbit-moon {
    position: absolute;
    top: -8px;
    left: 50%;
    width: 16px;
    height: 16px;
    margin-left: -8px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #ecfeff 0%, #67e8f9 55%, #0284c7 100%);
    box-shadow: 0 0 20px 7px rgba(103, 232, 249, 0.9);
}
@keyframes fcbOrbitSpin {
    0% { transform: rotateZ(0deg); }
    100% { transform: rotateZ(360deg); }
}
@keyframes fcbPlanetBob {
    0%, 100% { transform: translate3d(0, 0, 0); }
    50% { transform: translate3d(0, -15px, 0); }
}
@keyframes fcbHaloPulse {
    0% { transform: scale(0.94); opacity: 0.78; }
    100% { transform: scale(1.08); opacity: 1; }
}
/* Dãy núi xa */
.px-far {
    top: auto;
    left: -5vw;
    right: -5vw;
    bottom: 0;
    height: 60vh;
    z-index: 4;
    transform-origin: 50% 100%;
}
.px-far::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    top: 99%;
    height: 36vh;
    background: linear-gradient(180deg, #1e133b 0%, #090c26 100%);
}
/* Lưới sàn cyber-horizon trôi sâu theo cuộn */
.px-grid {
    top: auto;
    left: -15vw;
    right: -15vw;
    bottom: -4vh;
    height: 28vh;
    z-index: 5;
    perspective: 420px;
    overflow: hidden;
    opacity: 0.34;
    will-change: opacity;
}
.fcb-grid-plane {
    width: 100%;
    height: 220%;
    transform: rotateX(72deg);
    transform-origin: 50% 0%;
    background-image:
        linear-gradient(90deg, rgba(56, 189, 248, 0.45) 1.5px, transparent 1.5px),
        linear-gradient(180deg, rgba(244, 114, 182, 0.45) 1.5px, transparent 1.5px);
    background-size: 64px 56px;
    will-change: background-position;
}
.px-shards { z-index: 5; }
.fcb-shards { position: absolute; inset: 0; }
.fcb-shard {
    position: absolute;
    clip-path: polygon(16% 12%, 78% 4%, 96% 52%, 62% 96%, 12% 76%);
    background: linear-gradient(145deg, #f472b6 0%, #701a75 44%, #1e133b 100%);
    box-shadow: 0 6px 18px rgba(9, 12, 38, 0.56);
    will-change: transform;
}
.fcb-sh-1 { left: 17vw; bottom: 26vh; width: 20px; height: 26px; animation: fcbShardA 6.4s ease-in-out infinite; }
.fcb-sh-2 { left: 25vw; bottom: 42vh; width: 14px; height: 18px; animation: fcbShardB 5.2s ease-in-out infinite -1.5s; }
.fcb-sh-3 { left: 77vw; bottom: 32vh; width: 22px; height: 32px; animation: fcbShardA 7.2s ease-in-out infinite -2.1s; }
.fcb-sh-4 { left: 84vw; bottom: 48vh; width: 15px; height: 20px; animation: fcbShardB 5.8s ease-in-out infinite -0.7s; }
.fcb-sh-5 { left: 92vw; bottom: 36vh; width: 18px; height: 24px; animation: fcbShardA 6.8s ease-in-out infinite -3.0s; }
.fcb-sh-6 { left: 58vw; bottom: 24vh; width: 15px; height: 19px; animation: fcbShardB 6.0s ease-in-out infinite -1.8s; }
@keyframes fcbShardA {
    0%, 100% { transform: translate3d(0, 4px, 0) rotate(-6deg); }
    50% { transform: translate3d(6px, -18px, 0) rotate(9deg); }
}
@keyframes fcbShardB {
    0%, 100% { transform: translate3d(0, 0, 0) rotate(5deg); }
    50% { transform: translate3d(-7px, -14px, 0) rotate(-11deg); }
}
.px-mist { z-index: 5; }
.fcb-mist {
    position: absolute;
    left: -20%;
    right: -20%;
    bottom: 5vh;
    height: 24vh;
    background: radial-gradient(
        ellipse at 52% 66%,
        rgba(232, 121, 249, 0.30) 0%,
        rgba(251, 113, 133, 0.22) 38%,
        rgba(56, 189, 248, 0.10) 64%,
        transparent 78%
    );
    animation: fcbMistSlide 14s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
@keyframes fcbMistSlide {
    0% { transform: translate3d(-4%, 0, 0) scaleX(0.95); opacity: 0.72; }
    100% { transform: translate3d(4%, -12px, 0) scaleX(1.08); opacity: 1; }
}
/* Mặt đất tiền cảnh */
.px-ground {
    top: auto;
    left: -5vw;
    right: -5vw;
    bottom: 0;
    height: 24vh;
    z-index: 6;
    transform-origin: 50% 100%;
}
.px-ground::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    top: 99%;
    height: 36vh;
    background: #14183a;
}
/* Hai vách đá tiền cảnh tách sang trái & phải khi cuộn */
.px-spire-l {
    top: auto;
    right: auto;
    left: -2vw;
    bottom: 0;
    width: clamp(230px, 31vw, 440px);
    height: 68vh;
    z-index: 6;
    transform-origin: left bottom;
}
.px-spire-r {
    top: auto;
    left: auto;
    right: -2vw;
    bottom: 0;
    width: clamp(260px, 38vw, 560px);
    height: 68vh;
    z-index: 6;
    transform-origin: right bottom;
}
.px-spire-l::after, .px-spire-r::after {
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    top: 99%;
    height: 36vh;
    background: #14183a;
}
.fcb-svg-fill {
    display: block;
    width: 100%;
    height: 100%;
}
.fcb-beacon {
    animation: fcbBeaconPulse 2.2s ease-in-out infinite alternate;
    transform-box: fill-box;
    transform-origin: center;
}
.fcb-beacon.b2 {
    animation-delay: -1.1s;
    animation-duration: 2.9s;
}
@keyframes fcbBeaconPulse {
    0% { opacity: 0.45; transform: scale(0.88); }
    100% { opacity: 1; transform: scale(1.22); }
}
.px-spores { z-index: 7; transform-origin: 50% 80%; }
.fcb-spores {
    position: absolute;
    inset: -8vh -6vw -18vh -6vw;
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
    15% { opacity: 0.94; }
    52% { transform: translate3d(24px, -46vh, 0) scale(1.18); opacity: 0.82; }
    86% { opacity: 0.46; }
    100% { transform: translate3d(-16px, -90vh, 0) scale(0.76); opacity: 0; }
}
@keyframes fcbSporeB {
    0% { transform: translate3d(0, 0, 0) scale(0.65); opacity: 0; }
    16% { opacity: 0.92; }
    50% { transform: translate3d(-22px, -44vh, 0) scale(1.20); opacity: 0.80; }
    85% { opacity: 0.44; }
    100% { transform: translate3d(18px, -90vh, 0) scale(0.82); opacity: 0; }
}
.fcb-vignette {
    position: absolute;
    inset: 0;
    z-index: 8;
    background: radial-gradient(
        ellipse at 50% 44%,
        transparent 44%,
        rgba(6, 8, 24, 0.56) 100%
    );
}
@media (max-width: 900px) {
    .px-planet {
        top: -6vh;
        right: -12vw;
        width: 260px;
        height: 260px;
    }
    .px-far, .px-spire-l, .px-spire-r {
        height: 52vh;
    }
}
</style>
</head>
<body>
<div class="fcb-cosmic-scene" aria-hidden="true">
    <div class="fcb-sky"></div>
    <div class="fcb-mood-purple"></div>
    <div class="fcb-mood-sunset"></div>

    <div class="fcb-px px-nebula">
        <svg class="fcb-nebula" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="fcbNeb1" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#1e3a8a" stop-opacity="0.48"/>
                    <stop offset="50%" stop-color="#4c1d95" stop-opacity="0.38"/>
                    <stop offset="100%" stop-color="#9d174d" stop-opacity="0.28"/>
                </linearGradient>
                <linearGradient id="fcbNeb2" x1="100%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#0e7490" stop-opacity="0.38"/>
                    <stop offset="55%" stop-color="#312e81" stop-opacity="0.32"/>
                    <stop offset="100%" stop-color="#581c87" stop-opacity="0.20"/>
                </linearGradient>
            </defs>
            <path d="M-40,120 Q280,220 460,520 Q680,820 1120,640 L1480,740 L1480,940 L-40,940 Z" fill="url(#fcbNeb1)"/>
            <path d="M360,-40 Q580,180 760,340 Q1060,580 1480,380 L1480,-40 Z" fill="url(#fcbNeb2)"/>
            <path d="M80,280 Q240,180 390,340 T690,460 T1180,380 L1180,680 L80,680 Z" fill="#3b2170" fill-opacity="0.28"/>
        </svg>
    </div>

    <div class="fcb-px px-glow">
        <div class="fcb-horizon-glow"></div>
    </div>

    <div class="fcb-px px-stars">
        <div class="fcb-stars">
            <span class="fcb-star" style="left:6%;top:11%;width:3px;height:3px;background:#ffffff;box-shadow:0 0 8px #bae6fd;animation-duration:2.6s;"></span>
            <span class="fcb-star" style="left:11%;top:23%;width:2.5px;height:2.5px;background:#a5f3fc;box-shadow:0 0 7px #22d3ee;animation-duration:3.4s;animation-delay:0.8s;"></span>
            <span class="fcb-star" style="left:15%;top:8%;width:2.5px;height:2.5px;background:#fda4af;box-shadow:0 0 7px #fb7185;animation-duration:2.9s;animation-delay:1.4s;"></span>
            <span class="fcb-star" style="left:21%;top:17%;width:4px;height:4px;background:#ffffff;box-shadow:0 0 11px #67e8f9;animation-duration:2.2s;animation-delay:0.3s;"></span>
            <span class="fcb-star" style="left:25%;top:31%;width:2.5px;height:2.5px;background:#e9d5ff;box-shadow:0 0 7px #c084fc;animation-duration:3.9s;animation-delay:1.9s;"></span>
            <span class="fcb-star" style="left:30%;top:9%;width:3px;height:3px;background:#e0f2fe;box-shadow:0 0 8px #38bdf8;animation-duration:3.1s;animation-delay:0.6s;"></span>
            <span class="fcb-star" style="left:34%;top:22%;width:2.5px;height:2.5px;background:#ffffff;box-shadow:0 0 7px #ffffff;animation-duration:2.5s;animation-delay:2.1s;"></span>
            <span class="fcb-star" style="left:38%;top:14%;width:3.5px;height:3.5px;background:#a5f3fc;box-shadow:0 0 9px #22d3ee;animation-duration:3.6s;animation-delay:1.1s;"></span>
            <span class="fcb-star" style="left:41%;top:36%;width:3px;height:3px;background:#fbcfe8;box-shadow:0 0 8px #f472b6;animation-duration:2.8s;animation-delay:0.4s;"></span>
            <span class="fcb-star" style="left:45%;top:6%;width:2.5px;height:2.5px;background:#ffffff;box-shadow:0 0 7px #bae6fd;animation-duration:3.3s;animation-delay:1.6s;"></span>
            <span class="fcb-star" style="left:48%;top:27%;width:4px;height:4px;background:#ffffff;box-shadow:0 0 11px #a5f3fc;animation-duration:2.4s;animation-delay:0.9s;"></span>
            <span class="fcb-star" style="left:51%;top:15%;width:2.5px;height:2.5px;background:#fed7aa;box-shadow:0 0 7px #fb923c;animation-duration:3.7s;animation-delay:2.3s;"></span>
            <span class="fcb-star" style="left:55%;top:39%;width:3px;height:3px;background:#e0f2fe;box-shadow:0 0 8px #38bdf8;animation-duration:2.7s;animation-delay:0.2s;"></span>
            <span class="fcb-star" style="left:58%;top:20%;width:2.5px;height:2.5px;background:#ffffff;box-shadow:0 0 7px #e9d5ff;animation-duration:3.2s;animation-delay:1.5s;"></span>
            <span class="fcb-star" style="left:62%;top:45%;width:3.5px;height:3.5px;background:#fda4af;box-shadow:0 0 9px #fb7185;animation-duration:2.9s;animation-delay:2.0s;"></span>
            <span class="fcb-star" style="left:66%;top:32%;width:2.5px;height:2.5px;background:#a5f3fc;box-shadow:0 0 8px #22d3ee;animation-duration:3.5s;animation-delay:0.7s;"></span>
            <span class="fcb-star" style="left:70%;top:48%;width:2.5px;height:2.5px;background:#ffffff;box-shadow:0 0 7px #bae6fd;animation-duration:2.6s;animation-delay:1.8s;"></span>
            <span class="fcb-star" style="left:74%;top:37%;width:3px;height:3px;background:#e9d5ff;box-shadow:0 0 8px #c084fc;animation-duration:4.1s;animation-delay:0.5s;"></span>
            <span class="fcb-star" style="left:82%;top:42%;width:2.5px;height:2.5px;background:#ffffff;box-shadow:0 0 7px #a5f3fc;animation-duration:2.8s;animation-delay:1.2s;"></span>
            <span class="fcb-star" style="left:88%;top:33%;width:3.5px;height:3.5px;background:#a5f3fc;box-shadow:0 0 10px #22d3ee;animation-duration:3.0s;animation-delay:2.4s;"></span>
            <span class="fcb-star" style="left:93%;top:14%;width:3px;height:3px;background:#ffffff;box-shadow:0 0 9px #bae6fd;animation-duration:2.3s;animation-delay:0.9s;"></span>
            <span class="fcb-star" style="left:96%;top:29%;width:2.5px;height:2.5px;background:#fbcfe8;box-shadow:0 0 7px #f472b6;animation-duration:3.4s;animation-delay:1.7s;"></span>
            <span class="fcb-star" style="left:28%;top:46%;width:2.5px;height:2.5px;background:#ffffff;box-shadow:0 0 7px #67e8f9;animation-duration:3.8s;animation-delay:0.4s;"></span>
            <span class="fcb-star" style="left:36%;top:51%;width:2.5px;height:2.5px;background:#fed7aa;box-shadow:0 0 7px #fb923c;animation-duration:2.9s;animation-delay:1.3s;"></span>
            <span class="fcb-star" style="left:19%;top:44%;width:3px;height:3px;background:#a5f3fc;box-shadow:0 0 8px #22d3ee;animation-duration:3.1s;animation-delay:2.2s;"></span>
            <span class="fcb-star" style="left:43%;top:42%;width:2.2px;height:2.2px;background:#ffffff;box-shadow:0 0 6px #ffffff;animation-duration:2.7s;animation-delay:1.0s;"></span>
            <span class="fcb-star" style="left:53%;top:52%;width:2.5px;height:2.5px;background:#f5d0fe;box-shadow:0 0 7px #e879f9;animation-duration:3.3s;animation-delay:0.6s;"></span>
            <span class="fcb-star" style="left:7%;top:35%;width:2.5px;height:2.5px;background:#bae6fd;box-shadow:0 0 7px #38bdf8;animation-duration:2.5s;animation-delay:1.6s;"></span>
        </div>
    </div>

    <div class="fcb-px px-meteors">
        <div class="fcb-meteors">
            <span class="fcb-meteor m1"></span>
            <span class="fcb-meteor m2"></span>
            <span class="fcb-meteor m3"></span>
        </div>
    </div>

    <div class="fcb-px px-planet">
        <div class="fcb-planet-wrap">
            <div class="fcb-planet-halo"></div>
            <svg class="fcb-planet-svg" viewBox="0 0 420 420" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <radialGradient id="fcbPBase" cx="24%" cy="66%" r="82%">
                        <stop offset="0%" stop-color="#e0f2fe"/>
                        <stop offset="22%" stop-color="#67e8f9"/>
                        <stop offset="48%" stop-color="#0ea5e9"/>
                        <stop offset="76%" stop-color="#2563eb"/>
                        <stop offset="100%" stop-color="#1e1b4b"/>
                    </radialGradient>
                    <radialGradient id="fcbPShade" cx="80%" cy="22%" r="72%">
                        <stop offset="0%" stop-color="#1e1b4b" stop-opacity="0.58"/>
                        <stop offset="55%" stop-color="#1e3a8a" stop-opacity="0.18"/>
                        <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
                    </radialGradient>
                    <clipPath id="fcbPClip">
                        <circle cx="210" cy="210" r="182"/>
                    </clipPath>
                </defs>
                <circle cx="210" cy="210" r="182" fill="url(#fcbPBase)"/>
                <g clip-path="url(#fcbPClip)">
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
                    <g class="fcb-planet-clouds" fill="#ecfeff" fill-opacity="0.24">
                        <ellipse cx="140" cy="158" rx="92" ry="12" transform="rotate(-12 140 158)"/>
                        <ellipse cx="250" cy="224" rx="112" ry="14" transform="rotate(-10 250 224)"/>
                        <ellipse cx="182" cy="306" rx="84" ry="10" transform="rotate(-14 182 306)"/>
                    </g>
                    <circle cx="210" cy="210" r="182" fill="url(#fcbPShade)"/>
                    <path d="M52,124 A180,180 0 0 0 184,386 A164,166 0 0 1 82,110 Z" fill="#cffafe" fill-opacity="0.54"/>
                </g>
                <circle cx="210" cy="210" r="182" fill="none" stroke="#67e8f9" stroke-opacity="0.52" stroke-width="2.5"/>
            </svg>
            <div class="fcb-orbit-tilt"><div class="fcb-orbit-spin"><span class="fcb-orbit-moon"></span></div></div>
        </div>
    </div>

    <div class="fcb-px px-far">
        <svg class="fcb-svg-fill" viewBox="0 0 1440 540" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="fcbFarSpire" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#4c1d95" stop-opacity="0.78"/>
                    <stop offset="100%" stop-color="#1e133b" stop-opacity="0.98"/>
                </linearGradient>
            </defs>
            <polygon points="0,540 0,340 82,318 148,376 234,344 304,398 370,322 418,292 444,358 492,390 572,340 606,240 634,268 656,198 678,292 710,368 790,346 832,276 858,320 916,382 1020,344 1094,284 1148,342 1244,316 1352,278 1440,328 1440,540" fill="url(#fcbFarSpire)"/>
            <polygon points="656,198 678,292 666,390 644,360" fill="#a21caf" fill-opacity="0.38"/>
            <polygon points="832,276 858,320 842,392 818,354" fill="#db2777" fill-opacity="0.34"/>
        </svg>
    </div>

    <div class="fcb-px px-grid">
        <div class="fcb-grid-plane"></div>
    </div>

    <div class="fcb-px px-shards">
        <div class="fcb-shards">
            <span class="fcb-shard fcb-sh-1"></span>
            <span class="fcb-shard fcb-sh-2"></span>
            <span class="fcb-shard fcb-sh-3"></span>
            <span class="fcb-shard fcb-sh-4"></span>
            <span class="fcb-shard fcb-sh-5"></span>
            <span class="fcb-shard fcb-sh-6"></span>
        </div>
    </div>

    <div class="fcb-px px-mist">
        <div class="fcb-mist"></div>
    </div>

    <div class="fcb-px px-ground">
        <svg class="fcb-svg-fill" viewBox="0 0 1440 220" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="fcbGroundG" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="#221740"/>
                    <stop offset="32%" stop-color="#5c2164"/>
                    <stop offset="56%" stop-color="#e05c76"/>
                    <stop offset="68%" stop-color="#fb923c"/>
                    <stop offset="86%" stop-color="#6b2564"/>
                    <stop offset="100%" stop-color="#1c1338"/>
                </linearGradient>
            </defs>
            <path d="M0,98 Q240,86 440,108 Q680,136 860,116 Q1060,88 1280,68 L1440,56 L1440,220 L0,220 Z" fill="url(#fcbGroundG)"/>
            <path d="M0,154 Q300,138 610,162 Q940,182 1440,134 L1440,220 L0,220 Z" fill="#14183a"/>
            <polygon points="310,118 358,104 388,122 332,130" fill="#3b1b54"/>
            <polygon points="590,142 642,130 684,146 626,154" fill="#6b215e"/>
            <polygon points="782,132 848,118 892,134 816,144" fill="#fdba74" fill-opacity="0.74"/>
        </svg>
    </div>

    <div class="fcb-px px-spire-l">
        <svg class="fcb-svg-fill" viewBox="0 0 420 620" preserveAspectRatio="xMinYMax meet" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="fcbSpireLG" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="#170e30"/>
                    <stop offset="68%" stop-color="#3b1754"/>
                    <stop offset="100%" stop-color="#c026d3"/>
                </linearGradient>
                <linearGradient id="fcbPodLG" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#38bdf8"/>
                    <stop offset="46%" stop-color="#0284c7"/>
                    <stop offset="100%" stop-color="#0c2a54"/>
                </linearGradient>
            </defs>
            <polygon points="18,620 42,418 58,292 78,214 90,118 106,42 124,108 148,186 172,276 204,352 248,478 272,620" fill="url(#fcbSpireLG)"/>
            <polygon points="106,42 124,108 148,186 134,306 106,246" fill="#e11d74" fill-opacity="0.66"/>
            <polygon points="134,306 172,276 204,352 178,430 144,392" fill="#f472b6" fill-opacity="0.58"/>
            <polygon points="42,418 90,296 122,420 82,530 18,540" fill="#120b28"/>
            <g>
                <path d="M-20,564 Q64,518 148,548 L194,592 L180,620 L-20,620 Z" fill="url(#fcbPodLG)"/>
                <path d="M12,554 Q76,528 134,552" fill="none" stroke="#a5f3fc" stroke-width="3.2" stroke-linecap="round"/>
                <ellipse cx="144" cy="588" rx="46" ry="26" fill="#0f254f" stroke="#38bdf8" stroke-width="2"/>
                <path d="M202,620 Q232,576 286,584 L322,620 Z" fill="#133a6e" stroke="#38bdf8" stroke-width="1.6"/>
            </g>
        </svg>
    </div>

    <div class="fcb-px px-spire-r">
        <svg class="fcb-svg-fill" viewBox="0 0 560 620" preserveAspectRatio="xMaxYMax meet" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="fcbSpireRG" x1="100%" y1="0%" x2="0%" y2="0%">
                    <stop offset="0%" stop-color="#180e32"/>
                    <stop offset="56%" stop-color="#4a1d5e"/>
                    <stop offset="100%" stop-color="#fb7185"/>
                </linearGradient>
                <linearGradient id="fcbPodRG" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="#38bdf8"/>
                    <stop offset="46%" stop-color="#0284c7"/>
                    <stop offset="100%" stop-color="#0c2a54"/>
                </linearGradient>
                <radialGradient id="fcbBeaconRG" cx="50%" cy="50%" r="50%">
                    <stop offset="0%" stop-color="#ffe4e6"/>
                    <stop offset="42%" stop-color="#fb7185"/>
                    <stop offset="78%" stop-color="#e11d48" stop-opacity="0.58"/>
                    <stop offset="100%" stop-color="#e11d48" stop-opacity="0"/>
                </radialGradient>
            </defs>
            <polygon points="280,620 304,486 328,358 348,266 382,196 416,244 448,312 488,426 532,516 560,564 560,620" fill="url(#fcbSpireRG)"/>
            <polygon points="348,266 382,196 392,296 356,392 328,358" fill="#fb923c" fill-opacity="0.60"/>
            <polygon points="328,358 356,392 342,494 304,486" fill="#f472b6" fill-opacity="0.56"/>
            <polygon points="416,244 448,312 488,426 450,492 404,380" fill="#1b1138"/>
            <polygon points="4,548 26,438 54,376 88,412 112,496 138,548" fill="#3a1752"/>
            <polygon points="26,438 54,376 62,448 28,494" fill="#fb7185" fill-opacity="0.66"/>
            <g>
                <path d="M164,620 Q178,538 266,516 Q362,498 424,562 L438,620 Z" fill="url(#fcbPodRG)"/>
                <path d="M196,552 Q268,514 356,532" fill="none" stroke="#a5f3fc" stroke-width="3.6" stroke-linecap="round"/>
                <path d="M164,578 Q138,544 154,514" fill="none" stroke="#0c4a6e" stroke-width="7" stroke-linecap="round"/>
                <ellipse cx="262" cy="554" rx="22" ry="12" transform="rotate(-14 262 554)" fill="#0c2548" stroke="#67e8f9" stroke-width="1.8"/>
                <rect x="314" y="544" width="38" height="22" rx="6" transform="rotate(14 314 544)" fill="#0f2854" stroke="#38bdf8" stroke-width="1.6"/>
                <path d="M394,620 L398,568 Q460,554 516,574 L560,620 Z" fill="#153c6e" stroke="#38bdf8" stroke-width="1.8"/>
                <circle cx="484" cy="596" r="16" fill="#091a3b" stroke="#67e8f9" stroke-width="2"/>
                <g class="fcb-beacon">
                    <circle cx="216" cy="592" r="24" fill="url(#fcbBeaconRG)"/>
                    <circle cx="216" cy="592" r="7" fill="#ffe4e6"/>
                </g>
                <g class="fcb-beacon b2">
                    <circle cx="266" cy="594" r="22" fill="url(#fcbBeaconRG)"/>
                    <circle cx="266" cy="594" r="6" fill="#ffe4e6"/>
                </g>
            </g>
        </svg>
    </div>

    <div class="fcb-px px-spores">
        <div class="fcb-spores">
            <span class="fcb-spore sa" style="left:8%;width:6px;height:6px;background:#67e8f9;box-shadow:0 0 12px #22d3ee;animation-duration:10.5s;animation-delay:0s;"></span>
            <span class="fcb-spore sb" style="left:16%;width:5px;height:5px;background:#f472b6;box-shadow:0 0 11px #ec4899;animation-duration:12.2s;animation-delay:1.8s;"></span>
            <span class="fcb-spore sa" style="left:24%;width:4px;height:4px;background:#ecfeff;box-shadow:0 0 9px #67e8f9;animation-duration:11.6s;animation-delay:3.1s;"></span>
            <span class="fcb-spore sb" style="left:33%;width:5px;height:5px;background:#fdba74;box-shadow:0 0 11px #fb923c;animation-duration:9.8s;animation-delay:0.9s;"></span>
            <span class="fcb-spore sa" style="left:41%;width:6px;height:6px;background:#a5f3fc;box-shadow:0 0 12px #0ea5e9;animation-duration:13.0s;animation-delay:2.4s;"></span>
            <span class="fcb-spore sb" style="left:49%;width:5px;height:5px;background:#fda4af;box-shadow:0 0 11px #f43f5e;animation-duration:10.8s;animation-delay:4.2s;"></span>
            <span class="fcb-spore sa" style="left:57%;width:6px;height:6px;background:#67e8f9;box-shadow:0 0 12px #22d3ee;animation-duration:11.2s;animation-delay:1.3s;"></span>
            <span class="fcb-spore sb" style="left:65%;width:4.5px;height:4.5px;background:#fef3c7;box-shadow:0 0 10px #fb923c;animation-duration:9.4s;animation-delay:3.6s;"></span>
            <span class="fcb-spore sa" style="left:72%;width:6px;height:6px;background:#f9a8d4;box-shadow:0 0 12px #ec4899;animation-duration:12.6s;animation-delay:0.5s;"></span>
            <span class="fcb-spore sb" style="left:79%;width:5px;height:5px;background:#a5f3fc;box-shadow:0 0 11px #38bdf8;animation-duration:10.2s;animation-delay:2.8s;"></span>
            <span class="fcb-spore sa" style="left:86%;width:7px;height:7px;background:#67e8f9;box-shadow:0 0 14px #22d3ee;animation-duration:11.8s;animation-delay:1.6s;"></span>
            <span class="fcb-spore sb" style="left:92%;width:5px;height:5px;background:#fda4af;box-shadow:0 0 11px #fb7185;animation-duration:13.4s;animation-delay:3.9s;"></span>
        </div>
    </div>

    <div class="fcb-vignette"></div>
</div>

<script>
(function () {
    const SHOW_PROGRESS = __SHOW_PROGRESS__;
    const SHOW_HUD = __SHOW_HUD__;
    const REVEAL_CARDS = __REVEAL_CARDS__;

    try {
        if (window.frameElement) {
            window.frameElement.style.cssText =
                "position: fixed; top: 0; left: 0; width: 100vw; height: 100vh; z-index: 0; pointer-events: none; border: none; background: transparent;";
        }
    } catch (e) {}

    let parentWin = window;
    let parentDoc = document;
    let sameOrigin = false;
    try {
        if (window.parent && window.parent.document) {
            parentWin = window.parent;
            parentDoc = window.parent.document;
            sameOrigin = true;
        }
    } catch (e) {
        parentWin = window;
        parentDoc = document;
        sameOrigin = false;
    }

    if (sameOrigin && typeof parentWin.__FCB_PARALLAX_CLEANUP__ === "function") {
        try { parentWin.__FCB_PARALLAX_CLEANUP__(); } catch (e) {}
    }

    const q = (sel) => document.querySelector(sel);
    const L = {
        purple:  q(".fcb-mood-purple"),
        sunset:  q(".fcb-mood-sunset"),
        nebula:  q(".px-nebula"),
        glow:    q(".px-glow"),
        stars:   q(".px-stars"),
        meteors: q(".px-meteors"),
        planet:  q(".px-planet"),
        orbit:   q(".fcb-orbit-tilt"),
        far:     q(".px-far"),
        gridWrap:q(".px-grid"),
        grid:    q(".fcb-grid-plane"),
        mist:    q(".px-mist"),
        shards:  q(".px-shards"),
        ground:  q(".px-ground"),
        spireL:  q(".px-spire-l"),
        spireR:  q(".px-spire-r"),
        spores:  q(".px-spores"),
    };

    // Thanh tiến độ neon ở mép trên + nhãn độ sâu nhỏ góc trên trái
    let barEl = null;
    let hudEl = null;
    if (sameOrigin && parentDoc.body) {
        if (SHOW_PROGRESS) {
            try {
                barEl = parentDoc.getElementById("fcb-scroll-bar");
                if (!barEl) {
                    barEl = parentDoc.createElement("div");
                    barEl.id = "fcb-scroll-bar";
                    parentDoc.body.appendChild(barEl);
                }
                barEl.style.cssText = [
                    "position:fixed",
                    "top:0",
                    "left:0",
                    "width:100%",
                    "height:4px",
                    "z-index:999990",
                    "pointer-events:none",
                    "transform-origin:left center",
                    "transform:scaleX(0.03)",
                    "background:linear-gradient(90deg,#22d3ee 0%,#a855f7 45%,#f472b6 76%,#fb923c 100%)",
                    "box-shadow:0 0 14px rgba(34,211,238,0.9),0 0 24px rgba(244,114,182,0.6)"
                ].join(";");
            } catch (e) { barEl = null; }
        }
        if (SHOW_HUD) {
            try {
                hudEl = parentDoc.getElementById("fcb-depth-hud");
                if (!hudEl) {
                    hudEl = parentDoc.createElement("div");
                    hudEl.id = "fcb-depth-hud";
                    parentDoc.body.appendChild(hudEl);
                }
                hudEl.style.cssText = [
                    "position:fixed",
                    "top:10px",
                    "left:14px",
                    "z-index:999989",
                    "pointer-events:none",
                    "padding:4px 11px",
                    "border-radius:999px",
                    "background:rgba(9,13,38,0.72)",
                    "border:1px solid rgba(56,189,248,0.62)",
                    "box-shadow:0 0 14px rgba(34,211,238,0.28)",
                    "color:#cffafe",
                    "font:700 10.5px/1.2 'JetBrains Mono',monospace",
                    "letter-spacing:1.2px",
                    "text-transform:uppercase",
                    "backdrop-filter:blur(6px)"
                ].join(";");
                hudEl.textContent = "SECTOR 01 • DEPTH 00%";
            } catch (e) { hudEl = null; }
        }
    }

    let maxScroll = 0;
    let targetP = 0;      // tỉ lệ cuộn 0 → 1
    let currentP = 0;
    let virtualP = 0;     // fallback khi trang ngắn không có thanh cuộn
    let targetMX = 0;
    let targetMY = 0;
    let currentMX = 0;
    let currentMY = 0;
    let lastP = 0;
    let smoothVel = 0;
    let rafId = null;
    let pollTimer = null;
    let dead = false;
    let io = null;

    function detectScroll() {
        if (!sameOrigin) {
            const m = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
            maxScroll = m;
            if (m > 20) targetP = Math.max(0, Math.min(1, (window.scrollY || 0) / m));
            return;
        }
        let bestTop = 0;
        let bestMax = 0;
        const cands = parentDoc.querySelectorAll(
            'section[data-testid="stMain"], [data-testid="stMain"], section.main, [data-testid="stAppViewContainer"], .stApp'
        );
        for (let i = 0; i < cands.length; i++) {
            const el = cands[i];
            const m = el.scrollHeight - el.clientHeight;
            if (m > bestMax && el.clientHeight > 120) {
                const ov = parentWin.getComputedStyle(el).overflowY;
                if (ov === "auto" || ov === "scroll" || ov === "overlay") {
                    bestMax = m;
                    bestTop = el.scrollTop || 0;
                }
            }
        }
        const docEl = parentDoc.scrollingElement || parentDoc.documentElement;
        if (docEl) {
            const dm = docEl.scrollHeight - docEl.clientHeight;
            if (dm > bestMax) {
                bestMax = dm;
                bestTop = parentWin.scrollY || docEl.scrollTop || 0;
            }
        }
        maxScroll = Math.max(0, bestMax);
        if (maxScroll > 20) {
            targetP = Math.max(0, Math.min(1, bestTop / maxScroll));
        } else {
            targetP = virtualP;
        }
    }

    function onScroll() {
        if (dead) return;
        detectScroll();
    }

    function onWheel(ev) {
        if (dead) return;
        // Nếu trang ngắn không cuộn được nhiều, lăn chuột vẫn zoom chiều sâu không gian
        if (maxScroll <= 20) {
            virtualP = Math.max(0, Math.min(1, virtualP + ev.deltaY * 0.0009));
            targetP = virtualP;
        } else {
            setTimeout(detectScroll, 0);
        }
    }

    function onMouseMove(ev) {
        if (dead) return;
        const w = parentWin.innerWidth || window.innerWidth || 1;
        const h = parentWin.innerHeight || window.innerHeight || 1;
        targetMX = (ev.clientX / w - 0.5) * 2;
        targetMY = (ev.clientY / h - 0.5) * 2;
    }

    function onMouseLeave() {
        targetMX = 0;
        targetMY = 0;
    }

    // Gắn hiệu ứng trượt nhẹ cho các khung nội dung trong game khi cuộn tới (không bao giờ ẩn mất nút)
    function initCardReveal() {
        if (!REVEAL_CARDS || !sameOrigin || !("IntersectionObserver" in parentWin)) return;
        try {
            io = new parentWin.IntersectionObserver((entries) => {
                entries.forEach((en) => {
                    if (!en.isIntersecting) return;
                    const el = en.target;
                    if (el.dataset.fcbRevealed) return;
                    el.dataset.fcbRevealed = "1";
                    if (typeof el.animate === "function") {
                        el.animate(
                            [
                                { transform: "translate3d(0, 24px, 0) scale(0.985)", filter: "brightness(0.86)" },
                                { transform: "translate3d(0, 0, 0) scale(1)", filter: "brightness(1)" }
                            ],
                            { duration: 480, easing: "cubic-bezier(0.22, 1, 0.36, 1)" }
                        );
                    }
                    io.unobserve(el);
                });
            }, { threshold: 0.08 });

            const blocks = parentDoc.querySelectorAll(
                '[data-testid="stHorizontalBlock"], [data-testid="stExpander"]'
            );
            blocks.forEach((el) => {
                if (el.dataset.fcbSeen) return;
                if (el.querySelector && el.querySelector("iframe")) return;
                if (parentWin.getComputedStyle(el).position === "fixed") return;
                el.dataset.fcbSeen = "1";
                io.observe(el);
            });
        } catch (e) {}
    }

    function applyTransforms(k, mx, my, vel) {
        // Bầu trời biến hình 3 tông màu: Cyan Đêm → Tím Hồng → Cam Đào
        const pPurple = Math.max(0, Math.min(1, k * 2.1));
        const pSunset = Math.max(0, Math.min(1, (k - 0.38) * 1.65));
        if (L.purple) L.purple.style.opacity = (pPurple * (1 - pSunset * 0.65)).toFixed(3);
        if (L.sunset) L.sunset.style.opacity = pSunset.toFixed(3);

        // Chiều sâu rõ rệt trên từng lớp
        if (L.stars) {
            L.stars.style.transform =
                `translate3d(${(-mx * 26).toFixed(1)}px, ${(-k * 130 - my * 18).toFixed(1)}px, 0) scale(${(1 + k * 0.24).toFixed(3)})`;
        }
        if (L.meteors) {
            L.meteors.style.transform =
                `translate3d(${(-mx * 34).toFixed(1)}px, ${(-k * 165 - my * 22).toFixed(1)}px, 0)`;
        }
        if (L.nebula) {
            L.nebula.style.transform =
                `translate3d(${(-mx * 38).toFixed(1)}px, ${(-k * 160 - my * 24).toFixed(1)}px, 0) scale(${(1 + k * 0.22).toFixed(3)})`;
        }
        if (L.glow) {
            L.glow.style.transform =
                `translate3d(${(-mx * 24).toFixed(1)}px, ${(-k * 115 - my * 14).toFixed(1)}px, 0) scale(${(1 + k * 0.42).toFixed(3)})`;
            L.glow.style.opacity = (0.75 + k * 0.25).toFixed(3);
        }
        if (L.planet) {
            L.planet.style.transform =
                `translate3d(${(-k * 120 - mx * 46).toFixed(1)}px, ${(k * 260 - my * 32).toFixed(1)}px, 0) scale(${(1 + k * 0.36).toFixed(3)}) rotate(${(k * 24).toFixed(1)}deg)`;
        }
        if (L.orbit) {
            L.orbit.style.transform =
                `perspective(900px) rotateX(${(74 - k * 42 + my * 9).toFixed(1)}deg) rotateY(${(-18 + k * 44 + mx * 12).toFixed(1)}deg)`;
        }
        if (L.far) {
            L.far.style.transform =
                `translate3d(${(-mx * 32).toFixed(1)}px, ${(-k * 85 - my * 12).toFixed(1)}px, 0) scale(${(1 + k * 0.18).toFixed(3)})`;
        }
        if (L.grid) {
            L.grid.style.backgroundPosition = `0px ${(k * 420).toFixed(1)}px`;
        }
        if (L.gridWrap) {
            L.gridWrap.style.opacity = (0.26 + k * 0.42).toFixed(3);
        }
        if (L.mist) {
            L.mist.style.transform =
                `translate3d(${(-mx * 44).toFixed(1)}px, ${(-k * 140 - my * 18).toFixed(1)}px, 0) scaleX(${(1 + k * 0.32).toFixed(3)})`;
        }
        if (L.ground) {
            L.ground.style.transform =
                `translate3d(${(-mx * 36).toFixed(1)}px, ${(-k * 52 - my * 12).toFixed(1)}px, 0) scale(${(1 + k * 0.12).toFixed(3)})`;
        }
        // Hai vách đá hẻm núi tách sang 2 bên như bay xuyên không gian
        if (L.spireL) {
            L.spireL.style.transform =
                `translate3d(${(-k * 145 - mx * 58).toFixed(1)}px, ${(-k * 55 - my * 18).toFixed(1)}px, 0) scale(${(1 + k * 0.28).toFixed(3)})`;
        }
        if (L.spireR) {
            L.spireR.style.transform =
                `translate3d(${(k * 145 - mx * 58).toFixed(1)}px, ${(-k * 55 - my * 18).toFixed(1)}px, 0) scale(${(1 + k * 0.28).toFixed(3)})`;
        }
        if (L.shards) {
            L.shards.style.transform =
                `translate3d(${(-mx * 68).toFixed(1)}px, ${(-k * 270 - my * 28).toFixed(1)}px, 0) scale(${(1 + k * 0.16).toFixed(3)})`;
        }
        if (L.spores) {
            const stretch = 1 + Math.min(0.65, Math.abs(vel) * 18);
            L.spores.style.transform =
                `translate3d(${(-mx * 74).toFixed(1)}px, ${(-k * 310 - my * 32).toFixed(1)}px, 0) scaleY(${stretch.toFixed(3)})`;
        }

        if (barEl) {
            barEl.style.transform = `scaleX(${Math.max(0.03, k).toFixed(4)})`;
        }
        if (hudEl) {
            const pct = Math.round(k * 100);
            const sec = k < 0.34 ? "01" : (k < 0.67 ? "02" : "03");
            hudEl.textContent = `SECTOR ${sec} • DEPTH ${String(pct).padStart(2, "0")}%`;
        }
    }

    function tick() {
        if (dead) return;
        currentP += (targetP - currentP) * 0.12;
        currentMX += (targetMX - currentMX) * 0.08;
        currentMY += (targetMY - currentMY) * 0.08;

        const rawVel = currentP - lastP;
        lastP = currentP;
        smoothVel += (rawVel - smoothVel) * 0.2;

        applyTransforms(currentP, currentMX, currentMY, smoothVel);
        rafId = requestAnimationFrame(tick);
    }

    function cleanup() {
        if (dead) return;
        dead = true;
        if (rafId) cancelAnimationFrame(rafId);
        if (pollTimer) clearInterval(pollTimer);
        if (io) try { io.disconnect(); } catch (e) {}
        try {
            parentDoc.removeEventListener("scroll", onScroll, true);
            parentWin.removeEventListener("wheel", onWheel);
            parentWin.removeEventListener("mousemove", onMouseMove);
            parentDoc.removeEventListener("mouseleave", onMouseLeave);
            parentWin.removeEventListener("resize", onScroll);
        } catch (e) {}
    }

    try {
        parentDoc.addEventListener("scroll", onScroll, { capture: true, passive: true });
        parentWin.addEventListener("wheel", onWheel, { passive: true });
        parentWin.addEventListener("mousemove", onMouseMove, { passive: true });
        parentDoc.addEventListener("mouseleave", onMouseLeave, { passive: true });
        parentWin.addEventListener("resize", onScroll, { passive: true });
        window.addEventListener("beforeunload", cleanup);
        if (sameOrigin) parentWin.__FCB_PARALLAX_CLEANUP__ = cleanup;
    } catch (e) {}

    detectScroll();
    initCardReveal();
    pollTimer = setInterval(() => {
        detectScroll();
        initCardReveal();
    }, 800);
    rafId = requestAnimationFrame(tick);
})();
</script>
</body>
</html>
"""


def inject_cosmic_bg(show_progress=True, show_hud=True, reveal_cards=True):
    """Chèn nền hành tinh vũ trụ Scroll-Craft V2 (parallax mạnh + đổi màu trời + trượt thẻ)."""
    html_code = (
        FULL_COSMIC_HTML
        .replace("__SHOW_PROGRESS__", "true" if show_progress else "false")
        .replace("__SHOW_HUD__", "true" if show_hud else "false")
        .replace("__REVEAL_CARDS__", "true" if reveal_cards else "false")
    )
    components.html(html_code, height=0)
