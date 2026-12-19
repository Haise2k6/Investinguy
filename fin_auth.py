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
    background: #050014 !important;
    overflow-x: hidden !important;
    overscroll-behavior: none !important;
}

.stApp {
    margin: 0 !important;
    padding: 0 !important;
    min-height: 100vh !important;
    background: #050014 !important;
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
    z-index: 1 !important;
    max-width: 1220px !important;
    min-height: 100vh !important;
    margin: 0 auto !important;
    padding: 0.9rem 1.4rem 1.1rem 1.4rem !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
}

[data-testid="stVerticalBlock"] {
    gap: 0.55rem !important;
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

.fin-scene {
    position: fixed;
    inset: 0;
    width: 100vw;
    height: 100vh;
    z-index: 0;
    pointer-events: none;
    overflow: hidden;
    background:
        radial-gradient(ellipse at 50% 60%, rgba(126, 34, 206, 0.34) 0%, rgba(28, 6, 70, 0.25) 40%, rgba(5, 0, 20, 0.96) 78%),
        linear-gradient(180deg, #040012 0%, #0d0229 48%, #1d0442 62%, #070019 100%);
}

.fin-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(72px);
    opacity: 0.42;
}
.fin-orb-pink {
    width: 44vw;
    height: 44vw;
    left: -10vw;
    top: 8vh;
    background: radial-gradient(circle, #ff2bd6 0%, transparent 68%);
    animation: finOrbA 11s ease-in-out infinite;
}
.fin-orb-cyan {
    width: 40vw;
    height: 40vw;
    right: -10vw;
    top: 14vh;
    background: radial-gradient(circle, #00e5ff 0%, transparent 68%);
    animation: finOrbB 13s ease-in-out infinite;
}
@keyframes finOrbA {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(4vw, 3vh) scale(1.12); }
}
@keyframes finOrbB {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(-4vw, -2vh) scale(1.08); }
}

.fin-sun-wrap {
    position: absolute;
    left: 50%;
    bottom: 35vh;
    transform: translateX(-50%);
    width: 310px;
    height: 155px;
    overflow: hidden;
    opacity: 0.62;
}
.fin-sun {
    width: 310px;
    height: 310px;
    border-radius: 50%;
    background:
        repeating-linear-gradient(180deg, transparent 0px, transparent 15px, #12032f 15px, #12032f 21px),
        linear-gradient(180deg, #ffdd57 0%, #ff2bd6 48%, #7c3aed 100%);
    box-shadow: 0 0 85px rgba(255, 43, 214, 0.62), 0 0 130px rgba(0, 229, 255, 0.25);
    animation: finSunPulse 6s ease-in-out infinite;
}
@keyframes finSunPulse {
    0%, 100% { filter: brightness(1); }
    50% { filter: brightness(1.18); }
}

.fin-skyline {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 35vh;
    width: 100%;
    height: 210px;
    opacity: 0.88;
}

.fin-horizon-glow {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 35vh;
    height: 3px;
    background: linear-gradient(90deg, transparent 0%, #ff2bd6 22%, #00e5ff 50%, #ff2bd6 78%, transparent 100%);
    box-shadow: 0 0 18px #00e5ff, 0 0 42px #ff2bd6, 0 0 75px rgba(0, 229, 255, 0.45);
}

.fin-grid-wrap {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 35.5vh;
    perspective: 390px;
    overflow: hidden;
    background: linear-gradient(180deg, rgba(22, 4, 58, 0.92) 0%, rgba(7, 0, 24, 0.98) 100%);
}
.fin-grid-plane {
    position: absolute;
    left: -50%;
    right: -50%;
    top: -15%;
    height: 240%;
    transform-origin: center top;
    transform: rotateX(76deg);
    background-image:
        linear-gradient(to right, rgba(0, 229, 255, 0.42) 1.5px, transparent 1.5px),
        linear-gradient(to bottom, rgba(255, 43, 214, 0.5) 1.5px, transparent 1.5px);
    background-size: 64px 52px;
    animation: finGridMove 2.8s linear infinite;
    -webkit-mask-image: linear-gradient(to bottom, rgba(0,0,0,0.95) 0%, rgba(0,0,0,0.65) 55%, transparent 100%);
    mask-image: linear-gradient(to bottom, rgba(0,0,0,0.95) 0%, rgba(0,0,0,0.65) 55%, transparent 100%);
}
@keyframes finGridMove {
    0% { background-position: 0px 0px; }
    100% { background-position: 0px 52px; }
}

.fin-dot-trails {
    position: absolute;
    inset: 0;
    overflow: hidden;
}
.fin-trail {
    position: absolute;
    top: -140px;
    width: 6px;
    height: 150px;
    background-repeat: repeat-y;
    background-size: 6px 16px;
    -webkit-mask-image: linear-gradient(to bottom, transparent 0%, #000 35%, #000 85%, transparent 100%);
    mask-image: linear-gradient(to bottom, transparent 0%, #000 35%, #000 85%, transparent 100%);
    animation: finRainFall linear infinite;
    opacity: 0.72;
}
.fin-trail.cyan {
    background-image: radial-gradient(circle, #00e5ff 2px, transparent 2.4px);
    filter: drop-shadow(0 0 6px #00e5ff);
}
.fin-trail.pink {
    background-image: radial-gradient(circle, #ff2bd6 2px, transparent 2.4px);
    filter: drop-shadow(0 0 6px #ff2bd6);
}
@keyframes finRainFall {
    0% { transform: translateY(-20vh); opacity: 0; }
    15% { opacity: 0.78; }
    85% { opacity: 0.72; }
    100% { transform: translateY(118vh); opacity: 0; }
}

.fin-particle {
    position: absolute;
    bottom: -10px;
    width: 4px;
    height: 4px;
    border-radius: 50%;
    background: #00e5ff;
    box-shadow: 0 0 10px #00e5ff;
    animation: finParticleRise linear infinite;
    opacity: 0;
}
.fin-particle.p-pink {
    background: #ff2bd6;
    box-shadow: 0 0 10px #ff2bd6;
}
@keyframes finParticleRise {
    0% { transform: translateY(0) scale(0.7); opacity: 0; }
    20% { opacity: 0.85; }
    80% { opacity: 0.65; }
    100% { transform: translateY(-88vh) scale(1.2); opacity: 0; }
}

.fin-scanlines {
    position: absolute;
    inset: 0;
    background: repeating-linear-gradient(180deg, rgba(255,255,255,0.03) 0px, rgba(255,255,255,0.03) 1px, transparent 1px, transparent 4px);
    opacity: 0.45;
}

.stApp [data-testid="stHorizontalBlock"],
.fin-auth-nav {
    position: relative !important;
    z-index: 5 !important;
}

.fin-auth-nav {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 16px !important;
    padding: 10px 22px !important;
    margin: 0 0 14px 0 !important;
    border: 1px solid rgba(192, 132, 252, 0.35) !important;
    border-bottom: 1.5px solid rgba(0, 229, 255, 0.52) !important;
    background: linear-gradient(90deg, rgba(16, 4, 46, 0.84) 0%, rgba(44, 8, 92, 0.72) 50%, rgba(10, 16, 48, 0.84) 100%) !important;
    backdrop-filter: blur(12px) !important;
    border-radius: 14px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.48), 0 0 18px rgba(0, 229, 255, 0.14) !important;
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
    text-shadow: 0 0 12px rgba(255, 43, 214, 0.65) !important;
}
.fin-nav-pill {
    display: inline-flex !important;
    align-items: center !important;
    gap: 7px !important;
    background: #ffffff !important;
    color: #2e1065 !important;
    padding: 5px 15px !important;
    border-radius: 999px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    box-shadow: 0 0 16px rgba(0, 229, 255, 0.45) !important;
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
    padding-top: 8px !important;
}
.fin-console-3d-wrap {
    position: relative !important;
    width: 100% !important;
    max-width: 540px !important;
    perspective: 1100px !important;
}
.fin-console-float {
    width: 100% !important;
    transform-style: preserve-3d !important;
    animation: finConsole3D 6.2s ease-in-out infinite !important;
    filter: drop-shadow(0 22px 26px rgba(0, 0, 0, 0.72)) drop-shadow(0 0 24px rgba(192, 38, 211, 0.42)) !important;
}
@keyframes finConsole3D {
    0%, 100% { transform: translateY(0px) rotateY(10deg) rotateX(6deg) rotateZ(-4deg); }
    50% { transform: translateY(-13px) rotateY(-6deg) rotateX(2deg) rotateZ(-1deg); }
}
.fin-holo-badge {
    position: absolute !important;
    padding: 5px 11px !important;
    border-radius: 999px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 10.5px !important;
    font-weight: 700 !important;
    letter-spacing: 0.5px !important;
    backdrop-filter: blur(8px) !important;
    z-index: 4 !important;
    white-space: nowrap !important;
}
.fin-holo-badge.b1 {
    top: 10px;
    left: 2px;
    background: rgba(8, 16, 44, 0.78);
    border: 1.5px solid #00e5ff;
    color: #67e8f9;
    box-shadow: 0 0 14px rgba(0, 229, 255, 0.42);
    animation: finBadgeFloat 4.2s ease-in-out infinite;
}
.fin-holo-badge.b2 {
    top: 28px;
    right: -2px;
    background: rgba(16, 36, 32, 0.78);
    border: 1.5px solid #10b981;
    color: #6ee7b7;
    box-shadow: 0 0 14px rgba(16, 185, 129, 0.42);
    animation: finBadgeFloat 5s ease-in-out infinite reverse;
}
.fin-holo-badge.b3 {
    bottom: 24px;
    right: 12px;
    background: rgba(46, 8, 68, 0.78);
    border: 1.5px solid #ff2bd6;
    color: #f5d0fe;
    box-shadow: 0 0 14px rgba(255, 43, 214, 0.42);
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
    max-width: 470px !important;
    height: 46px !important;
    margin-top: -6px !important;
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
    width: 420px;
    height: 120px;
    border: 2.5px solid #00e5ff;
    box-shadow: 0 0 22px rgba(0, 229, 255, 0.75), inset 0 0 22px rgba(255, 43, 214, 0.45);
    animation: finRingPulse 3.6s ease-in-out infinite;
}
.fin-ring.r2 {
    width: 310px;
    height: 86px;
    border: 2px dashed #ff2bd6;
    box-shadow: 0 0 18px rgba(255, 43, 214, 0.65);
    animation: finRingSpin 10s linear infinite;
}
@keyframes finRingPulse {
    0%, 100% { opacity: 0.78; transform: rotateX(74deg) scale(1); }
    50% { opacity: 1; transform: rotateX(74deg) scale(1.04); }
}
@keyframes finRingSpin {
    0% { transform: rotateX(74deg) rotateZ(0deg); }
    100% { transform: rotateX(74deg) rotateZ(360deg); }
}

.fin-hero-tagline {
    max-width: 490px !important;
    margin-top: 10px !important;
    text-align: center !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 13px !important;
    line-height: 1.5 !important;
    font-weight: 700 !important;
    color: #f3e8ff !important;
    text-shadow: 0 2px 12px rgba(0, 0, 0, 0.9), 0 0 12px rgba(192, 132, 252, 0.4) !important;
}

.stApp div[data-testid="stForm"] {
    border: 2.5px solid transparent !important;
    border-radius: 24px !important;
    padding: 26px 26px 22px 26px !important;
    background-image:
        linear-gradient(160deg, rgba(102, 12, 152, 0.84) 0%, rgba(48, 8, 98, 0.88) 54%, rgba(20, 6, 62, 0.92) 100%),
        linear-gradient(130deg, #ff2bd6 0%, #8b5cf6 48%, #00e5ff 100%) !important;
    background-origin: border-box !important;
    background-clip: padding-box, border-box !important;
    backdrop-filter: blur(18px) !important;
    box-shadow:
        -12px 0 36px rgba(255, 43, 214, 0.28),
        12px 0 36px rgba(0, 229, 255, 0.26),
        0 24px 60px rgba(0, 0, 0, 0.62) !important;
}

.fin-card-title {
    text-align: center !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 28px !important;
    font-weight: 700 !important;
    letter-spacing: 3px !important;
    color: #ffffff !important;
    margin: 0 0 4px 0 !important;
    text-shadow: 0 0 18px rgba(0, 229, 255, 0.55), 0 0 8px rgba(255, 43, 214, 0.45) !important;
}
.fin-card-sub {
    text-align: center !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 600 !important;
    color: #e9d5ff !important;
    opacity: 0.9 !important;
    margin: 0 0 14px 0 !important;
}

.stApp div[data-testid="stForm"] [data-testid="stTextInput"] label,
.stApp div[data-testid="stForm"] [data-testid="stTextInput"] label p {
    color: #f3e8ff !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    text-align: left !important;
    font-style: normal !important;
    margin-bottom: 3px !important;
}

.stApp div[data-testid="stForm"] [data-testid="stTextInputRootElement"],
.stApp div[data-testid="stForm"] [data-baseweb="input"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border: 2px solid rgba(255, 255, 255, 0.96) !important;
    border-radius: 999px !important;
    min-height: 44px !important;
    height: 44px !important;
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
    border-left: none !important;
    border-right: none !important;
    border-top: none !important;
    border-bottom: none !important;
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
    height: 40px !important;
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
    min-height: 32px !important;
    height: 32px !important;
    width: 34px !important;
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
    margin-top: 12px !important;
}
.stApp div[data-testid="stFormSubmitButton"] > button {
    width: 82% !important;
    min-height: 46px !important;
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
    box-shadow: 0 0 24px rgba(0, 229, 255, 0.52), 0 0 16px rgba(255, 43, 214, 0.45) !important;
    transition: transform 0.16s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
}
.stApp div[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px) !important;
    border-color: #ffffff !important;
    box-shadow: 0 0 32px rgba(0, 229, 255, 0.8), 0 0 22px rgba(255, 43, 214, 0.72) !important;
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
    font-family: 'Nunito', sans-serif !important;
    font-size: 11px !important;
    color: #ddd6fe !important;
    opacity: 0.82 !important;
    margin: 10px 0 0 0 !important;
}

.stApp div[data-testid="stButton"] {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
}
.stApp div[data-testid="stButton"] > button {
    width: auto !important;
    background: rgba(14, 4, 38, 0.65) !important;
    border: 1.5px solid rgba(0, 229, 255, 0.55) !important;
    border-radius: 999px !important;
    color: #67e8f9 !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    padding: 6px 20px !important;
    margin-top: 6px !important;
    box-shadow: 0 0 12px rgba(0, 229, 255, 0.18) !important;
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
    margin-top: 12px !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 13px !important;
    font-weight: 700 !important;
    letter-spacing: 1.6px !important;
    color: #e2e8f0 !important;
    text-shadow: 0 0 10px rgba(0, 229, 255, 0.4) !important;
}
.fin-brand-plus {
    color: #00e5ff !important;
    font-size: 20px !important;
    line-height: 1 !important;
    text-shadow: 0 0 12px #00e5ff !important;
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
}
"""

AUTH_SCENE_HTML = """
<div class="fin-scene">
    <div class="fin-orb fin-orb-pink"></div>
    <div class="fin-orb fin-orb-cyan"></div>
    <div class="fin-sun-wrap"><div class="fin-sun"></div></div>
    <svg class="fin-skyline" viewBox="0 0 1440 210" preserveAspectRatio="xMidYMax slice" xmlns="http://www.w3.org/2000/svg">
        <g fill="#0c0224" stroke="#7e22ce" stroke-opacity="0.4" stroke-width="1">
            <rect x="0" y="95" width="58" height="115"/><rect x="52" y="52" width="44" height="158"/><rect x="92" y="112" width="52" height="98"/>
            <rect x="138" y="34" width="60" height="176"/><polygon points="168,6 172,34 164,34" fill="#ff2bd6" stroke="none"/>
            <rect x="194" y="88" width="48" height="122"/><rect x="238" y="122" width="68" height="88"/><rect x="302" y="76" width="50" height="134"/>
            <rect x="348" y="140" width="90" height="70"/><rect x="434" y="118" width="56" height="92"/><rect x="486" y="148" width="84" height="62"/>
            <rect x="880" y="142" width="76" height="68"/><rect x="952" y="108" width="54" height="102"/><rect x="1002" y="132" width="66" height="78"/>
            <rect x="1064" y="74" width="52" height="136"/><rect x="1112" y="115" width="58" height="95"/>
            <rect x="1166" y="30" width="64" height="180"/><polygon points="1198,2 1202,30 1194,30" fill="#00e5ff" stroke="none"/>
            <rect x="1226" y="90" width="56" height="120"/><rect x="1278" y="58" width="46" height="152"/><rect x="1320" y="110" width="58" height="100"/><rect x="1374" y="72" width="66" height="138"/>
        </g>
        <g fill="#00e5ff" opacity="0.6">
            <rect x="64" y="66" width="4" height="8"/><rect x="76" y="66" width="4" height="8"/><rect x="64" y="84" width="4" height="8"/><rect x="76" y="102" width="4" height="8"/>
            <rect x="150" y="50" width="5" height="6"/><rect x="166" y="50" width="5" height="6"/><rect x="180" y="66" width="5" height="6"/><rect x="150" y="84" width="5" height="6"/><rect x="166" y="102" width="5" height="6"/>
            <rect x="1078" y="90" width="4" height="8"/><rect x="1092" y="90" width="4" height="8"/><rect x="1078" y="112" width="4" height="8"/>
            <rect x="1182" y="48" width="5" height="7"/><rect x="1198" y="48" width="5" height="7"/><rect x="1212" y="68" width="5" height="7"/><rect x="1182" y="88" width="5" height="7"/><rect x="1290" y="76" width="4" height="8"/><rect x="1302" y="96" width="4" height="8"/>
        </g>
        <g fill="#ff2bd6" opacity="0.65">
            <rect x="16" y="112" width="5" height="6"/><rect x="32" y="128" width="5" height="6"/><rect x="104" y="128" width="4" height="7"/><rect x="180" y="122" width="5" height="6"/><rect x="206" y="104" width="4" height="7"/><rect x="316" y="94" width="4" height="7"/>
            <rect x="966" y="126" width="4" height="6"/><rect x="1126" y="130" width="4" height="7"/><rect x="1198" y="112" width="5" height="7"/><rect x="1240" y="108" width="5" height="6"/><rect x="1336" y="128" width="5" height="6"/><rect x="1394" y="92" width="5" height="7"/>
        </g>
    </svg>
    <div class="fin-horizon-glow"></div>
    <div class="fin-grid-wrap"><div class="fin-grid-plane"></div></div>
    <div class="fin-dot-trails">
        <div class="fin-trail cyan" style="left:4%; animation-duration:5.8s; animation-delay:0s;"></div>
        <div class="fin-trail pink" style="left:11%; animation-duration:7.2s; animation-delay:1.8s;"></div>
        <div class="fin-trail cyan" style="left:21%; animation-duration:6.4s; animation-delay:3.2s;"></div>
        <div class="fin-trail pink" style="left:36%; animation-duration:8.1s; animation-delay:0.6s;"></div>
        <div class="fin-trail cyan" style="left:50%; animation-duration:6.0s; animation-delay:2.4s;"></div>
        <div class="fin-trail pink" style="left:57%; animation-duration:7.6s; animation-delay:4.1s;"></div>
        <div class="fin-trail cyan" style="left:82%; animation-duration:6.8s; animation-delay:1.2s;"></div>
        <div class="fin-trail pink" style="left:91%; animation-duration:5.5s; animation-delay:2.9s;"></div>
        <div class="fin-trail cyan" style="left:96%; animation-duration:7.4s; animation-delay:0.4s;"></div>
    </div>
    <div class="fin-particle" style="left:8%; animation-duration:8s; animation-delay:0s;"></div>
    <div class="fin-particle p-pink" style="left:24%; animation-duration:10s; animation-delay:2s;"></div>
    <div class="fin-particle" style="left:43%; animation-duration:9s; animation-delay:4s;"></div>
    <div class="fin-particle p-pink" style="left:62%; animation-duration:11s; animation-delay:1s;"></div>
    <div class="fin-particle" style="left:79%; animation-duration:8.5s; animation-delay:3s;"></div>
    <div class="fin-particle p-pink" style="left:93%; animation-duration:9.5s; animation-delay:5s;"></div>
    <div class="fin-scanlines"></div>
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
            Đấu trường tài chính tương lai — nơi bản lĩnh phân bổ vốn được thử thách và bứt phá qua từng vòng thị trường.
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
