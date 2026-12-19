import os
import re
import html
import streamlit as st
from supabase import create_client

INTERNAL_EMAIL_DOMAIN = "fincity2077.app"

AUTH_PAGE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=JetBrains+Mono:wght@600;700&family=Nunito:wght@600;700;800&display=swap');

html, body {
    margin: 0 !important;
    padding: 0 !important;
    background: #1b0b2d !important;
    overflow-x: hidden !important;
    overscroll-behavior: none !important;
}
.stApp {
    margin: 0 !important;
    padding: 0 !important;
    min-height: 100vh !important;
    background: #1b0b2d !important;
    overflow-x: hidden !important;
    overscroll-behavior: none !important;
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

header[data-testid="stHeader"],
header,
#MainMenu,
footer,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"] {
    display: none !important;
    height: 0 !important;
    min-height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    visibility: hidden !important;
}

[data-testid="stMainBlockContainer"],
.block-container,
section.main .block-container {
    position: relative !important;
    z-index: 2 !important;
    max-width: 1240px !important;
    min-height: 100vh !important;
    margin: 0 auto !important;
    padding: 0.7rem 1.4rem 3.1rem 1.4rem !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
}

[data-testid="stVerticalBlock"] {
    gap: 0.45rem !important;
}

div[data-testid="stElementContainer"]:has(.fin-scene),
div.element-container:has(.fin-scene) {
    position: fixed !important;
    top: 0 !important;
    left: 0 !important;
    width: 0 !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
    z-index: 0 !important;
    overflow: visible !important;
}

div[data-testid="stElementContainer"]:has(.fin-auth-ticker),
div.element-container:has(.fin-auth-ticker) {
    position: fixed !important;
    bottom: 0 !important;
    left: 0 !important;
    width: 0 !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    border: none !important;
    z-index: 25 !important;
    overflow: visible !important;
}

.fin-scene {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    z-index: 0;
    pointer-events: none;
    overflow: hidden;
    background-color: #1b0b2d;
}
.fp-sky {
    position: absolute;
    inset: 0;
    z-index: 0;
    background: linear-gradient(
        180deg,
        #d849b4 0%,
        #ec6ea0 20%,
        #f7a082 40%,
        #fce09c 60%,
        #fff5c4 71%,
        #5a2763 75%,
        #1e0c33 100%
    );
}
.fp-stars {
    position: absolute;
    inset: 0 0 36vh 0;
    z-index: 1;
}
.fp-star {
    position: absolute;
    border-radius: 50%;
    background: #fffdf5;
    box-shadow: 0 0 6px rgba(255, 248, 214, 0.9);
    animation: fpTwinkle ease-in-out infinite alternate;
}
@keyframes fpTwinkle {
    0% { opacity: 0.28; transform: scale(0.75); }
    100% { opacity: 1; transform: scale(1.3); }
}
.fp-clouds {
    position: absolute;
    top: 0;
    left: -6%;
    width: 112%;
    height: 54vh;
    z-index: 1;
    opacity: 0.56;
    animation: fpCloudDrift 26s ease-in-out infinite alternate;
    will-change: transform;
}
@keyframes fpCloudDrift {
    0% { transform: translate3d(-1.5%, 0, 0); }
    100% { transform: translate3d(1.5%, -1%, 0); }
}
.fp-planet {
    position: absolute;
    z-index: 2;
    will-change: transform;
    animation: fpPlanetFloat 14s ease-in-out infinite;
}
.fp-planet svg {
    display: block;
    width: 100%;
    height: 100%;
    overflow: visible;
}
.fp-planet-lg {
    top: -6vh;
    left: 4vw;
    width: clamp(140px, 18.5vw, 275px);
    height: clamp(140px, 18.5vw, 275px);
    filter: drop-shadow(12px 10px 32px rgba(255, 232, 200, 0.55));
}
.fp-planet-sm {
    top: 6vh;
    right: 11vw;
    width: clamp(72px, 9.2vw, 138px);
    height: clamp(72px, 9.2vw, 138px);
    filter: drop-shadow(-8px 6px 22px rgba(255, 224, 196, 0.45));
    animation-duration: 18s;
    animation-delay: -5s;
}
@keyframes fpPlanetFloat {
    0%, 100% { transform: translate3d(0, 0, 0); }
    50% { transform: translate3d(0, -10px, 0); }
}
.fp-sun-wrap {
    position: absolute;
    left: 50%;
    bottom: 12vh;
    width: clamp(240px, 31vw, 440px);
    height: clamp(240px, 31vw, 440px);
    transform: translateX(-50%);
    border-radius: 50%;
    z-index: 2;
    background: radial-gradient(
        circle,
        rgba(255, 253, 240, 0.96) 0%,
        rgba(255, 244, 204, 0.62) 44%,
        rgba(255, 214, 158, 0.18) 64%,
        rgba(255, 214, 158, 0) 76%
    );
    animation: fpSunPulse 7s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
.fp-sun-disc {
    position: absolute;
    left: 50%;
    top: 50%;
    width: 60%;
    height: 60%;
    transform: translate(-50%, -50%);
    border-radius: 50%;
    background: radial-gradient(circle at 50% 42%, #ffffff 0%, #fffaf0 66%, #fdeec2 100%);
    box-shadow: 0 0 60px 16px rgba(255, 248, 214, 0.78);
}
@keyframes fpSunPulse {
    0% { transform: translateX(-50%) scale(0.97); opacity: 0.92; }
    100% { transform: translateX(-50%) scale(1.05); opacity: 1; }
}
.fp-mesas-far {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 26vh;
    width: 100%;
    height: 40vh;
    z-index: 3;
}
.fp-mist {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 22vh;
    height: 18vh;
    z-index: 3;
    background: radial-gradient(
        ellipse at 50% 72%,
        rgba(255, 246, 206, 0.72) 0%,
        rgba(249, 178, 154, 0.30) 42%,
        transparent 74%
    );
    filter: blur(18px);
}
.fp-monoliths-mid {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 26vh;
    width: 100%;
    height: 50vh;
    z-index: 4;
}
.fp-float-layer {
    position: absolute;
    inset: 0;
    z-index: 4;
    perspective: 900px;
    transform-style: preserve-3d;
}
.fp-float-rock {
    position: absolute;
    will-change: transform;
    filter: drop-shadow(0 16px 20px rgba(42, 12, 58, 0.38));
}
.fp-float-rock svg {
    display: block;
    width: 100%;
    height: 100%;
}
.fp-fr-left {
    left: 33vw;
    top: 18vh;
    width: clamp(82px, 9.2vw, 146px);
    animation: fpFloatA 8.5s ease-in-out infinite;
}
.fp-fr-left-sm {
    left: 44vw;
    top: 19vh;
    width: clamp(42px, 4.6vw, 72px);
    animation: fpFloatC 6.8s ease-in-out infinite -1.5s;
}
.fp-fr-right {
    left: 55.5vw;
    top: 19vh;
    width: clamp(124px, 14vw, 224px);
    animation: fpFloatB 10.5s ease-in-out infinite;
}
.fp-fr-right-sm {
    left: 68.5vw;
    top: 26vh;
    width: clamp(54px, 6.2vw, 96px);
    animation: fpFloatC 7.8s ease-in-out infinite -3.1s;
}
.fp-shard {
    position: absolute;
    background: linear-gradient(155deg, #b84f84 0%, #561f5e 65%, #321044 100%);
    clip-path: polygon(18% 8%, 84% 18%, 96% 64%, 56% 96%, 10% 72%);
    will-change: transform;
}
.fp-sh-1 { left: 25vw; top: 24vh; width: 14px; height: 14px; animation: fpFloatC 6.2s ease-in-out infinite -0.4s; }
.fp-sh-2 { left: 30vw; top: 17vh; width: 10px; height: 12px; animation: fpFloatA 7.4s ease-in-out infinite -2.2s; }
.fp-sh-3 { left: 39vw; top: 14vh; width: 16px; height: 15px; animation: fpFloatB 8.1s ease-in-out infinite -1.1s; }
.fp-sh-4 { left: 48.5vw; top: 26vh; width: 11px; height: 10px; animation: fpFloatC 5.9s ease-in-out infinite -3.6s; }
.fp-sh-5 { left: 53vw; top: 30vh; width: 15px; height: 13px; animation: fpFloatA 6.9s ease-in-out infinite -0.9s; }
.fp-sh-6 { left: 61vw; top: 13vh; width: 12px; height: 11px; animation: fpFloatB 7.6s ease-in-out infinite -2.7s; }
.fp-sh-7 { left: 74vw; top: 21vh; width: 18px; height: 15px; animation: fpFloatA 8.8s ease-in-out infinite -1.8s; }
.fp-sh-8 { left: 78vw; top: 32vh; width: 12px; height: 12px; animation: fpFloatC 6.5s ease-in-out infinite -4.1s; }
.fp-sh-9 { left: 82vw; top: 27vh; width: 9px; height: 10px; animation: fpFloatB 7.1s ease-in-out infinite -0.5s; }
.fp-sh-10 { left: 21vw; top: 32vh; width: 13px; height: 11px; animation: fpFloatB 8.4s ease-in-out infinite -3.0s; }
@keyframes fpFloatA {
    0%, 100% { transform: translate3d(0, 0, 0) rotateX(4deg) rotateY(-6deg) rotateZ(-1.5deg); }
    50% { transform: translate3d(0, -16px, 24px) rotateX(-2deg) rotateY(8deg) rotateZ(2deg); }
}
@keyframes fpFloatB {
    0%, 100% { transform: translate3d(0, 0, 0) rotateX(5deg) rotateY(7deg) rotateZ(1deg); }
    50% { transform: translate3d(6px, -20px, 28px) rotateX(-3deg) rotateY(-5deg) rotateZ(-1.8deg); }
}
@keyframes fpFloatC {
    0%, 100% { transform: translate3d(0, 0, 0) rotateZ(0deg); }
    50% { transform: translate3d(-5px, -12px, 16px) rotateZ(6deg); }
}
.fp-ground-wrap {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 27.5vh;
    z-index: 5;
    overflow: hidden;
    perspective: 420px;
    perspective-origin: 50% 0%;
    background: linear-gradient(180deg, #7c3c72 0%, #4b225a 32%, #29123e 72%, #180929 100%);
    border-top: 1px solid rgba(255, 224, 180, 0.34);
}
.fp-ground-3d {
    position: absolute;
    left: -120%;
    right: -120%;
    bottom: 0;
    height: 300%;
    transform-origin: 50% 100%;
    transform: rotateX(69deg);
    background-image:
        linear-gradient(to right, rgba(249, 168, 212, 0.14) 2px, transparent 2px),
        linear-gradient(to bottom, rgba(253, 224, 71, 0.11) 2px, transparent 2px);
    background-size: 120px 72px;
    animation: fpFloorGlide 9s linear infinite;
    z-index: 1;
    will-change: background-position;
}
@keyframes fpFloorGlide {
    0% { background-position: 0px 0px; }
    100% { background-position: 0px 72px; }
}
.fp-ground-svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 2;
}
.fp-pool-anim {
    animation: fpPoolPulse 4.2s ease-in-out infinite alternate;
    transform-box: fill-box;
    transform-origin: center;
}
.fp-pool-anim.d2 { animation-delay: -1.4s; }
.fp-pool-anim.d3 { animation-delay: -2.6s; }
@keyframes fpPoolPulse {
    0% { opacity: 0.80; transform: scale(0.95); }
    100% { opacity: 1; transform: scale(1.06); }
}
.fp-fg-wrap {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    width: 100%;
    height: 52vh;
    z-index: 6;
}
.fp-embers {
    position: absolute;
    inset: 0;
    z-index: 7;
    overflow: hidden;
}
.fp-ember {
    position: absolute;
    bottom: 4vh;
    border-radius: 50%;
    opacity: 0;
    animation: fpEmberRise linear infinite;
    will-change: transform, opacity;
}
@keyframes fpEmberRise {
    0% { transform: translate3d(0, 0, 0) scale(0.7); opacity: 0; }
    18% { opacity: 0.92; }
    82% { opacity: 0.56; }
    100% { transform: translate3d(18px, -86vh, 0) scale(1.15); opacity: 0; }
}
.fp-vignette {
    position: absolute;
    inset: 0;
    z-index: 8;
    background: radial-gradient(
        ellipse at 50% 48%,
        transparent 44%,
        rgba(22, 6, 38, 0.44) 100%
    );
}
@media (max-width: 900px) {
    .fp-planet-lg { left: -4vw; top: -3vh; }
    .fp-planet-sm { right: 3vw; top: 7vh; }
    .fp-fr-left { left: 16vw; top: 20vh; }
    .fp-fr-right { left: 54vw; top: 22vh; }
    .fp-fr-right-sm { left: 74vw; top: 28vh; }
}
@media (prefers-reduced-motion: reduce) {
    .fin-scene * {
        animation: none !important;
    }
}

.stApp [data-testid="stHorizontalBlock"],
.fin-auth-nav,
.fin-hud-dock {
    position: relative !important;
    z-index: 5 !important;
}

.fin-auth-nav {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 16px !important;
    padding: 9px 22px !important;
    margin: 0 0 10px 0 !important;
    border: 1px solid rgba(192, 132, 252, 0.38) !important;
    border-bottom: 1.5px solid rgba(0, 229, 255, 0.58) !important;
    background: linear-gradient(90deg, rgba(16, 4, 46, 0.86) 0%, rgba(44, 8, 92, 0.74) 50%, rgba(10, 16, 48, 0.86) 100%) !important;
    backdrop-filter: blur(12px) !important;
    border-radius: 14px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.48), 0 0 20px rgba(0, 229, 255, 0.16) !important;
    font-family: 'Chakra Petch', sans-serif !important;
}
.fin-nav-links {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 20px !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 1.2px !important;
    color: #38bdf8 !important;
    text-transform: uppercase !important;
}
.fin-nav-brand {
    color: #f5d0fe !important;
    font-size: 14.5px !important;
    letter-spacing: 1.8px !important;
    text-shadow: 0 0 12px rgba(255, 43, 214, 0.7) !important;
}
.fin-nav-pill {
    display: inline-flex !important;
    align-items: center !important;
    gap: 7px !important;
    background: #ffffff !important;
    color: #2e1065 !important;
    padding: 4px 14px !important;
    border-radius: 999px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    box-shadow: 0 0 16px rgba(0, 229, 255, 0.48) !important;
    white-space: nowrap !important;
    flex-shrink: 0 !important;
}
.fin-live-dot {
    display: inline-block !important;
    width: 8px !important;
    height: 8px !important;
    border-radius: 50% !important;
    background: #10b981 !important;
    box-shadow: 0 0 8px #10b981 !important;
    animation: finLiveBlink 1.5s ease-in-out infinite !important;
}
@keyframes finLiveBlink {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.45; transform: scale(0.8); }
}

.fin-console-stage {
    position: relative !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    padding-top: 2px !important;
}
.fin-console-3d-wrap {
    position: relative !important;
    width: 100% !important;
    max-width: 485px !important;
    perspective: 1100px !important;
}
.fin-console-float {
    width: 100% !important;
    transform-style: preserve-3d !important;
    animation: finConsole3D 6.2s ease-in-out infinite !important;
    filter: drop-shadow(0 20px 24px rgba(0, 0, 0, 0.72)) drop-shadow(0 0 26px rgba(192, 38, 211, 0.48)) !important;
}
@keyframes finConsole3D {
    0%, 100% { transform: translateY(0px) rotateY(10deg) rotateX(6deg) rotateZ(-4deg); }
    50% { transform: translateY(-11px) rotateY(-6deg) rotateX(2deg) rotateZ(-1deg); }
}
.fin-holo-badge {
    position: absolute !important;
    padding: 4px 11px !important;
    border-radius: 999px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 10px !important;
    font-weight: 700 !important;
    letter-spacing: 0.5px !important;
    backdrop-filter: blur(8px) !important;
    z-index: 4 !important;
    white-space: nowrap !important;
}
.fin-holo-badge.b1 {
    top: 8px;
    left: 2px;
    background: rgba(8, 16, 44, 0.82);
    border: 1.5px solid #00e5ff;
    color: #67e8f9;
    box-shadow: 0 0 14px rgba(0, 229, 255, 0.45);
    animation: finBadgeFloat 4.2s ease-in-out infinite;
}
.fin-holo-badge.b2 {
    top: 24px;
    right: -4px;
    background: rgba(16, 36, 32, 0.82);
    border: 1.5px solid #10b981;
    color: #6ee7b7;
    box-shadow: 0 0 14px rgba(16, 185, 129, 0.45);
    animation: finBadgeFloat 5s ease-in-out infinite reverse;
}
.fin-holo-badge.b3 {
    bottom: 20px;
    right: 8px;
    background: rgba(46, 8, 68, 0.82);
    border: 1.5px solid #ff2bd6;
    color: #f5d0fe;
    box-shadow: 0 0 14px rgba(255, 43, 214, 0.45);
    animation: finBadgeFloat 4.6s ease-in-out infinite;
}
@keyframes finBadgeFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-7px); }
}

.fin-chart-line {
    stroke-dasharray: 420;
    stroke-dashoffset: 0;
    animation: finChartDraw 3.4s ease-in-out infinite;
}
@keyframes finChartDraw {
    0% { stroke-dashoffset: 420; opacity: 0.75; }
    45% { stroke-dashoffset: 0; opacity: 1; }
    85% { stroke-dashoffset: 0; opacity: 1; }
    100% { stroke-dashoffset: -420; opacity: 0.6; }
}
.fin-screen-scan {
    animation: finScanSweep 4.8s ease-in-out infinite;
}
@keyframes finScanSweep {
    0% { transform: translateX(-110px); opacity: 0; }
    20% { opacity: 0.14; }
    80% { opacity: 0.12; }
    100% { transform: translateX(300px); opacity: 0; }
}

.fin-pedestal {
    position: relative !important;
    width: 100% !important;
    max-width: 430px !important;
    height: 36px !important;
    margin-top: -8px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    perspective: 500px !important;
}
.fin-ring {
    position: absolute !important;
    border-radius: 50% !important;
    transform: rotateX(74deg) !important;
}
.fin-ring.r1 {
    width: 390px;
    height: 112px;
    border: 2.5px solid #00e5ff;
    box-shadow: 0 0 22px rgba(0, 229, 255, 0.85), inset 0 0 24px rgba(255, 43, 214, 0.5);
    animation: finRingPulse 3.6s ease-in-out infinite;
}
.fin-ring.r2 {
    width: 280px;
    height: 78px;
    border: 2px dashed #ff2bd6;
    box-shadow: 0 0 18px rgba(255, 43, 214, 0.72);
    animation: finRingSpin 10s linear infinite;
}
@keyframes finRingPulse {
    0%, 100% { opacity: 0.82; transform: rotateX(74deg) scale(1); }
    50% { opacity: 1; transform: rotateX(74deg) scale(1.05); }
}
@keyframes finRingSpin {
    0% { transform: rotateX(74deg) rotateZ(0deg); }
    100% { transform: rotateX(74deg) rotateZ(360deg); }
}

.fin-hero-tagline {
    max-width: 500px !important;
    margin-top: 8px !important;
    padding: 6px 16px !important;
    background: rgba(12, 3, 36, 0.58) !important;
    border: 1px solid rgba(192, 132, 252, 0.28) !important;
    border-radius: 999px !important;
    backdrop-filter: blur(8px) !important;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35) !important;
    text-align: center !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    line-height: 1.45 !important;
    font-weight: 700 !important;
    color: #f3e8ff !important;
    text-shadow: 0 0 12px rgba(192, 132, 252, 0.45) !important;
}

.stApp div[data-testid="stForm"] {
    border: 2.5px solid transparent !important;
    border-radius: 22px !important;
    padding: 22px 24px 18px 24px !important;
    background-image:
        linear-gradient(160deg, rgba(102, 12, 152, 0.86) 0%, rgba(48, 8, 98, 0.90) 54%, rgba(20, 6, 62, 0.94) 100%),
        linear-gradient(130deg, #ff2bd6 0%, #8b5cf6 48%, #00e5ff 100%) !important;
    background-origin: border-box !important;
    background-clip: padding-box, border-box !important;
    backdrop-filter: blur(18px) !important;
    box-shadow:
        -12px 0 36px rgba(255, 43, 214, 0.28),
        12px 0 36px rgba(0, 229, 255, 0.28),
        0 24px 60px rgba(0, 0, 0, 0.62) !important;
}

.fin-card-title {
    text-align: center !important;
    background: transparent !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 27px !important;
    font-weight: 700 !important;
    letter-spacing: 3px !important;
    color: #ffffff !important;
    margin: 0 0 3px 0 !important;
    text-shadow: 0 0 18px rgba(0, 229, 255, 0.55), 0 0 8px rgba(255, 43, 214, 0.45) !important;
}
.fin-card-sub {
    text-align: center !important;
    background: transparent !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    color: #e9d5ff !important;
    opacity: 0.9 !important;
    margin: 0 0 10px 0 !important;
}

.stApp div[data-testid="stForm"] [data-testid="stTextInput"] label,
.stApp div[data-testid="stForm"] [data-testid="stTextInput"] label p {
    color: #f3e8ff !important;
    background: transparent !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    text-align: left !important;
    font-style: normal !important;
    margin-bottom: 2px !important;
}

.stApp div[data-testid="stForm"] [data-testid="stTextInputRootElement"],
.stApp div[data-testid="stForm"] [data-baseweb="input"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border: 2px solid rgba(255, 255, 255, 0.96) !important;
    border-radius: 999px !important;
    min-height: 42px !important;
    height: 42px !important;
    overflow: hidden !important;
    padding: 0 6px 0 8px !important;
    box-shadow: 0 5px 18px rgba(5, 0, 22, 0.45), 0 0 12px rgba(0, 229, 255, 0.25) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    display: flex !important;
    align-items: center !important;
}
.stApp div[data-testid="stForm"] [data-baseweb="input"]:focus-within {
    border-color: #00e5ff !important;
    box-shadow: 0 0 0 3px rgba(0, 229, 255, 0.36), 0 0 22px rgba(255, 43, 214, 0.44) !important;
}

.stApp div[data-testid="stForm"] [data-baseweb="base-input"] {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    border-radius: 0 !important;
    flex: 1 1 auto !important;
}
.stApp div[data-testid="stForm"] input {
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    border-radius: 0 !important;
    outline: none !important;
    box-shadow: none !important;
    color: #190b3a !important;
    caret-color: #7e22ce !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    font-style: normal !important;
    text-align: left !important;
    padding: 0 10px 0 12px !important;
    height: 38px !important;
}
.stApp div[data-testid="stForm"] input::placeholder {
    color: #7c6aa6 !important;
    font-style: normal !important;
    font-weight: 600 !important;
    text-align: left !important;
    opacity: 1 !important;
}
.stApp div[data-testid="stForm"] input:-webkit-autofill {
    -webkit-text-fill-color: #190b3a !important;
    -webkit-box-shadow: 0 0 0 1000px #ffffff inset !important;
}

.stApp div[data-testid="stForm"] [data-baseweb="input"] button {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    border-radius: 50% !important;
    color: #6d28d9 !important;
    min-height: 30px !important;
    height: 30px !important;
    width: 32px !important;
    padding: 0 !important;
    margin: 0 4px 0 0 !important;
}
.stApp div[data-testid="stForm"] [data-baseweb="input"] button svg {
    fill: #6d28d9 !important;
    color: #6d28d9 !important;
}

.stApp div[data-testid="stFormSubmitButton"] {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
    margin-top: 10px !important;
}
.stApp div[data-testid="stFormSubmitButton"] > button {
    width: 82% !important;
    min-height: 44px !important;
    margin: 0 auto !important;
    border-radius: 999px !important;
    border: 2px solid #00e5ff !important;
    background: linear-gradient(90deg, #b815b8 0%, #5b21b6 48%, #0284c7 100%) !important;
    color: #ffffff !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 700 !important;
    font-size: 14.5px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    box-shadow: 0 0 24px rgba(0, 229, 255, 0.56), 0 0 16px rgba(255, 43, 214, 0.45) !important;
    transition: transform 0.16s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
}
.stApp div[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px) !important;
    border-color: #ffffff !important;
    box-shadow: 0 0 32px rgba(0, 229, 255, 0.85), 0 0 22px rgba(255, 43, 214, 0.72) !important;
}
.stApp div[data-testid="stFormSubmitButton"] > button p {
    color: #ffffff !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 700 !important;
    font-size: 14.5px !important;
    letter-spacing: 2px !important;
}

.fin-card-footer {
    text-align: center !important;
    background: transparent !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 11px !important;
    color: #ddd6fe !important;
    opacity: 0.82 !important;
    margin: 8px 0 0 0 !important;
}

.stApp div[data-testid="stButton"] {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
}
.stApp div[data-testid="stButton"] > button {
    width: auto !important;
    background: rgba(14, 4, 38, 0.72) !important;
    border: 1.5px solid rgba(0, 229, 255, 0.58) !important;
    border-radius: 999px !important;
    color: #67e8f9 !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    padding: 5px 18px !important;
    margin-top: 4px !important;
    box-shadow: 0 0 12px rgba(0, 229, 255, 0.2) !important;
    transition: all 0.18s ease !important;
}
.stApp div[data-testid="stButton"] > button p {
    color: #67e8f9 !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
}
.stApp div[data-testid="stButton"] > button:hover {
    border-color: #ff2bd6 !important;
    background: rgba(162, 28, 175, 0.36) !important;
    box-shadow: 0 0 18px rgba(255, 43, 214, 0.48) !important;
}
.stApp div[data-testid="stButton"] > button:hover p {
    color: #ffffff !important;
}

.fin-brand-mark {
    display: flex !important;
    justify-content: flex-end !important;
    align-items: center !important;
    gap: 8px !important;
    margin-top: 6px !important;
    background: transparent !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    letter-spacing: 1.6px !important;
    color: #e2e8f0 !important;
    text-shadow: 0 0 10px rgba(0, 229, 255, 0.45) !important;
}
.fin-brand-plus {
    color: #00e5ff !important;
    font-size: 18px !important;
    line-height: 1 !important;
    text-shadow: 0 0 12px #00e5ff !important;
}

.fin-hud-dock {
    display: grid !important;
    grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
    gap: 14px !important;
    margin-top: 12px !important;
}
.fin-hud-card {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    gap: 12px !important;
    padding: 10px 15px !important;
    border-radius: 14px !important;
    background: linear-gradient(135deg, rgba(16, 4, 48, 0.72) 0%, rgba(36, 8, 76, 0.56) 100%) !important;
    border: 1px solid rgba(0, 229, 255, 0.42) !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.48), inset 0 0 18px rgba(0, 229, 255, 0.08) !important;
    overflow: hidden !important;
}
.fin-hud-card.c-pink {
    border-color: rgba(255, 43, 214, 0.48) !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.48), inset 0 0 18px rgba(255, 43, 214, 0.09) !important;
}
.fin-hud-card.c-emerald {
    border-color: rgba(16, 185, 129, 0.48) !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.48), inset 0 0 18px rgba(16, 185, 129, 0.09) !important;
}
.fin-hud-num {
    flex-shrink: 0 !important;
    width: 34px !important;
    height: 34px !important;
    border-radius: 10px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    color: #00e5ff !important;
    background: rgba(0, 229, 255, 0.14) !important;
    border: 1px solid rgba(0, 229, 255, 0.55) !important;
    text-shadow: 0 0 10px #00e5ff !important;
}
.fin-hud-card.c-pink .fin-hud-num {
    color: #f5d0fe !important;
    background: rgba(255, 43, 214, 0.16) !important;
    border-color: rgba(255, 43, 214, 0.6) !important;
    text-shadow: 0 0 10px #ff2bd6 !important;
}
.fin-hud-card.c-emerald .fin-hud-num {
    color: #6ee7b7 !important;
    background: rgba(16, 185, 129, 0.16) !important;
    border-color: rgba(16, 185, 129, 0.6) !important;
    text-shadow: 0 0 10px #10b981 !important;
}
.fin-hud-title {
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    letter-spacing: 0.9px !important;
    color: #f8fafc !important;
    line-height: 1.2 !important;
}
.fin-hud-desc {
    font-family: 'Nunito', sans-serif !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    color: #cbd5e1 !important;
    margin-top: 2px !important;
    line-height: 1.25 !important;
}

.fin-auth-ticker {
    position: fixed !important;
    left: 0 !important;
    right: 0 !important;
    bottom: 0 !important;
    width: 100vw !important;
    height: 32px !important;
    z-index: 25 !important;
    display: flex !important;
    align-items: center !important;
    background: rgba(7, 1, 24, 0.90) !important;
    border-top: 1.5px solid rgba(0, 229, 255, 0.55) !important;
    box-shadow: 0 -4px 24px rgba(0, 229, 255, 0.22), 0 -2px 12px rgba(255, 43, 214, 0.22) !important;
    backdrop-filter: blur(10px) !important;
    overflow: hidden !important;
    pointer-events: none !important;
}
.fin-ticker-badge {
    flex-shrink: 0 !important;
    height: 100% !important;
    padding: 0 14px !important;
    display: flex !important;
    align-items: center !important;
    gap: 7px !important;
    background: linear-gradient(90deg, #b815b8 0%, #5b21b6 100%) !important;
    color: #ffffff !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 10.5px !important;
    font-weight: 700 !important;
    letter-spacing: 1.3px !important;
    border-right: 1px solid #00e5ff !important;
    z-index: 2 !important;
}
.fin-ticker-viewport {
    flex: 1 1 auto !important;
    overflow: hidden !important;
    white-space: nowrap !important;
}
.fin-ticker-track {
    display: inline-flex !important;
    align-items: center !important;
    width: max-content !important;
    animation: finTickerScroll 28s linear infinite !important;
}
.fin-ticker-item {
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    padding: 0 22px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    color: #e2e8f0 !important;
    border-right: 1px solid rgba(192, 132, 252, 0.22) !important;
}
.fin-tk-up { color: #34d399 !important; text-shadow: 0 0 8px rgba(52, 211, 153, 0.55) !important; }
.fin-tk-pink { color: #f472b6 !important; text-shadow: 0 0 8px rgba(244, 114, 182, 0.55) !important; }
.fin-tk-cyan { color: #22d3ee !important; text-shadow: 0 0 8px rgba(34, 211, 238, 0.55) !important; }
@keyframes finTickerScroll {
    0% { transform: translateX(0%); }
    100% { transform: translateX(-50%); }
}

div[data-testid="stAlert"] {
    border-radius: 14px !important;
    margin-top: 8px !important;
}

@media (max-width: 900px) {
    .fin-auth-nav { flex-wrap: wrap !important; justify-content: center !important; }
    .fin-nav-links { justify-content: center !important; gap: 12px !important; font-size: 10.5px !important; }
    .fin-brand-mark { justify-content: center !important; }
    .fin-holo-badge { font-size: 9px !important; padding: 3px 8px !important; }
    .fin-hud-dock { grid-template-columns: 1fr !important; }
}
"""

AUTH_SCENE_HTML = """
<div class="fin-scene" aria-hidden="true">
    <div class="fp-sky"></div>
    <div class="fp-stars">
        <span class="fp-star" style="left:26%;top:9%;width:3px;height:3px;animation-duration:2.6s;"></span>
        <span class="fp-star" style="left:32%;top:18%;width:2px;height:2px;animation-duration:3.4s;animation-delay:0.7s;"></span>
        <span class="fp-star" style="left:39%;top:7%;width:3px;height:3px;animation-duration:2.9s;animation-delay:1.2s;"></span>
        <span class="fp-star" style="left:46%;top:14%;width:2px;height:2px;animation-duration:3.7s;animation-delay:0.4s;"></span>
        <span class="fp-star" style="left:53%;top:6%;width:3px;height:3px;animation-duration:2.3s;animation-delay:1.8s;"></span>
        <span class="fp-star" style="left:60%;top:15%;width:2px;height:2px;animation-duration:3.1s;animation-delay:0.9s;"></span>
        <span class="fp-star" style="left:67%;top:8%;width:2.5px;height:2.5px;animation-duration:2.7s;animation-delay:1.4s;"></span>
        <span class="fp-star" style="left:74%;top:19%;width:2px;height:2px;animation-duration:3.5s;animation-delay:0.5s;"></span>
        <span class="fp-star" style="left:82%;top:11%;width:3px;height:3px;animation-duration:2.8s;animation-delay:1.6s;"></span>
        <span class="fp-star" style="left:90%;top:22%;width:2px;height:2px;animation-duration:3.2s;animation-delay:2.1s;"></span>
        <span class="fp-star" style="left:17%;top:27%;width:2px;height:2px;animation-duration:2.5s;animation-delay:0.8s;"></span>
        <span class="fp-star" style="left:49%;top:25%;width:2px;height:2px;animation-duration:3.8s;animation-delay:1.1s;"></span>
        <span class="fp-star" style="left:57%;top:22%;width:2.5px;height:2.5px;animation-duration:2.9s;animation-delay:2.4s;"></span>
        <span class="fp-star" style="left:87%;top:6%;width:2px;height:2px;animation-duration:3.3s;animation-delay:0.3s;"></span>
    </div>
    <svg class="fp-clouds" viewBox="0 0 1440 380" preserveAspectRatio="xMidYMin slice" xmlns="http://www.w3.org/2000/svg">
        <path d="M0 165 L140 120 L260 150 L440 70 L560 95 L710 38 L860 88 L980 55 L1180 12 L1340 60 L1440 42 L1440 240 L0 240 Z" fill="#f9b6c7" fill-opacity="0.34"/>
        <path d="M0 240 L180 198 L330 220 L540 156 L690 196 L870 142 L1060 185 L1250 132 L1440 176 L1440 340 L0 340 Z" fill="#fde2b8" fill-opacity="0.30"/>
        <path d="M120 278 Q290 232 450 264 T790 248 T1180 236 L1440 260 L1440 380 L0 380 Z" fill="#fff2be" fill-opacity="0.22"/>
    </svg>
    <div class="fp-planet fp-planet-lg">
        <svg viewBox="0 0 220 220" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <radialGradient id="fpPlanetLgBase" cx="72%" cy="68%" r="78%">
                    <stop offset="0%" stop-color="#fff4e0"/>
                    <stop offset="28%" stop-color="#f7b29c"/>
                    <stop offset="62%" stop-color="#da718c"/>
                    <stop offset="100%" stop-color="#9e3d76"/>
                </radialGradient>
                <clipPath id="fpClipLg"><circle cx="110" cy="110" r="102"/></clipPath>
            </defs>
            <circle cx="110" cy="110" r="102" fill="url(#fpPlanetLgBase)"/>
            <g clip-path="url(#fpClipLg)" fill="#c25b7e" fill-opacity="0.46">
                <path d="M16 48 Q56 26 88 54 Q112 72 86 106 Q56 122 36 144 Q18 118 16 48 Z"/>
                <path d="M118 82 Q154 68 182 96 Q202 126 172 152 Q144 166 124 140 Q106 112 118 82 Z" fill="#b45074" fill-opacity="0.34"/>
                <ellipse cx="64" cy="166" rx="34" ry="18" transform="rotate(-18 64 166)" fill="#a84770" fill-opacity="0.38"/>
                <circle cx="144" cy="52" r="12" fill="#e58c9b" fill-opacity="0.45"/>
                <path d="M164 18 A100 100 0 0 1 174 188 A84 94 0 0 0 144 18 Z" fill="#fff6e6" fill-opacity="0.58"/>
            </g>
            <circle cx="110" cy="110" r="102" fill="none" stroke="#ffe8cc" stroke-opacity="0.45" stroke-width="2.5"/>
        </svg>
    </div>
    <div class="fp-planet fp-planet-sm">
        <svg viewBox="0 0 140 140" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <radialGradient id="fpPlanetSmBase" cx="28%" cy="68%" r="76%">
                    <stop offset="0%" stop-color="#ffebd4"/>
                    <stop offset="34%" stop-color="#e79e9a"/>
                    <stop offset="72%" stop-color="#ad5b78"/>
                    <stop offset="100%" stop-color="#763157"/>
                </radialGradient>
                <clipPath id="fpClipSm"><circle cx="70" cy="70" r="64"/></clipPath>
            </defs>
            <circle cx="70" cy="70" r="64" fill="url(#fpPlanetSmBase)"/>
            <g clip-path="url(#fpClipSm)" fill="#8a3e62" fill-opacity="0.34">
                <circle cx="88" cy="48" r="14"/>
                <ellipse cx="96" cy="92" rx="22" ry="12" transform="rotate(-24 96 92)"/>
                <path d="M12 46 A62 62 0 0 0 60 132 A52 56 0 0 1 26 24 Z" fill="#ffeed6" fill-opacity="0.42"/>
            </g>
        </svg>
    </div>
    <div class="fp-sun-wrap"><div class="fp-sun-disc"></div></div>
    <div class="fp-mist"></div>
    <svg class="fp-mesas-far" viewBox="0 0 1440 340" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="fpMesaFarL" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#f28fb0" stop-opacity="0.72"/>
                <stop offset="100%" stop-color="#8b4280" stop-opacity="0.88"/>
            </linearGradient>
            <linearGradient id="fpMesaFarR" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#f08aa8" stop-opacity="0.72"/>
                <stop offset="100%" stop-color="#7e3a76" stop-opacity="0.88"/>
            </linearGradient>
        </defs>
        <polygon points="0,340 0,148 38,148 48,186 88,186 96,120 138,120 152,198 192,198 206,160 250,160 272,226 322,226 344,252 436,252 468,308 560,308 592,340" fill="url(#fpMesaFarL)"/>
        <polygon points="880,340 924,296 984,296 1004,210 1054,210 1072,150 1126,150 1142,202 1196,202 1216,136 1272,136 1288,184 1344,184 1362,118 1412,118 1426,160 1440,160 1440,340" fill="url(#fpMesaFarR)"/>
    </svg>
    <svg class="fp-monoliths-mid" viewBox="0 0 1440 420" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="fpRockDark" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#5b2463"/>
                <stop offset="100%" stop-color="#2f1042"/>
            </linearGradient>
            <linearGradient id="fpRockLitL" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#e98492"/>
                <stop offset="52%" stop-color="#9e437a"/>
                <stop offset="100%" stop-color="#4e1e58"/>
            </linearGradient>
            <linearGradient id="fpRockLitR" x1="100%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#f29b8e"/>
                <stop offset="50%" stop-color="#a64a7e"/>
                <stop offset="100%" stop-color="#4d1d57"/>
            </linearGradient>
        </defs>
        <polygon points="88,420 112,326 168,298 228,318 264,376 286,420" fill="url(#fpRockDark)"/>
        <polygon points="168,298 228,318 264,376 220,420 184,358" fill="#8b3b74" opacity="0.65"/>
        <polygon points="344,420 356,318 398,278 408,196 474,174 522,202 544,274 528,326 558,420" fill="url(#fpRockLitL)"/>
        <polygon points="356,318 398,278 430,298 402,374 344,420" fill="url(#fpRockDark)"/>
        <polygon points="474,174 522,202 544,274 494,252 466,204" fill="#f29d8d" opacity="0.72"/>
        <polygon points="486,262 544,274 528,326 558,420 486,420" fill="#b45582" opacity="0.58"/>
        <polygon points="586,420 598,278 612,248 624,284 636,420" fill="#5e2664"/>
        <polygon points="612,248 624,284 636,420 618,420" fill="#c96b8f" opacity="0.62"/>
        <polygon points="646,420 676,348 688,402 720,334 716,408 748,370 742,420" fill="#c46a9c" opacity="0.68"/>
        <polygon points="756,420 778,242 786,220 794,286 812,420" fill="#3b164c"/>
        <polygon points="786,220 794,286 782,420 768,420" fill="#7d356e" opacity="0.65"/>
        <polygon points="846,420 868,312 886,246 956,216 1022,238 1068,302 1084,420" fill="url(#fpRockLitR)"/>
        <polygon points="886,246 956,216 942,276 892,318 868,312" fill="#f5a58d" opacity="0.76"/>
        <polygon points="956,216 1022,238 1068,302 1084,420 986,420 946,304" fill="url(#fpRockDark)"/>
        <polygon points="1076,420 1094,254 1146,232 1196,262 1222,366 1236,420" fill="url(#fpRockDark)"/>
        <polygon points="1094,254 1146,232 1126,312 1086,340" fill="#9e457b" opacity="0.72"/>
    </svg>
    <div class="fp-float-layer">
        <div class="fp-float-rock fp-fr-left">
            <svg viewBox="0 0 180 140" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <linearGradient id="fpFL1" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#f29b8e"/>
                        <stop offset="48%" stop-color="#9e4479"/>
                        <stop offset="100%" stop-color="#3c154a"/>
                    </linearGradient>
                </defs>
                <polygon points="18,46 58,14 134,12 164,38 148,88 106,124 46,120 16,84" fill="url(#fpFL1)"/>
                <polygon points="58,14 134,12 164,38 110,48 48,44" fill="#f7b296" opacity="0.82"/>
                <polygon points="16,84 46,120 106,124 110,74 52,68" fill="#3a1448" opacity="0.85"/>
                <polygon points="110,48 164,38 148,88 106,124 110,74" fill="#6f2c66" opacity="0.78"/>
            </svg>
        </div>
        <div class="fp-float-rock fp-fr-left-sm">
            <svg viewBox="0 0 90 76" xmlns="http://www.w3.org/2000/svg">
                <polygon points="14,22 46,8 78,24 68,58 32,68 10,48" fill="#6a2a65"/>
                <polygon points="14,22 46,8 78,24 48,32" fill="#e68995"/>
                <polygon points="10,48 32,68 68,58 48,32" fill="#381346"/>
            </svg>
        </div>
        <div class="fp-float-rock fp-fr-right">
            <svg viewBox="0 0 240 160" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <linearGradient id="fpFR1" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#f6ab93"/>
                        <stop offset="45%" stop-color="#993e77"/>
                        <stop offset="100%" stop-color="#351144"/>
                    </linearGradient>
                </defs>
                <polygon points="10,56 76,12 162,10 228,44 214,88 158,128 96,152 44,112 16,84" fill="url(#fpFR1)"/>
                <polygon points="10,56 76,12 162,10 228,44 152,58 68,54" fill="#f5a58d" opacity="0.88"/>
                <polygon points="16,84 44,112 96,152 108,82 68,54 10,56" fill="#361245" opacity="0.90"/>
                <polygon points="108,82 152,58 214,88 158,128 96,152" fill="#632660" opacity="0.86"/>
            </svg>
        </div>
        <div class="fp-float-rock fp-fr-right-sm">
            <svg viewBox="0 0 110 100" xmlns="http://www.w3.org/2000/svg">
                <polygon points="14,32 58,8 96,34 86,78 44,92 16,66" fill="#5e2460"/>
                <polygon points="14,32 58,8 96,34 52,44" fill="#ea8a93"/>
                <polygon points="16,66 44,92 86,78 52,44" fill="#341142"/>
            </svg>
        </div>
        <span class="fp-shard fp-sh-1"></span>
        <span class="fp-shard fp-sh-2"></span>
        <span class="fp-shard fp-sh-3"></span>
        <span class="fp-shard fp-sh-4"></span>
        <span class="fp-shard fp-sh-5"></span>
        <span class="fp-shard fp-sh-6"></span>
        <span class="fp-shard fp-sh-7"></span>
        <span class="fp-shard fp-sh-8"></span>
        <span class="fp-shard fp-sh-9"></span>
        <span class="fp-shard fp-sh-10"></span>
    </div>
    <div class="fp-ground-wrap">
        <div class="fp-ground-3d"></div>
        <svg class="fp-ground-svg" viewBox="0 0 1440 240" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="fpGroundTint" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#8b437b" stop-opacity="0.34"/>
                    <stop offset="48%" stop-color="#3c1a52" stop-opacity="0.56"/>
                    <stop offset="100%" stop-color="#180828" stop-opacity="0.88"/>
                </linearGradient>
                <radialGradient id="fpPoolGlow" cx="50%" cy="50%" r="50%">
                    <stop offset="0%" stop-color="#fffbe0"/>
                    <stop offset="46%" stop-color="#facc15"/>
                    <stop offset="76%" stop-color="#d97706" stop-opacity="0.72"/>
                    <stop offset="100%" stop-color="#d97706" stop-opacity="0"/>
                </radialGradient>
            </defs>
            <rect x="0" y="0" width="1440" height="240" fill="url(#fpGroundTint)"/>
            <polygon points="0,120 340,98 540,128 320,164 0,152" fill="#2c1242" fill-opacity="0.72"/>
            <polygon points="1440,110 1080,96 890,132 1140,174 1440,160" fill="#28103e" fill-opacity="0.72"/>
            <path d="M580 0 L610 56 L512 116 L548 168 L416 240 L452 240 L592 162 L552 112 L646 54 L608 0 Z" fill="#18082b" fill-opacity="0.86"/>
            <path d="M980 28 L910 86 L956 122 L878 188 L902 188 L992 118 L946 82 L1006 28 Z" fill="#1b0930" fill-opacity="0.76"/>
            <g class="fp-pool-anim">
                <ellipse cx="732" cy="182" rx="74" ry="20" fill="url(#fpPoolGlow)"/>
                <ellipse cx="732" cy="180" rx="46" ry="10" fill="#fff9c4"/>
            </g>
            <g class="fp-pool-anim d2">
                <ellipse cx="388" cy="120" rx="44" ry="11" fill="url(#fpPoolGlow)"/>
                <ellipse cx="388" cy="119" rx="22" ry="5" fill="#fff9c4"/>
                <ellipse cx="642" cy="92" rx="26" ry="6" fill="url(#fpPoolGlow)"/>
            </g>
            <g class="fp-pool-anim d3">
                <ellipse cx="1018" cy="138" rx="48" ry="12" fill="url(#fpPoolGlow)"/>
                <ellipse cx="1018" cy="137" rx="24" ry="5" fill="#fff9c4"/>
                <ellipse cx="268" cy="176" rx="34" ry="8" fill="url(#fpPoolGlow)"/>
                <ellipse cx="868" cy="152" rx="30" ry="7" fill="url(#fpPoolGlow)"/>
            </g>
        </svg>
    </div>
    <svg class="fp-fg-wrap" viewBox="0 0 1440 420" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="fpSpireL" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#280e3b"/>
                <stop offset="68%" stop-color="#4e1e59"/>
                <stop offset="100%" stop-color="#7f346c"/>
            </linearGradient>
            <linearGradient id="fpSpireR" x1="100%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#200a32"/>
                <stop offset="70%" stop-color="#461b54"/>
                <stop offset="100%" stop-color="#753068"/>
            </linearGradient>
            <radialGradient id="fpCrystalGlow" cx="46%" cy="40%" r="54%">
                <stop offset="0%" stop-color="#fffbe6"/>
                <stop offset="48%" stop-color="#fde047"/>
                <stop offset="80%" stop-color="#f59e0b"/>
                <stop offset="100%" stop-color="#d97706" stop-opacity="0"/>
            </radialGradient>
        </defs>
        <polygon points="10,420 28,274 42,202 52,276 64,420" fill="#2c1040"/>
        <polygon points="94,420 112,262 152,196 172,118 190,68 206,128 228,176 266,262 288,420" fill="url(#fpSpireL)"/>
        <polygon points="190,68 206,128 228,176 266,262 288,420 202,420 184,216" fill="#8b3c72" opacity="0.52"/>
        <polygon points="94,420 112,262 152,196 172,292 146,420" fill="#1e0a2f" opacity="0.82"/>
        <g class="fp-pool-anim">
            <ellipse cx="198" cy="316" rx="44" ry="52" fill="url(#fpCrystalGlow)" opacity="0.68"/>
            <ellipse cx="198" cy="316" rx="22" ry="30" transform="rotate(-8 198 316)" fill="#fde047"/>
            <ellipse cx="194" cy="310" rx="10" ry="15" transform="rotate(-8 194 310)" fill="#fffbe6"/>
        </g>
        <g class="fp-pool-anim d2">
            <ellipse cx="1102" cy="340" rx="58" ry="34" fill="url(#fpCrystalGlow)" opacity="0.65"/>
            <ellipse cx="1084" cy="342" rx="18" ry="14" fill="#fde047"/>
            <ellipse cx="1114" cy="336" rx="22" ry="16" fill="#fef08a"/>
            <ellipse cx="1166" cy="346" rx="18" ry="11" fill="#fde047"/>
        </g>
        <polygon points="1206,420 1232,272 1266,198 1304,116 1334,158 1356,222 1384,148 1422,126 1440,164 1440,420" fill="url(#fpSpireR)"/>
        <polygon points="1232,272 1266,198 1304,116 1292,262 1252,420 1206,420" fill="#82356c" opacity="0.56"/>
        <polygon points="1356,222 1384,148 1422,126 1440,164 1440,420 1344,420" fill="#1c092d" opacity="0.82"/>
    </svg>
    <div class="fp-embers">
        <span class="fp-ember" style="left:11%;width:5px;height:5px;background:#fef08a;box-shadow:0 0 10px #fbbf24;animation-duration:12s;animation-delay:0s;"></span>
        <span class="fp-ember" style="left:23%;width:4px;height:4px;background:#fde68a;box-shadow:0 0 8px #f59e0b;animation-duration:15s;animation-delay:2.2s;"></span>
        <span class="fp-ember" style="left:36%;width:5px;height:5px;background:#fff7c2;box-shadow:0 0 10px #fbbf24;animation-duration:13s;animation-delay:1.1s;"></span>
        <span class="fp-ember" style="left:48%;width:6px;height:6px;background:#fffbe0;box-shadow:0 0 12px #fbbf24;animation-duration:11s;animation-delay:3.3s;"></span>
        <span class="fp-ember" style="left:60%;width:4px;height:4px;background:#fecdd3;box-shadow:0 0 10px #f472b6;animation-duration:14.5s;animation-delay:0.7s;"></span>
        <span class="fp-ember" style="left:72%;width:5px;height:5px;background:#fde68a;box-shadow:0 0 10px #fbbf24;animation-duration:12.8s;animation-delay:4.2s;"></span>
        <span class="fp-ember" style="left:84%;width:4px;height:4px;background:#fef08a;box-shadow:0 0 8px #f59e0b;animation-duration:16s;animation-delay:1.8s;"></span>
        <span class="fp-ember" style="left:92%;width:5px;height:5px;background:#fff7c2;box-shadow:0 0 10px #fbbf24;animation-duration:13.5s;animation-delay:2.9s;"></span>
    </div>
    <div class="fp-vignette"></div>
</div>
"""

AUTH_TICKER_HTML = """
<div class="fin-auth-ticker">
    <div class="fin-ticker-badge"><span class="fin-live-dot"></span>FIN-WIRE</div>
    <div class="fin-ticker-viewport">
        <div class="fin-ticker-track">
            <span class="fin-ticker-item">BTC/2077 <span class="fin-tk-up">▲ +4.82%</span></span>
            <span class="fin-ticker-item">ETH/NET <span class="fin-tk-up">▲ +2.15%</span></span>
            <span class="fin-ticker-item">VN-INDEX <span class="fin-tk-cyan">1,348.2 ▲</span></span>
            <span class="fin-ticker-item">GOLD 2077 <span class="fin-tk-up">▲ +1.40%</span></span>
            <span class="fin-ticker-item">BĐS KHU TÂY <span class="fin-tk-pink">▲ +6.20%</span></span>
            <span class="fin-ticker-item">FIN-COIN <span class="fin-tk-cyan">▲ +12.4%</span></span>
            <span class="fin-ticker-item">TIẾT KIỆM <span class="fin-tk-up">7.5%/NĂM</span></span>
            <span class="fin-ticker-item">SERVER <span class="fin-tk-cyan">CYBER-SG ONLINE</span></span>
            <span class="fin-ticker-item">BTC/2077 <span class="fin-tk-up">▲ +4.82%</span></span>
            <span class="fin-ticker-item">ETH/NET <span class="fin-tk-up">▲ +2.15%</span></span>
            <span class="fin-ticker-item">VN-INDEX <span class="fin-tk-cyan">1,348.2 ▲</span></span>
            <span class="fin-ticker-item">GOLD 2077 <span class="fin-tk-up">▲ +1.40%</span></span>
            <span class="fin-ticker-item">BĐS KHU TÂY <span class="fin-tk-pink">▲ +6.20%</span></span>
            <span class="fin-ticker-item">FIN-COIN <span class="fin-tk-cyan">▲ +12.4%</span></span>
            <span class="fin-ticker-item">TIẾT KIỆM <span class="fin-tk-up">7.5%/NĂM</span></span>
            <span class="fin-ticker-item">SERVER <span class="fin-tk-cyan">CYBER-SG ONLINE</span></span>
        </div>
    </div>
</div>
"""


def _compact(raw_text):
    """Thu gọn HTML/CSS thành 1 dòng liền mạch để tránh lỗi parse của Streamlit Markdown."""
    return re.sub(r"\s+", " ", raw_text).strip()


def _inject_css_and_scene():
    """Nạp CSS trang đăng nhập (đã nén sạch) và nền 3D Cyberpunk cố định toàn màn hình."""
    css = re.sub(r"/\*.*?\*/", "", AUTH_PAGE_CSS, flags=re.S)
    css = _compact(css)
    scene = _compact(AUTH_SCENE_HTML)
    st.markdown(f"<style>{css}</style>{scene}", unsafe_allow_html=True)


def _render_auth_nav():
    """Thanh điều hướng chủ đề FIN-CITY 2077 phía trên."""
    nav_html = """
    <div class="fin-auth-nav">
        <div class="fin-nav-links">
            <span class="fin-nav-brand">FIN-CITY 2077</span>
            <span>CRYPTO</span>
            <span>CHỨNG KHOÁN</span>
            <span>BẤT ĐỘNG SẢN</span>
            <span>VÀNG</span>
            <span>TIẾT KIỆM</span>
        </div>
        <div class="fin-nav-pill"><span class="fin-live-dot"></span>SERVER ONLINE</div>
    </div>
    """
    st.markdown(_compact(nav_html), unsafe_allow_html=True)


def _render_bottom_hud_and_ticker():
    """Vẽ 3 thẻ kính mờ Cyber-HUD tầng dưới và dải ticker chạy ngang sát đáy."""
    dock_html = """
    <div class="fin-hud-dock">
        <div class="fin-hud-card">
            <div class="fin-hud-num">01</div>
            <div>
                <div class="fin-hud-title">5 KÊNH ĐẦU TƯ</div>
                <div class="fin-hud-desc">Crypto • Chứng khoán • BĐS • Vàng • Tiết kiệm</div>
            </div>
        </div>
        <div class="fin-hud-card c-pink">
            <div class="fin-hud-num">02</div>
            <div>
                <div class="fin-hud-title">BIẾN ĐỘNG THỊ TRƯỜNG</div>
                <div class="fin-hud-desc">Tin tức bất ngờ & phân bổ vốn theo từng vòng</div>
            </div>
        </div>
        <div class="fin-hud-card c-emerald">
            <div class="fin-hud-num">03</div>
            <div>
                <div class="fin-hud-title">ĐỒNG BỘ SUPABASE</div>
                <div class="fin-hud-desc">Lưu hồ sơ cá nhân, đổi tên & bảo mật tài khoản</div>
            </div>
        </div>
    </div>
    """
    st.markdown(_compact(dock_html), unsafe_allow_html=True)
    st.markdown(_compact(AUTH_TICKER_HTML), unsafe_allow_html=True)


def _render_console_artwork():
    """Vẽ máy game cầm tay 3D lơ lửng, thẻ hologram, vòng năng lượng 3D và slogan."""
    artwork_html = """
    <div class="fin-console-stage">
        <div class="fin-console-3d-wrap">
            <div class="fin-holo-badge b1">BTC +4.8%</div>
            <div class="fin-holo-badge b2">VN-INDEX ▲</div>
            <div class="fin-holo-badge b3">GOLD 2077</div>
            <div class="fin-console-float">
                <svg viewBox="0 0 560 326" width="100%" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="FIN-CITY 2077 Console">
                    <defs>
                        <linearGradient id="fcShellGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#6d12a8"/>
                            <stop offset="50%" stop-color="#350a6e"/>
                            <stop offset="100%" stop-color="#170742"/>
                        </linearGradient>
                        <linearGradient id="fcRimGrad" x1="0%" y1="0%" x2="100%" y2="18%">
                            <stop offset="0%" stop-color="#ff2bd6"/>
                            <stop offset="50%" stop-color="#a855f7"/>
                            <stop offset="100%" stop-color="#00e5ff"/>
                        </linearGradient>
                        <linearGradient id="fcScreenBg" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#280a56"/>
                            <stop offset="55%" stop-color="#11042c"/>
                            <stop offset="100%" stop-color="#061432"/>
                        </linearGradient>
                        <linearGradient id="fcScreenRim" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#ff2bd6"/>
                            <stop offset="100%" stop-color="#00e5ff"/>
                        </linearGradient>
                        <linearGradient id="fcChartFill" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="#00f5d4" stop-opacity="0.42"/>
                            <stop offset="100%" stop-color="#00f5d4" stop-opacity="0.0"/>
                        </linearGradient>
                        <linearGradient id="fcSide3D" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#2a0554"/>
                            <stop offset="100%" stop-color="#0a1c42"/>
                        </linearGradient>
                        <clipPath id="fcScreenClip">
                            <rect x="97" y="29" width="246" height="186" rx="10"/>
                        </clipPath>
                    </defs>
                    <g transform="translate(280,162) rotate(-6) translate(-220,-122)">
                        <rect x="42" y="-12" width="66" height="22" rx="9" fill="#9333ea" stroke="#ff3df0" stroke-width="1.6"/>
                        <rect x="332" y="-12" width="66" height="22" rx="9" fill="#0891b2" stroke="#00e5ff" stroke-width="1.6"/>
                        <rect x="6" y="13" width="440" height="244" rx="28" fill="url(#fcSide3D)" stroke="#4c1d95" stroke-width="2"/>
                        <rect x="0" y="0" width="440" height="244" rx="28" fill="url(#fcShellGrad)" stroke="url(#fcRimGrad)" stroke-width="4"/>
                        <rect x="10" y="10" width="420" height="224" rx="21" fill="none" stroke="rgba(255,255,255,0.16)" stroke-width="1.4"/>
                        <g fill="#12042b" opacity="0.88">
                            <circle cx="30" cy="30" r="2.1"/><circle cx="39" cy="30" r="2.1"/><circle cx="48" cy="30" r="2.1"/><circle cx="57" cy="30" r="2.1"/><circle cx="66" cy="30" r="2.1"/><circle cx="75" cy="30" r="2.1"/>
                            <circle cx="30" cy="39" r="2.1"/><circle cx="39" cy="39" r="2.1"/><circle cx="48" cy="39" r="2.1"/><circle cx="57" cy="39" r="2.1"/><circle cx="66" cy="39" r="2.1"/><circle cx="75" cy="39" r="2.1"/>
                            <circle cx="30" cy="48" r="2.1"/><circle cx="39" cy="48" r="2.1"/><circle cx="48" cy="48" r="2.1"/><circle cx="57" cy="48" r="2.1"/><circle cx="66" cy="48" r="2.1"/><circle cx="75" cy="48" r="2.1"/>
                            <circle cx="365" cy="30" r="2.1"/><circle cx="374" cy="30" r="2.1"/><circle cx="383" cy="30" r="2.1"/><circle cx="392" cy="30" r="2.1"/><circle cx="401" cy="30" r="2.1"/><circle cx="410" cy="30" r="2.1"/>
                            <circle cx="365" cy="39" r="2.1"/><circle cx="374" cy="39" r="2.1"/><circle cx="383" cy="39" r="2.1"/><circle cx="392" cy="39" r="2.1"/><circle cx="401" cy="39" r="2.1"/><circle cx="410" cy="39" r="2.1"/>
                            <circle cx="365" cy="48" r="2.1"/><circle cx="374" cy="48" r="2.1"/><circle cx="383" cy="48" r="2.1"/><circle cx="392" cy="48" r="2.1"/><circle cx="401" cy="48" r="2.1"/><circle cx="410" cy="48" r="2.1"/>
                        </g>
                        <rect x="92" y="24" width="256" height="196" rx="14" fill="#060116" stroke="url(#fcScreenRim)" stroke-width="3.2"/>
                        <rect x="97" y="29" width="246" height="186" rx="10" fill="url(#fcScreenBg)"/>
                        <g clip-path="url(#fcScreenClip)">
                            <g stroke="#38bdf8" stroke-opacity="0.16" stroke-width="1">
                                <line x1="97" y1="68" x2="343" y2="68"/><line x1="97" y1="106" x2="343" y2="106"/><line x1="97" y1="144" x2="343" y2="144"/><line x1="97" y1="182" x2="343" y2="182"/>
                                <line x1="146" y1="29" x2="146" y2="215"/><line x1="195" y1="29" x2="195" y2="215"/><line x1="244" y1="29" x2="244" y2="215"/><line x1="293" y1="29" x2="293" y2="215"/>
                            </g>
                            <circle cx="114" cy="46" r="4" fill="#10b981"/>
                            <text x="124" y="50" font-family="Chakra Petch, sans-serif" font-size="11" font-weight="700" fill="#e0f2fe" letter-spacing="1.2">FIN-CITY 2077</text>
                            <text x="328" y="50" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#00e5ff">MARKET LIVE</text>
                            <path d="M 108 168 L 138 154 L 166 160 L 198 124 L 228 134 L 264 96 L 296 108 L 330 74 L 330 180 L 108 180 Z" fill="url(#fcChartFill)"/>
                            <polyline class="fin-chart-line" points="108,168 138,154 166,160 198,124 228,134 264,96 296,108 330,74" fill="none" stroke="#00f5d4" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
                            <circle cx="330" cy="74" r="5" fill="#ff2bd6" stroke="#ffffff" stroke-width="1.6"/>
                            <rect x="110" y="186" width="106" height="20" rx="6" fill="rgba(16,185,129,0.22)" stroke="rgba(16,185,129,0.65)" stroke-width="1"/>
                            <text x="163" y="199" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#6ee7b7">5 KÊNH ĐẦU TƯ</text>
                            <rect x="224" y="186" width="106" height="20" rx="6" fill="rgba(217,70,239,0.22)" stroke="rgba(217,70,239,0.65)" stroke-width="1"/>
                            <text x="277" y="199" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#f5d0fe">CYBER ARENA</text>
                            <polygon class="fin-screen-scan" points="90,29 148,29 116,215 58,215" fill="#ffffff"/>
                        </g>
                        <g transform="translate(49,122)">
                            <circle cx="0" cy="0" r="33" fill="#180537" stroke="#a855f7" stroke-width="2"/>
                            <path d="M -8 -10 L 0 -25 L 8 -10 Z" fill="#3b0764" stroke="#e879f9" stroke-width="1.5"/>
                            <path d="M -8 10 L 0 25 L 8 10 Z" fill="#3b0764" stroke="#38bdf8" stroke-width="1.5"/>
                            <path d="M -10 -8 L -25 0 L -10 8 Z" fill="#3b0764" stroke="#e879f9" stroke-width="1.5"/>
                            <path d="M 10 -8 L 25 0 L 10 8 Z" fill="#3b0764" stroke="#38bdf8" stroke-width="1.5"/>
                            <circle cx="0" cy="0" r="9.5" fill="#2e1065" stroke="#00e5ff" stroke-width="1.6"/>
                        </g>
                        <rect x="29" y="182" width="38" height="9" rx="4.5" fill="#1b0642" stroke="#d946ef" stroke-width="1.4"/>
                        <rect x="29" y="199" width="38" height="9" rx="4.5" fill="#1b0642" stroke="#38bdf8" stroke-width="1.4"/>
                        <rect x="362" y="92" width="54" height="13" rx="6.5" fill="#1b0642" stroke="#00e5ff" stroke-width="1.5"/>
                        <rect x="362" y="114" width="54" height="13" rx="6.5" fill="#1b0642" stroke="#a855f7" stroke-width="1.5"/>
                        <rect x="362" y="136" width="54" height="13" rx="6.5" fill="#1b0642" stroke="#ff2bd6" stroke-width="1.5"/>
                        <circle cx="375" cy="188" r="12.5" fill="#270859" stroke="#ff2bd6" stroke-width="2.2"/>
                        <circle cx="406" cy="178" r="12.5" fill="#270859" stroke="#00e5ff" stroke-width="2.2"/>
                    </g>
                </svg>
            </div>
        </div>
        <div class="fin-pedestal">
            <div class="fin-ring r1"></div>
            <div class="fin-ring r2"></div>
        </div>
        <div class="fin-hero-tagline">
            Đấu trường tài chính tương lai — nơi bản lĩnh phân bổ vốn bứt phá qua từng vòng thị trường.
        </div>
    </div>
    """
    st.markdown(_compact(artwork_html), unsafe_allow_html=True)


def get_secret(name):
    """Lấy biến cấu hình từ Streamlit Secrets hoặc biến môi trường."""
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, "")


def _get_supabase_client():
    """Khởi tạo kết nối Supabase cho từng lượt xử lý."""
    url = str(get_secret("SUPABASE_URL")).strip().rstrip("/")
    key = str(get_secret("SUPABASE_KEY")).strip()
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


def _normalize_username(raw_username):
    """Chuẩn hóa tên đăng nhập về chữ thường, bỏ khoảng trắng thừa."""
    return raw_username.strip().lower()


def _is_valid_username(username):
    """Chỉ cho phép chữ không dấu, số, dấu chấm, gạch dưới/ngang (3-24 ký tự)."""
    return bool(re.fullmatch(r"[a-z0-9._-]{3,24}", username))


def _username_to_email(username):
    """Ánh xạ tên đăng nhập sang email nội bộ để Supabase Auth quản lý mật khẩu an toàn."""
    return f"{username}@{INTERNAL_EMAIL_DOMAIN}"


def _translate_auth_error(err_text):
    """Chuyển thông báo lỗi Supabase sang tiếng Việt dễ hiểu."""
    low = err_text.lower()
    if "invalid path" in low:
        return "Sai định dạng SUPABASE_URL trong Streamlit Secrets (chỉ giữ https://<ma-du-an>.supabase.co, không thêm đuôi phía sau)."
    if "invalid login credentials" in low:
        return "Tên đăng nhập hoặc mật khẩu chưa chính xác."
    if "email not confirmed" in low:
        return "Tài khoản chưa được kích hoạt tự động. Bạn nhớ tắt mục Confirm email trong Sign In / Providers trên Supabase nhé."
    if "already registered" in low or "user already exists" in low:
        return "Tên đăng nhập này đã có người dùng rồi. Bạn chọn tên khác hoặc bấm chuyển sang Đăng nhập nhé!"
    if "invalid format" in low or "unable to validate email" in low:
        return "Tên đăng nhập chưa hợp lệ (chỉ dùng chữ không dấu, số, dấu chấm, gạch dưới/ngang, dài 3–24 ký tự)."
    if "password" in low and "6" in low:
        return "Mật khẩu cần có tối thiểu 6 ký tự."
    if "rate limit" in low or "too many" in low:
        return "Bạn thao tác hơi nhanh, đợi khoảng 30 giây rồi thử lại nhé."
    return f"Lỗi hệ thống xác thực: {err_text[:140]}"


def _save_session_and_profile(client, user, session, username="", fallback_name=""):
    """Lưu phiên đăng nhập và đồng bộ tên hiển thị từ bảng profiles."""
    resolved_username = (
        username
        or (user.user_metadata or {}).get("username", "")
        or (user.email.split("@")[0] if user.email else "")
    )
    player_name = (
        fallback_name.strip()
        or (user.user_metadata or {}).get("player_name", "")
        or resolved_username
    )

    st.session_state.sb_user = {
        "id": user.id,
        "username": resolved_username,
    }
    st.session_state.sb_access_token = session.access_token
    st.session_state.sb_refresh_token = session.refresh_token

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
            if row.get("fin_coins") is not None:
                st.session_state.fin_coins = int(row["fin_coins"])
        else:
            client.table("profiles").insert(
                {
                    "id": user.id,
                    "email": user.email,
                    "username": resolved_username,
                    "player_name": player_name,
                }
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
    """Cập nhật tên hiển thị người chơi trực tiếp lên bảng profiles của Supabase."""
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
    """Cổng đăng nhập/đăng ký 3D Cyberpunk bằng Tên đăng nhập + Mật khẩu."""
    if st.session_state.get("sb_user") and st.session_state.get("sb_access_token"):
        return True

    _inject_css_and_scene()
    _render_auth_nav()

    client = _get_supabase_client()
    if client is None:
        st.error("Chưa cấu hình `SUPABASE_URL` và `SUPABASE_KEY` trong Streamlit Secrets.")
        return False

    if "fin_auth_mode" not in st.session_state:
        st.session_state.fin_auth_mode = "login"

    left_col, right_col = st.columns([1.3, 0.96], gap="large")

    with left_col:
        _render_console_artwork()

    with right_col:
        mode = st.session_state.fin_auth_mode

        if mode == "login":
            with st.form("fin_login_form"):
                st.markdown(
                    '<div class="fin-card-title">WELCOME</div>'
                    '<div class="fin-card-sub">Đăng nhập bằng tài khoản nhà đầu tư</div>',
                    unsafe_allow_html=True,
                )
                login_user = st.text_input("Tên đăng nhập", placeholder="Ví dụ: camap2077")
                login_pass = st.text_input("Mật khẩu", type="password", placeholder="Nhập mật khẩu")
                submitted_login = st.form_submit_button("LOG IN", use_container_width=True)
                st.markdown(
                    '<div class="fin-card-footer">Không cần Gmail • Dữ liệu mã hóa qua Supabase Auth</div>',
                    unsafe_allow_html=True,
                )

            if st.button("Chưa có tài khoản? Đăng ký ngay", key="btn_go_register"):
                st.session_state.fin_auth_mode = "register"
                st.rerun()

            if submitted_login:
                username = _normalize_username(login_user)
                if not username or not login_pass:
                    st.warning("Bạn nhập đầy đủ tên đăng nhập và mật khẩu nhé.")
                elif not _is_valid_username(username):
                    st.warning("Tên đăng nhập viết liền không dấu (chỉ gồm chữ, số, `.`, `_`, `-`, dài 3–24 ký tự).")
                else:
                    try:
                        res = client.auth.sign_in_with_password(
                            {"email": _username_to_email(username), "password": login_pass}
                        )
                        if res.user and res.session:
                            _save_session_and_profile(client, res.user, res.session, username=username)
                            st.rerun()
                        else:
                            st.error("Không nhận được phiên đăng nhập từ Supabase.")
                    except Exception as e:
                        st.error(_translate_auth_error(str(e)))
        else:
            with st.form("fin_register_form"):
                st.markdown(
                    '<div class="fin-card-title">TẠO TÀI KHOẢN</div>'
                    '<div class="fin-card-sub">Chỉ cần tên đăng nhập & mật khẩu</div>',
                    unsafe_allow_html=True,
                )
                reg_user = st.text_input("Tên đăng nhập", placeholder="Viết liền không dấu: camap2077")
                reg_display = st.text_input("Tên hiển thị (tùy chọn)", placeholder="Ví dụ: Cá Mập Quận 1")
                reg_pass = st.text_input("Mật khẩu", type="password", placeholder="Tối thiểu 6 ký tự")
                reg_pass_cf = st.text_input("Nhập lại mật khẩu", type="password", placeholder="Xác nhận mật khẩu")
                submitted_reg = st.form_submit_button("ĐĂNG KÝ NGAY", use_container_width=True)
                st.markdown(
                    '<div class="fin-card-footer">Sẵn sàng khởi động tại FIN-CITY 2077</div>',
                    unsafe_allow_html=True,
                )

            if st.button("Đã có tài khoản? Quay lại Đăng nhập", key="btn_go_login"):
                st.session_state.fin_auth_mode = "login"
                st.rerun()

            if submitted_reg:
                username = _normalize_username(reg_user)
                display_name = reg_display.strip() or username
                if not username or not reg_pass:
                    st.warning("Bạn vui lòng điền tên đăng nhập và mật khẩu.")
                elif not _is_valid_username(username):
                    st.warning("Tên đăng nhập viết liền không dấu (chỉ gồm chữ, số, `.`, `_`, `-`, dài 3–24 ký tự).")
                elif reg_pass != reg_pass_cf:
                    st.error("Hai lần nhập mật khẩu chưa khớp nhau.")
                elif len(reg_pass) < 6:
                    st.warning("Mật khẩu cần tối thiểu 6 ký tự.")
                else:
                    try:
                        res = client.auth.sign_up(
                            {
                                "email": _username_to_email(username),
                                "password": reg_pass,
                                "options": {
                                    "data": {
                                        "username": username,
                                        "player_name": display_name,
                                    }
                                },
                            }
                        )
                        if res.user and res.session:
                            _save_session_and_profile(
                                client,
                                res.user,
                                res.session,
                                username=username,
                                fallback_name=display_name,
                            )
                            st.success("Tạo tài khoản thành công! Đang đưa bạn vào thành phố...")
                            st.rerun()
                        elif res.user:
                            st.warning("Đã tạo tài khoản nhưng Supabase đang bật Confirm email — bạn vào Sign In / Providers tắt mục đó nhé.")
                        else:
                            st.error("Không thể tạo tài khoản, vui lòng thử lại.")
                    except Exception as e:
                        st.error(_translate_auth_error(str(e)))

        st.markdown(
            '<div class="fin-brand-mark"><span class="fin-brand-plus">✚</span><span>FIN-CITY 2077</span></div>',
            unsafe_allow_html=True,
        )

    _render_bottom_hud_and_ticker()
    return False


def render_user_bar():
    """Thanh tài khoản gọn gàng hiển thị tên người chơi, @username, đổi tên và nút Đăng xuất."""
    user = st.session_state.get("sb_user")
    if not user:
        return

    safe_name = html.escape(str(st.session_state.get("player_name", "Nhà Đầu Tư")))
    safe_username = html.escape(str(user.get("username", "")))

    c_info, c_edit, c_out = st.columns([3.5, 1.4, 0.9])
    with c_info:
        bar_html = f"""
        <div style="background:#0B1222; border:1px solid rgba(56,189,248,0.35); border-radius:10px;
                    padding:7px 12px; font-size:12.5px; color:#E2E8F0;">
            👤 <b style="color:#38BDF8;">{safe_name}</b>
            <span style="color:#64748B;"> • @{safe_username}</span>
        </div>
        """
        st.markdown(_compact(bar_html), unsafe_allow_html=True)
    with c_edit:
        with st.popover("Đổi tên", use_container_width=True):
            new_name = st.text_input("Tên hiển thị mới", value=st.session_state.get("player_name", ""))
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
