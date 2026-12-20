import os
import re
import html
import streamlit as st
import streamlit.components.v1 as components
from supabase import create_client
INTERNAL_EMAIL_DOMAIN = "fincity2077.app"
AUTH_PAGE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=JetBrains+Mono:wght@600;700&family=Nunito:wght@600;700;800&display=swap');
html, body {
    margin: 0 !important;
    padding: 0 !important;
    background: #1d0830 !important;
    overflow-x: hidden !important;
    overscroll-behavior: none !important;
}
.stApp {
    margin: 0 !important;
    padding: 0 !important;
    min-height: 100vh !important;
    background: #1d0830 !important;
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
    background-color: #1d0830;
}
.fp-sky {
    position: absolute;
    inset: 0;
    z-index: 0;
    background: linear-gradient(
        180deg,
        #962994 0%,
        #cc459e 18%,
        #e86f8b 37%,
        #f59b73 56%,
        #fbd08d 70%,
        #752f69 75%,
        #220a35 100%
    );
}
.fp-stars {
    position: absolute;
    inset: 0 0 38vh 0;
    z-index: 1;
}
.fp-star {
    position: absolute;
    border-radius: 50%;
    background: #fffbeb;
    box-shadow: 0 0 7px rgba(254, 240, 138, 0.92);
    animation: fpTwinkle ease-in-out infinite alternate;
}
@keyframes fpTwinkle {
    0% { opacity: 0.22; transform: scale(0.7); }
    100% { opacity: 1; transform: scale(1.45); }
}
.fp-clouds {
    position: absolute;
    left: 0;
    width: 200%;
    z-index: 1;
    pointer-events: none;
    will-change: transform;
}
.fp-clouds svg {
    display: block;
    width: 100%;
    height: 100%;
}
.fp-clouds-back {
    top: 8vh;
    height: 30vh;
    opacity: 0.34;
    animation: fpCloudScrollL 34s linear infinite;
}
.fp-clouds-front {
    top: 30vh;
    height: 26vh;
    opacity: 0.30;
    animation: fpCloudScrollR 24s linear infinite;
}
@keyframes fpCloudScrollL {
    0% { transform: translate3d(0%, 0, 0); }
    100% { transform: translate3d(-50%, 0, 0); }
}
@keyframes fpCloudScrollR {
    0% { transform: translate3d(-50%, 0, 0); }
    100% { transform: translate3d(0%, 0, 0); }
}
.fp-meteors {
    position: absolute;
    inset: 0 0 42vh 0;
    z-index: 2;
    overflow: hidden;
}
.fp-meteor {
    position: absolute;
    height: 2.5px;
    border-radius: 999px;
    opacity: 0;
    will-change: transform, opacity;
}
.fp-meteor.m1 {
    top: 13vh;
    left: -240px;
    width: 220px;
    background: linear-gradient(90deg, transparent 0%, rgba(251, 146, 60, 0.72) 56%, #fef08a 86%, #ffffff 100%);
    box-shadow: 0 0 14px rgba(253, 224, 71, 0.9);
    animation: fpMeteorLR 6.2s linear infinite;
}
.fp-meteor.m2 {
    top: 23vh;
    right: -260px;
    width: 240px;
    background: linear-gradient(270deg, transparent 0%, rgba(244, 114, 182, 0.72) 58%, #fde68a 88%, #ffffff 100%);
    box-shadow: 0 0 14px rgba(251, 113, 133, 0.85);
    animation: fpMeteorRL 7.8s linear infinite 2.1s;
}
.fp-meteor.m3 {
    top: 7vh;
    left: -200px;
    width: 175px;
    background: linear-gradient(90deg, transparent 0%, rgba(253, 186, 116, 0.65) 55%, #fffbeb 92%, #ffffff 100%);
    box-shadow: 0 0 12px rgba(254, 240, 138, 0.85);
    animation: fpMeteorLR 9.6s linear infinite 4.4s;
}
@keyframes fpMeteorLR {
    0% { transform: rotate(12deg) translate3d(0, 0, 0); opacity: 0; }
    4% { opacity: 1; }
    22% { opacity: 0.95; }
    28% { transform: rotate(12deg) translate3d(135vw, 0, 0); opacity: 0; }
    100% { transform: rotate(12deg) translate3d(135vw, 0, 0); opacity: 0; }
}
@keyframes fpMeteorRL {
    0% { transform: rotate(-11deg) translate3d(0, 0, 0); opacity: 0; }
    5% { opacity: 1; }
    22% { opacity: 0.92; }
    29% { transform: rotate(-11deg) translate3d(-135vw, 0, 0); opacity: 0; }
    100% { transform: rotate(-11deg) translate3d(-135vw, 0, 0); opacity: 0; }
}
.fp-planet {
    position: absolute;
    z-index: 2;
    will-change: transform;
    animation: fpPlanetFloat 11s ease-in-out infinite;
}
.fp-planet svg {
    position: relative;
    z-index: 1;
    display: block;
    width: 100%;
    height: 100%;
    overflow: visible;
}
.fp-planet-lg {
    top: -4vh;
    left: 3.5vw;
    width: clamp(148px, 19vw, 278px);
    height: clamp(148px, 19vw, 278px);
    filter: drop-shadow(12px 10px 32px rgba(253, 210, 150, 0.50));
}
.fp-planet-sm {
    top: 7vh;
    right: 9.5vw;
    width: clamp(76px, 9.6vw, 142px);
    height: clamp(76px, 9.6vw, 142px);
    filter: drop-shadow(-8px 6px 22px rgba(254, 215, 170, 0.45));
    animation-duration: 13s;
    animation-delay: -4s;
}
.fp-orbit-tilt {
    position: absolute;
    inset: -19%;
    z-index: 2;
    transform: perspective(760px) rotateX(74deg) rotateY(-18deg);
    transform-style: preserve-3d;
    pointer-events: none;
}
.fp-orbit-sm {
    inset: -26%;
    transform: perspective(600px) rotateX(70deg) rotateY(22deg);
}
.fp-orbit-spin {
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    border: 2.2px solid rgba(254, 240, 138, 0.42);
    border-top-color: rgba(255, 251, 235, 0.92);
    border-right-color: rgba(251, 146, 60, 0.72);
    box-shadow: 0 0 18px rgba(253, 224, 71, 0.30);
    animation: fpOrbitSpin 10s linear infinite;
    will-change: transform;
}
.fp-spin-rev {
    border-width: 1.8px;
    border-color: rgba(253, 186, 116, 0.38);
    border-top-color: rgba(255, 251, 235, 0.9);
    animation-duration: 13s;
    animation-direction: reverse;
}
.fp-orbit-moon {
    position: absolute;
    top: -8px;
    left: 50%;
    width: 16px;
    height: 16px;
    margin-left: -8px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #ffffff 0%, #fef08a 60%, #f59e0b 100%);
    box-shadow: 0 0 18px 6px rgba(253, 224, 71, 0.85);
}
.fp-moon-sm {
    top: -6px;
    width: 11px;
    height: 11px;
    margin-left: -5.5px;
    background: #fffbeb;
    box-shadow: 0 0 12px 4px rgba(251, 146, 60, 0.85);
}
@keyframes fpOrbitSpin {
    0% { transform: rotateZ(0deg); }
    100% { transform: rotateZ(360deg); }
}
@keyframes fpPlanetFloat {
    0%, 100% { transform: translate3d(0, 0, 0); }
    50% { transform: translate3d(0, -14px, 0); }
}
.fp-sun-wrap {
    position: absolute;
    left: 50%;
    bottom: 11vh;
    width: clamp(250px, 32vw, 450px);
    height: clamp(250px, 32vw, 450px);
    transform: translateX(-50%);
    border-radius: 50%;
    z-index: 2;
    background: radial-gradient(
        circle,
        rgba(255, 253, 240, 0.96) 0%,
        rgba(254, 240, 178, 0.64) 44%,
        rgba(251, 191, 36, 0.18) 65%,
        rgba(251, 191, 36, 0) 76%
    );
    animation: fpSunPulse 5.2s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
.fp-sun-rays {
    position: absolute;
    left: 50%;
    top: 50%;
    width: 240%;
    height: 240%;
    margin-left: -120%;
    margin-top: -120%;
    border-radius: 50%;
    background: repeating-conic-gradient(
        from 0deg,
        rgba(255, 247, 205, 0.28) 0deg 8deg,
        rgba(255, 247, 205, 0) 8deg 24deg
    );
    -webkit-mask-image: radial-gradient(circle, rgba(0, 0, 0, 0.9) 10%, rgba(0, 0, 0, 0.48) 46%, transparent 72%);
    mask-image: radial-gradient(circle, rgba(0, 0, 0, 0.9) 10%, rgba(0, 0, 0, 0.48) 46%, transparent 72%);
    animation: fpRaysSpin 28s linear infinite;
    will-change: transform;
}
.fp-sun-disc {
    position: absolute;
    left: 50%;
    top: 50%;
    width: 58%;
    height: 58%;
    transform: translate(-50%, -50%);
    border-radius: 50%;
    background: radial-gradient(circle at 50% 42%, #ffffff 0%, #fffbeb 62%, #fde68a 100%);
    box-shadow: 0 0 65px 18px rgba(254, 240, 138, 0.80);
}
@keyframes fpRaysSpin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
@keyframes fpSunPulse {
    0% { transform: translateX(-50%) scale(0.95); opacity: 0.90; }
    100% { transform: translateX(-50%) scale(1.07); opacity: 1; }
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
    left: -12%;
    right: -12%;
    bottom: 20vh;
    height: 20vh;
    z-index: 3;
    background: radial-gradient(
        ellipse at 50% 70%,
        rgba(255, 243, 196, 0.72) 0%,
        rgba(251, 166, 130, 0.34) 40%,
        transparent 74%
    );
    filter: blur(20px);
    animation: fpMistDrift 9s ease-in-out infinite alternate;
    will-change: transform, opacity;
}
@keyframes fpMistDrift {
    0% { transform: translate3d(-4%, 0, 0) scaleX(0.96); opacity: 0.78; }
    100% { transform: translate3d(4%, -10px, 0) scaleX(1.06); opacity: 1; }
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
    filter: drop-shadow(0 18px 24px rgba(34, 9, 48, 0.44));
}
.fp-float-rock svg {
    display: block;
    width: 100%;
    height: 100%;
}
.fp-fr-left {
    left: 33vw;
    top: 16vh;
    width: clamp(84px, 9.4vw, 148px);
    animation: fpFloatA 6.4s ease-in-out infinite;
}
.fp-fr-left-sm {
    left: 44vw;
    top: 17vh;
    width: clamp(46px, 4.9vw, 76px);
    animation: fpFloatC 5.2s ease-in-out infinite -1.5s;
}
.fp-fr-right {
    left: 55.5vw;
    top: 18vh;
    width: clamp(124px, 14vw, 224px);
    animation: fpFloatB 7.8s ease-in-out infinite;
}
.fp-fr-right-sm {
    left: 69vw;
    top: 25vh;
    width: clamp(56px, 6.4vw, 98px);
    animation: fpFloatC 5.8s ease-in-out infinite -2.6s;
}
.fp-shard {
    position: absolute;
    background: linear-gradient(155deg, #f59e0b 0%, #c04e7e 34%, #521d5b 76%, #2f0f40 100%);
    clip-path: polygon(18% 8%, 84% 18%, 96% 64%, 56% 96%, 10% 72%);
    box-shadow: 0 0 10px rgba(251, 191, 36, 0.25);
    will-change: transform;
}
.fp-sh-1 { left: 25vw; top: 22vh; width: 15px; height: 15px; animation: fpFloatC 4.6s ease-in-out infinite -0.4s; }
.fp-sh-2 { left: 30vw; top: 14vh; width: 12px; height: 14px; animation: fpFloatA 5.4s ease-in-out infinite -2.2s; }
.fp-sh-3 { left: 40vw; top: 12vh; width: 18px; height: 16px; animation: fpFloatB 6.1s ease-in-out infinite -1.1s; }
.fp-sh-4 { left: 48.5vw; top: 24vh; width: 12px; height: 11px; animation: fpFloatC 4.4s ease-in-out infinite -3.6s; }
.fp-sh-5 { left: 53vw; top: 28vh; width: 16px; height: 14px; animation: fpFloatA 5.1s ease-in-out infinite -0.9s; }
.fp-sh-6 { left: 61vw; top: 12vh; width: 14px; height: 12px; animation: fpFloatB 5.6s ease-in-out infinite -2.7s; }
.fp-sh-7 { left: 74vw; top: 19vh; width: 19px; height: 16px; animation: fpFloatA 6.4s ease-in-out infinite -1.8s; }
.fp-sh-8 { left: 84vw; top: 29vh; width: 14px; height: 14px; animation: fpFloatC 4.9s ease-in-out infinite -3.2s; }
.fp-sh-9 { left: 89vw; top: 22vh; width: 11px; height: 12px; animation: fpFloatB 5.3s ease-in-out infinite -0.5s; }
.fp-sh-10 { left: 10vw; top: 38vh; width: 15px; height: 13px; animation: fpFloatB 6.0s ease-in-out infinite -2.9s; }
.fp-sh-11 { left: 94vw; top: 36vh; width: 16px; height: 14px; animation: fpFloatA 5.7s ease-in-out infinite -1.4s; }
@keyframes fpFloatA {
    0%, 100% { transform: translate3d(0, 6px, 0) rotateX(6deg) rotateY(-9deg) rotateZ(-2.5deg); }
    50% { transform: translate3d(0, -24px, 32px) rotateX(-4deg) rotateY(12deg) rotateZ(3.5deg); }
}
@keyframes fpFloatB {
    0%, 100% { transform: translate3d(-4px, 8px, 0) rotateX(7deg) rotateY(10deg) rotateZ(2deg); }
    50% { transform: translate3d(8px, -28px, 36px) rotateX(-5deg) rotateY(-9deg) rotateZ(-3deg); }
}
@keyframes fpFloatC {
    0%, 100% { transform: translate3d(0, 4px, 0) rotateZ(-4deg); }
    50% { transform: translate3d(-8px, -20px, 24px) rotateZ(12deg); }
}
.fp-ground-wrap {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 27.5vh;
    z-index: 5;
    overflow: hidden;
    perspective: 400px;
    perspective-origin: 50% 0%;
    background: linear-gradient(180deg, #7f3870 0%, #4d1f59 32%, #2b1040 72%, #190829 100%);
    border-top: 1.5px solid rgba(254, 215, 170, 0.44);
    box-shadow: inset 0 18px 40px rgba(253, 186, 116, 0.16);
}
.fp-ground-3d {
    position: absolute;
    left: -120%;
    right: -120%;
    bottom: 0;
    height: 310%;
    transform-origin: 50% 100%;
    transform: rotateX(69deg);
    background-image:
        linear-gradient(to right, rgba(253, 186, 116, 0.25) 2px, transparent 2px),
        linear-gradient(to bottom, rgba(253, 224, 71, 0.24) 2px, transparent 2px);
    background-size: 112px 68px;
    animation: fpFloorGlide 3.4s linear infinite;
    z-index: 1;
    will-change: background-position;
}
@keyframes fpFloorGlide {
    0% { background-position: 0px 0px; }
    100% { background-position: 0px 68px; }
}
.fp-ground-svg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 2;
}
.fp-pool-anim {
    animation: fpPoolPulse 2.8s ease-in-out infinite alternate;
    transform-box: fill-box;
    transform-origin: center;
}
.fp-pool-anim.d2 { animation-delay: -1.1s; }
.fp-pool-anim.d3 { animation-delay: -1.9s; }
@keyframes fpPoolPulse {
    0% { opacity: 0.78; transform: scale(0.94); }
    100% { opacity: 1; transform: scale(1.10); }
}
.fp-ripple {
    fill: none;
    stroke: #fde047;
    stroke-width: 2.2;
    transform-box: fill-box;
    transform-origin: center;
    animation: fpRippleOut 3.2s ease-out infinite;
    will-change: transform, opacity;
}
.fp-ripple.r-b { stroke: #fb923c; animation-delay: -1.1s; }
.fp-ripple.r-c { stroke: #fef08a; animation-delay: -2.1s; }
@keyframes fpRippleOut {
    0% { transform: scale(0.55); opacity: 0.92; }
    100% { transform: scale(2.15); opacity: 0; }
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
    bottom: 2vh;
    border-radius: 50%;
    opacity: 0;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
    will-change: transform, opacity;
}
.fp-ember.ea { animation-name: fpEmberRiseA; }
.fp-ember.eb { animation-name: fpEmberRiseB; }
@keyframes fpEmberRiseA {
    0% { transform: translate3d(0, 0, 0) scale(0.6); opacity: 0; }
    15% { opacity: 0.95; }
    50% { transform: translate3d(26px, -48vh, 0) scale(1.12); opacity: 0.85; }
    85% { opacity: 0.55; }
    100% { transform: translate3d(-12px, -94vh, 0) scale(0.8); opacity: 0; }
}
@keyframes fpEmberRiseB {
    0% { transform: translate3d(0, 0, 0) scale(0.65); opacity: 0; }
    15% { opacity: 0.92; }
    50% { transform: translate3d(-24px, -46vh, 0) scale(1.18); opacity: 0.82; }
    85% { opacity: 0.50; }
    100% { transform: translate3d(18px, -94vh, 0) scale(0.85); opacity: 0; }
}
.fp-vignette {
    position: absolute;
    inset: 0;
    z-index: 8;
    background: radial-gradient(
        ellipse at 50% 48%,
        transparent 42%,
        rgba(24, 6, 38, 0.46) 100%
    );
}
@media (max-width: 900px) {
    .fp-planet-lg { left: -4vw; top: -2vh; }
    .fp-planet-sm { right: 3vw; top: 8vh; }
    .fp-fr-left { left: 16vw; top: 18vh; }
    .fp-fr-right { left: 54vw; top: 20vh; }
    .fp-fr-right-sm { left: 74vw; top: 26vh; }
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
    border: 1px solid rgba(251, 146, 60, 0.34) !important;
    border-bottom: 1.5px solid rgba(253, 224, 71, 0.62) !important;
    background: linear-gradient(90deg, rgba(40, 11, 58, 0.86) 0%, rgba(72, 22, 84, 0.78) 50%, rgba(42, 12, 60, 0.86) 100%) !important;
    backdrop-filter: blur(12px) !important;
    border-radius: 14px !important;
    box-shadow: 0 10px 30px rgba(18, 5, 28, 0.50), 0 0 22px rgba(251, 191, 36, 0.16) !important;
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
    color: #fdba74 !important;
    text-transform: uppercase !important;
}
.fin-nav-brand {
    color: #fef3c7 !important;
    font-size: 14.5px !important;
    letter-spacing: 1.8px !important;
    text-shadow: 0 0 14px rgba(244, 114, 182, 0.75) !important;
}
.fin-nav-pill {
    display: inline-flex !important;
    align-items: center !important;
    gap: 7px !important;
    background: #fff7ed !important;
    color: #4a145c !important;
    padding: 4px 14px !important;
    border-radius: 999px !important;
    border: 1px solid rgba(253, 224, 71, 0.85) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    box-shadow: 0 0 16px rgba(253, 224, 71, 0.44) !important;
    white-space: nowrap !important;
    flex-shrink: 0 !important;
}
.fin-live-dot {
    display: inline-block !important;
    width: 8px !important;
    height: 8px !important;
    border-radius: 50% !important;
    background: #84cc16 !important;
    box-shadow: 0 0 9px #a3e635 !important;
    animation: finLiveBlink 1.3s ease-in-out infinite !important;
}
@keyframes finLiveBlink {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.42; transform: scale(0.76); }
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
    animation: finConsole3D 5.2s ease-in-out infinite !important;
    filter: drop-shadow(0 22px 26px rgba(22, 5, 36, 0.72)) drop-shadow(0 0 28px rgba(251, 146, 60, 0.36)) !important;
}
@keyframes finConsole3D {
    0%, 100% { transform: translateY(2px) rotateY(11deg) rotateX(7deg) rotateZ(-4deg); }
    50% { transform: translateY(-14px) rotateY(-8deg) rotateX(2deg) rotateZ(-0.5deg); }
}
.fin-holo-badge {
    position: absolute !important;
    padding: 4px 11px !important;
    border-radius: 999px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 10px !important;
    font-weight: 700 !important;
    letter-spacing: 0.5px !important;
    backdrop-filter: blur(10px) !important;
    z-index: 4 !important;
    white-space: nowrap !important;
}
.fin-holo-badge.b1 {
    top: 8px;
    left: 2px;
    background: rgba(42, 12, 58, 0.84);
    border: 1.5px solid #fde047;
    color: #fef08a;
    box-shadow: 0 0 16px rgba(253, 224, 71, 0.44);
    animation: finBadgeFloat 3.6s ease-in-out infinite;
}
.fin-holo-badge.b2 {
    top: 24px;
    right: -4px;
    background: rgba(40, 18, 52, 0.84);
    border: 1.5px solid #bef264;
    color: #ecfccb;
    box-shadow: 0 0 16px rgba(190, 242, 100, 0.40);
    animation: finBadgeFloat 4.4s ease-in-out infinite reverse;
}
.fin-holo-badge.b3 {
    bottom: 20px;
    right: 8px;
    background: rgba(52, 12, 62, 0.84);
    border: 1.5px solid #fb7185;
    color: #ffe4e6;
    box-shadow: 0 0 16px rgba(251, 113, 133, 0.46);
    animation: finBadgeFloat 4.0s ease-in-out infinite;
}
@keyframes finBadgeFloat {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-9px); }
}
.fin-chart-line {
    stroke-dasharray: 420;
    stroke-dashoffset: 0;
    animation: finChartDraw 3.1s ease-in-out infinite;
}
@keyframes finChartDraw {
    0% { stroke-dashoffset: 420; opacity: 0.75; }
    45% { stroke-dashoffset: 0; opacity: 1; }
    85% { stroke-dashoffset: 0; opacity: 1; }
    100% { stroke-dashoffset: -420; opacity: 0.6; }
}
.fin-screen-scan {
    animation: finScanSweep 4.2s ease-in-out infinite;
}
@keyframes finScanSweep {
    0% { transform: translateX(-110px); opacity: 0; }
    20% { opacity: 0.16; }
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
    border: 2.5px solid #fde047;
    box-shadow: 0 0 24px rgba(253, 224, 71, 0.80), inset 0 0 24px rgba(251, 113, 133, 0.55);
    animation: finRingPulse 3.0s ease-in-out infinite;
}
.fin-ring.r2 {
    width: 280px;
    height: 78px;
    border: 2px dashed #fb7185;
    box-shadow: 0 0 18px rgba(251, 113, 133, 0.72);
    animation: finRingSpin 7.5s linear infinite;
}
@keyframes finRingPulse {
    0%, 100% { opacity: 0.82; transform: rotateX(74deg) scale(1); }
    50% { opacity: 1; transform: rotateX(74deg) scale(1.07); }
}
@keyframes finRingSpin {
    0% { transform: rotateX(74deg) rotateZ(0deg); }
    100% { transform: rotateX(74deg) rotateZ(360deg); }
}
.fin-hero-tagline {
    max-width: 500px !important;
    margin-top: 8px !important;
    padding: 7px 18px !important;
    background: rgba(42, 12, 58, 0.78) !important;
    border: 1px solid rgba(253, 224, 71, 0.36) !important;
    border-radius: 999px !important;
    backdrop-filter: blur(10px) !important;
    box-shadow: 0 8px 24px rgba(20, 5, 32, 0.45), inset 0 1px 0 rgba(255, 243, 199, 0.14) !important;
    text-align: center !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    line-height: 1.45 !important;
    font-weight: 700 !important;
    color: #fef3c7 !important;
    text-shadow: 0 1px 10px rgba(244, 114, 182, 0.42) !important;
}
.stApp div[data-testid="stForm"] {
    border: 2.5px solid transparent !important;
    border-radius: 22px !important;
    padding: 22px 24px 18px 24px !important;
    background-image:
        linear-gradient(160deg, rgba(112, 24, 108, 0.86) 0%, rgba(58, 14, 78, 0.90) 54%, rgba(28, 8, 48, 0.94) 100%),
        linear-gradient(130deg, #f472b6 0%, #fb923c 50%, #fde047 100%) !important;
    background-origin: border-box !important;
    background-clip: padding-box, border-box !important;
    backdrop-filter: blur(18px) !important;
    animation: finCardAura 5.2s ease-in-out infinite !important;
}
@keyframes finCardAura {
    0%, 100% {
        box-shadow:
            -10px 0 34px rgba(244, 114, 182, 0.28),
            10px 0 34px rgba(251, 191, 36, 0.26),
            0 24px 60px rgba(14, 4, 24, 0.65);
    }
    50% {
        box-shadow:
            -14px 0 42px rgba(251, 146, 60, 0.36),
            14px 0 42px rgba(253, 224, 71, 0.36),
            0 24px 64px rgba(14, 4, 24, 0.72);
    }
}
.fin-card-title {
    text-align: center !important;
    background: transparent !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 27px !important;
    font-weight: 700 !important;
    letter-spacing: 3px !important;
    color: #fffbeb !important;
    margin: 0 0 3px 0 !important;
    text-shadow: 0 0 18px rgba(253, 224, 71, 0.48), 0 0 10px rgba(244, 114, 182, 0.46) !important;
}
.fin-card-sub {
    text-align: center !important;
    background: transparent !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    color: #ffedd5 !important;
    opacity: 0.92 !important;
    margin: 0 0 10px 0 !important;
}
.stApp div[data-testid="stForm"] [data-testid="stTextInput"] label,
.stApp div[data-testid="stForm"] [data-testid="stTextInput"] label p {
    color: #fde68a !important;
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
    background: #fffaf5 !important;
    background-color: #fffaf5 !important;
    border: 2px solid rgba(255, 247, 237, 0.96) !important;
    border-radius: 999px !important;
    min-height: 42px !important;
    height: 42px !important;
    overflow: hidden !important;
    padding: 0 6px 0 8px !important;
    box-shadow: 0 5px 18px rgba(22, 5, 34, 0.44), 0 0 12px rgba(251, 191, 36, 0.22) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    display: flex !important;
    align-items: center !important;
}
.stApp div[data-testid="stForm"] [data-baseweb="input"]:focus-within {
    border-color: #fbbf24 !important;
    box-shadow: 0 0 0 3px rgba(251, 191, 36, 0.36), 0 0 22px rgba(244, 114, 182, 0.42) !important;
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
    color: #2b0b3d !important;
    caret-color: #be185d !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    font-style: normal !important;
    text-align: left !important;
    padding: 0 10px 0 12px !important;
    height: 38px !important;
}
.stApp div[data-testid="stForm"] input::placeholder {
    color: #8f6286 !important;
    font-style: normal !important;
    font-weight: 600 !important;
    text-align: left !important;
    opacity: 1 !important;
}
.stApp div[data-testid="stForm"] input:-webkit-autofill {
    -webkit-text-fill-color: #2b0b3d !important;
    -webkit-box-shadow: 0 0 0 1000px #fffaf5 inset !important;
}
.stApp div[data-testid="stForm"] [data-baseweb="input"] button {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    border-radius: 50% !important;
    color: #9d174d !important;
    min-height: 30px !important;
    height: 30px !important;
    width: 32px !important;
    padding: 0 !important;
    margin: 0 4px 0 0 !important;
}
.stApp div[data-testid="stForm"] [data-baseweb="input"] button svg {
    fill: #9d174d !important;
    color: #9d174d !important;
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
    border: 2px solid #fde047 !important;
    background: linear-gradient(90deg, #be185d 0%, #ea580c 54%, #f59e0b 100%) !important;
    color: #fffbeb !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 700 !important;
    font-size: 14.5px !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
    animation: finBtnGlow 3.2s ease-in-out infinite alternate !important;
    transition: transform 0.16s ease, border-color 0.2s ease !important;
}
@keyframes finBtnGlow {
    0% { box-shadow: 0 0 18px rgba(251, 146, 60, 0.50), 0 0 14px rgba(244, 114, 182, 0.40); }
    100% { box-shadow: 0 0 28px rgba(253, 224, 71, 0.72), 0 0 22px rgba(244, 114, 182, 0.58); }
}
.stApp div[data-testid="stFormSubmitButton"] > button:hover {
    transform: translateY(-2px) scale(1.02) !important;
    border-color: #ffffff !important;
}
.stApp div[data-testid="stFormSubmitButton"] > button p {
    color: #fffbeb !important;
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
    color: #fed7aa !important;
    opacity: 0.88 !important;
    margin: 8px 0 0 0 !important;
}
.stApp div[data-testid="stButton"] {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
}
.stApp div[data-testid="stButton"] > button {
    width: auto !important;
    background: rgba(42, 12, 58, 0.78) !important;
    border: 1.5px solid rgba(253, 186, 116, 0.65) !important;
    border-radius: 999px !important;
    color: #fde68a !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    padding: 5px 18px !important;
    margin-top: 4px !important;
    box-shadow: 0 0 14px rgba(251, 191, 36, 0.22) !important;
    transition: all 0.18s ease !important;
}
.stApp div[data-testid="stButton"] > button p {
    color: #fde68a !important;
    font-family: 'Nunito', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
}
.stApp div[data-testid="stButton"] > button:hover {
    border-color: #f472b6 !important;
    background: rgba(190, 24, 93, 0.36) !important;
    box-shadow: 0 0 20px rgba(244, 114, 182, 0.48) !important;
}
.stApp div[data-testid="stButton"] > button:hover p {
    color: #fffbeb !important;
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
    color: #fef3c7 !important;
    text-shadow: 0 0 12px rgba(251, 146, 60, 0.55) !important;
}
.fin-brand-plus {
    color: #fde047 !important;
    font-size: 18px !important;
    line-height: 1 !important;
    text-shadow: 0 0 14px #fbbf24 !important;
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
    background: linear-gradient(135deg, rgba(40, 11, 58, 0.78) 0%, rgba(62, 18, 76, 0.62) 100%) !important;
    border: 1px solid rgba(253, 224, 71, 0.44) !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: 0 8px 24px rgba(18, 5, 28, 0.50), inset 0 0 18px rgba(253, 224, 71, 0.08) !important;
    overflow: hidden !important;
}
.fin-hud-card.c-pink {
    border-color: rgba(244, 114, 182, 0.52) !important;
    box-shadow: 0 8px 24px rgba(18, 5, 28, 0.50), inset 0 0 18px rgba(244, 114, 182, 0.10) !important;
}
.fin-hud-card.c-emerald {
    border-color: rgba(251, 146, 60, 0.52) !important;
    box-shadow: 0 8px 24px rgba(18, 5, 28, 0.50), inset 0 0 18px rgba(251, 146, 60, 0.10) !important;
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
    color: #fef08a !important;
    background: rgba(253, 224, 71, 0.14) !important;
    border: 1px solid rgba(253, 224, 71, 0.60) !important;
    text-shadow: 0 0 10px rgba(253, 224, 71, 0.72) !important;
}
.fin-hud-card.c-pink .fin-hud-num {
    color: #fbcfe8 !important;
    background: rgba(244, 114, 182, 0.16) !important;
    border-color: rgba(244, 114, 182, 0.64) !important;
    text-shadow: 0 0 10px rgba(244, 114, 182, 0.75) !important;
}
.fin-hud-card.c-emerald .fin-hud-num {
    color: #fed7aa !important;
    background: rgba(251, 146, 60, 0.16) !important;
    border-color: rgba(251, 146, 60, 0.64) !important;
    text-shadow: 0 0 10px rgba(251, 146, 60, 0.75) !important;
}
.fin-hud-title {
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 12.5px !important;
    font-weight: 700 !important;
    letter-spacing: 0.9px !important;
    color: #fffbeb !important;
    line-height: 1.2 !important;
}
.fin-hud-desc {
    font-family: 'Nunito', sans-serif !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    color: #f3e0ec !important;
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
    background: rgba(24, 7, 36, 0.92) !important;
    border-top: 1.5px solid rgba(251, 191, 36, 0.64) !important;
    box-shadow: 0 -4px 24px rgba(251, 191, 36, 0.20), 0 -2px 14px rgba(244, 114, 182, 0.22) !important;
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
    background: linear-gradient(90deg, #be185d 0%, #ea580c 100%) !important;
    color: #fffbeb !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-size: 10.5px !important;
    font-weight: 700 !important;
    letter-spacing: 1.3px !important;
    border-right: 1px solid #fde047 !important;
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
    animation: finTickerScroll 24s linear infinite !important;
}
.fin-ticker-item {
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    padding: 0 22px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    color: #fef3c7 !important;
    border-right: 1px solid rgba(253, 186, 116, 0.22) !important;
}
.fin-tk-up { color: #bef264 !important; text-shadow: 0 0 8px rgba(190, 242, 100, 0.55) !important; }
.fin-tk-pink { color: #fda4af !important; text-shadow: 0 0 8px rgba(251, 113, 133, 0.55) !important; }
.fin-tk-cyan { color: #fde047 !important; text-shadow: 0 0 8px rgba(253, 224, 71, 0.55) !important; }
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
        <span class="fp-star" style="left:26%;top:9%;width:3px;height:3px;animation-duration:2.0s;"></span>
        <span class="fp-star" style="left:32%;top:18%;width:2px;height:2px;animation-duration:2.8s;animation-delay:0.6s;"></span>
        <span class="fp-star" style="left:39%;top:7%;width:3px;height:3px;animation-duration:2.3s;animation-delay:1.1s;"></span>
        <span class="fp-star" style="left:46%;top:14%;width:2px;height:2px;animation-duration:3.1s;animation-delay:0.4s;"></span>
        <span class="fp-star" style="left:53%;top:6%;width:3px;height:3px;animation-duration:1.9s;animation-delay:1.6s;"></span>
        <span class="fp-star" style="left:60%;top:15%;width:2.5px;height:2.5px;animation-duration:2.5s;animation-delay:0.8s;"></span>
        <span class="fp-star" style="left:67%;top:8%;width:2.5px;height:2.5px;animation-duration:2.2s;animation-delay:1.3s;"></span>
        <span class="fp-star" style="left:74%;top:19%;width:2px;height:2px;animation-duration:2.9s;animation-delay:0.5s;"></span>
        <span class="fp-star" style="left:82%;top:11%;width:3px;height:3px;animation-duration:2.1s;animation-delay:1.5s;"></span>
        <span class="fp-star" style="left:90%;top:22%;width:2.5px;height:2.5px;animation-duration:2.6s;animation-delay:1.9s;"></span>
        <span class="fp-star" style="left:17%;top:27%;width:2px;height:2px;animation-duration:2.0s;animation-delay:0.7s;"></span>
        <span class="fp-star" style="left:49%;top:25%;width:2px;height:2px;animation-duration:3.0s;animation-delay:1.0s;"></span>
        <span class="fp-star" style="left:57%;top:22%;width:2.5px;height:2.5px;animation-duration:2.4s;animation-delay:2.1s;"></span>
        <span class="fp-star" style="left:87%;top:6%;width:2.5px;height:2.5px;animation-duration:2.7s;animation-delay:0.3s;"></span>
    </div>
    <div class="fp-clouds fp-clouds-back">
        <svg viewBox="0 0 2880 260" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
            <g fill="#f9a8d4">
                <ellipse cx="180" cy="128" rx="190" ry="44"/><ellipse cx="440" cy="150" rx="220" ry="38"/>
                <ellipse cx="780" cy="110" rx="240" ry="48"/><ellipse cx="1120" cy="142" rx="230" ry="40"/>
                <ellipse cx="1340" cy="120" rx="170" ry="34"/>
                <ellipse cx="1620" cy="128" rx="190" ry="44"/><ellipse cx="1880" cy="150" rx="220" ry="38"/>
                <ellipse cx="2220" cy="110" rx="240" ry="48"/><ellipse cx="2560" cy="142" rx="230" ry="40"/>
                <ellipse cx="2780" cy="120" rx="170" ry="34"/>
            </g>
        </svg>
    </div>
    <div class="fp-clouds fp-clouds-front">
        <svg viewBox="0 0 2880 220" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
            <g fill="#fde68a">
                <ellipse cx="260" cy="120" rx="210" ry="32"/><ellipse cx="640" cy="140" rx="240" ry="26"/>
                <ellipse cx="980" cy="112" rx="200" ry="34"/><ellipse cx="1290" cy="136" rx="190" ry="28"/>
                <ellipse cx="1700" cy="120" rx="210" ry="32"/><ellipse cx="2080" cy="140" rx="240" ry="26"/>
                <ellipse cx="2420" cy="112" rx="200" ry="34"/><ellipse cx="2730" cy="136" rx="190" ry="28"/>
            </g>
        </svg>
    </div>
    <div class="fp-meteors">
        <span class="fp-meteor m1"></span>
        <span class="fp-meteor m2"></span>
        <span class="fp-meteor m3"></span>
    </div>
    <div class="fp-planet fp-planet-lg">
        <svg viewBox="0 0 220 220" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <radialGradient id="fpPlanetLgBase" cx="72%" cy="68%" r="78%">
                    <stop offset="0%" stop-color="#fff6e0"/>
                    <stop offset="28%" stop-color="#f7b295"/>
                    <stop offset="62%" stop-color="#d86c8c"/>
                    <stop offset="100%" stop-color="#963672"/>
                </radialGradient>
                <clipPath id="fpClipLg"><circle cx="110" cy="110" r="102"/></clipPath>
            </defs>
            <circle cx="110" cy="110" r="102" fill="url(#fpPlanetLgBase)"/>
            <g clip-path="url(#fpClipLg)" fill="#be547a" fill-opacity="0.46">
                <path d="M16 48 Q56 26 88 54 Q112 72 86 106 Q56 122 36 144 Q18 118 16 48 Z"/>
                <path d="M118 82 Q154 68 182 96 Q202 126 172 152 Q144 166 124 140 Q106 112 118 82 Z" fill="#ad4b72" fill-opacity="0.34"/>
                <ellipse cx="64" cy="166" rx="34" ry="18" transform="rotate(-18 64 166)" fill="#9f406b" fill-opacity="0.38"/>
                <circle cx="144" cy="52" r="12" fill="#e88a96" fill-opacity="0.45"/>
                <path d="M164 18 A100 100 0 0 1 174 188 A84 94 0 0 0 144 18 Z" fill="#fff7e6" fill-opacity="0.60"/>
            </g>
            <circle cx="110" cy="110" r="102" fill="none" stroke="#fde68a" stroke-opacity="0.46" stroke-width="2.4"/>
        </svg>
        <div class="fp-orbit-tilt"><div class="fp-orbit-spin"><span class="fp-orbit-moon"></span></div></div>
    </div>
    <div class="fp-planet fp-planet-sm">
        <svg viewBox="0 0 140 140" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <radialGradient id="fpPlanetSmBase" cx="28%" cy="68%" r="76%">
                    <stop offset="0%" stop-color="#ffefd4"/>
                    <stop offset="34%" stop-color="#e8a096"/>
                    <stop offset="72%" stop-color="#ab5777"/>
                    <stop offset="100%" stop-color="#722e56"/>
                </radialGradient>
                <clipPath id="fpClipSm"><circle cx="70" cy="70" r="64"/></clipPath>
            </defs>
            <circle cx="70" cy="70" r="64" fill="url(#fpPlanetSmBase)"/>
            <g clip-path="url(#fpClipSm)" fill="#873a60" fill-opacity="0.34">
                <circle cx="88" cy="48" r="14"/>
                <ellipse cx="96" cy="92" rx="22" ry="12" transform="rotate(-24 96 92)"/>
                <path d="M12 46 A62 62 0 0 0 60 132 A52 56 0 0 1 26 24 Z" fill="#fff0d4" fill-opacity="0.44"/>
            </g>
        </svg>
        <div class="fp-orbit-tilt fp-orbit-sm"><div class="fp-orbit-spin fp-spin-rev"><span class="fp-orbit-moon fp-moon-sm"></span></div></div>
    </div>
    <div class="fp-sun-wrap"><div class="fp-sun-rays"></div><div class="fp-sun-disc"></div></div>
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
                <stop offset="0%" stop-color="#f2928e"/>
                <stop offset="52%" stop-color="#9e437a"/>
                <stop offset="100%" stop-color="#4e1e58"/>
            </linearGradient>
            <linearGradient id="fpRockLitR" x1="100%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stop-color="#f5a58d"/>
                <stop offset="50%" stop-color="#a64a7e"/>
                <stop offset="100%" stop-color="#4d1d57"/>
            </linearGradient>
        </defs>
        <polygon points="88,420 112,326 168,298 228,318 264,376 286,420" fill="url(#fpRockDark)"/>
        <polygon points="168,298 228,318 264,376 220,420 184,358" fill="#8b3b74" opacity="0.65"/>
        <polygon points="344,420 356,318 398,278 408,196 474,174 522,202 544,274 528,326 558,420" fill="url(#fpRockLitL)"/>
        <polygon points="356,318 398,278 430,298 402,374 344,420" fill="url(#fpRockDark)"/>
        <polygon points="474,174 522,202 544,274 494,252 466,204" fill="#f5a58d" opacity="0.72"/>
        <polygon points="486,262 544,274 528,326 558,420 486,420" fill="#b45582" opacity="0.58"/>
        <polygon points="586,420 598,278 612,248 624,284 636,420" fill="#5e2664"/>
        <polygon points="612,248 624,284 636,420 618,420" fill="#d67892" opacity="0.64"/>
        <polygon points="646,420 676,348 688,402 720,334 716,408 748,370 742,420" fill="#c96b96" opacity="0.70"/>
        <polygon points="756,420 778,242 786,220 794,286 812,420" fill="#3b164c"/>
        <polygon points="786,220 794,286 782,420 768,420" fill="#823770" opacity="0.65"/>
        <polygon points="846,420 868,312 886,246 956,216 1022,238 1068,302 1084,420" fill="url(#fpRockLitR)"/>
        <polygon points="886,246 956,216 942,276 892,318 868,312" fill="#f7b092" opacity="0.78"/>
        <polygon points="956,216 1022,238 1068,302 1084,420 986,420 946,304" fill="url(#fpRockDark)"/>
        <polygon points="1076,420 1094,254 1146,232 1196,262 1222,366 1236,420" fill="url(#fpRockDark)"/>
        <polygon points="1094,254 1146,232 1126,312 1086,340" fill="#9e457b" opacity="0.72"/>
    </svg>
    <div class="fp-float-layer">
        <div class="fp-float-rock fp-fr-left">
            <svg viewBox="0 0 180 140" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <linearGradient id="fpFL1" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#f5a58d"/>
                        <stop offset="48%" stop-color="#9e4479"/>
                        <stop offset="100%" stop-color="#3c154a"/>
                    </linearGradient>
                </defs>
                <polygon points="18,46 58,14 134,12 164,38 148,88 106,124 46,120 16,84" fill="url(#fpFL1)"/>
                <polygon points="58,14 134,12 164,38 110,48 48,44" fill="#fbd09c" opacity="0.86"/>
                <polygon points="16,84 46,120 106,124 110,74 52,68" fill="#3a1448" opacity="0.86"/>
                <polygon points="110,48 164,38 148,88 106,124 110,74" fill="#6f2c66" opacity="0.78"/>
            </svg>
        </div>
        <div class="fp-float-rock fp-fr-left-sm">
            <svg viewBox="0 0 90 76" xmlns="http://www.w3.org/2000/svg">
                <polygon points="14,22 46,8 78,24 68,58 32,68 10,48" fill="#6a2a65"/>
                <polygon points="14,22 46,8 78,24 48,32" fill="#f7b296"/>
                <polygon points="10,48 32,68 68,58 48,32" fill="#381346"/>
            </svg>
        </div>
        <div class="fp-float-rock fp-fr-right">
            <svg viewBox="0 0 240 160" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <linearGradient id="fpFR1" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stop-color="#f7b296"/>
                        <stop offset="45%" stop-color="#993e77"/>
                        <stop offset="100%" stop-color="#351144"/>
                    </linearGradient>
                </defs>
                <polygon points="10,56 76,12 162,10 228,44 214,88 158,128 96,152 44,112 16,84" fill="url(#fpFR1)"/>
                <polygon points="10,56 76,12 162,10 228,44 152,58 68,54" fill="#fbd09c" opacity="0.88"/>
                <polygon points="16,84 44,112 96,152 108,82 68,54 10,56" fill="#361245" opacity="0.90"/>
                <polygon points="108,82 152,58 214,88 158,128 96,152" fill="#632660" opacity="0.86"/>
            </svg>
        </div>
        <div class="fp-float-rock fp-fr-right-sm">
            <svg viewBox="0 0 110 100" xmlns="http://www.w3.org/2000/svg">
                <polygon points="14,32 58,8 96,34 86,78 44,92 16,66" fill="#5e2460"/>
                <polygon points="14,32 58,8 96,34 52,44" fill="#f5a58d"/>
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
        <span class="fp-shard fp-sh-11"></span>
    </div>
    <div class="fp-ground-wrap">
        <div class="fp-ground-3d"></div>
        <svg class="fp-ground-svg" viewBox="0 0 1440 240" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
            <defs>
                <linearGradient id="fpGroundTint" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stop-color="#8f437c" stop-opacity="0.28"/>
                    <stop offset="48%" stop-color="#3c1a52" stop-opacity="0.52"/>
                    <stop offset="100%" stop-color="#180828" stop-opacity="0.86"/>
                </linearGradient>
                <radialGradient id="fpPoolGlow" cx="50%" cy="50%" r="50%">
                    <stop offset="0%" stop-color="#fffbe0"/>
                    <stop offset="46%" stop-color="#fde047"/>
                    <stop offset="76%" stop-color="#f59e0b" stop-opacity="0.72"/>
                    <stop offset="100%" stop-color="#d97706" stop-opacity="0"/>
                </radialGradient>
            </defs>
            <rect x="0" y="0" width="1440" height="240" fill="url(#fpGroundTint)"/>
            <polygon points="0,120 340,98 540,128 320,164 0,152" fill="#2c1242" fill-opacity="0.68"/>
            <polygon points="1440,110 1080,96 890,132 1140,174 1440,160" fill="#28103e" fill-opacity="0.68"/>
            <path d="M580 0 L610 56 L512 116 L548 168 L416 240 L452 240 L592 162 L552 112 L646 54 L608 0 Z" fill="#18082b" fill-opacity="0.82"/>
            <path d="M980 28 L910 86 L956 122 L878 188 L902 188 L992 118 L946 82 L1006 28 Z" fill="#1b0930" fill-opacity="0.74"/>
            <ellipse class="fp-ripple" cx="732" cy="182" rx="68" ry="18"/>
            <ellipse class="fp-ripple r-b" cx="732" cy="182" rx="68" ry="18"/>
            <ellipse class="fp-ripple r-c" cx="388" cy="120" rx="40" ry="10"/>
            <ellipse class="fp-ripple r-b" cx="1018" cy="138" rx="44" ry="11"/>
            <g class="fp-pool-anim">
                <ellipse cx="732" cy="182" rx="76" ry="20" fill="url(#fpPoolGlow)"/>
                <ellipse cx="732" cy="180" rx="48" ry="10" fill="#fffbeb"/>
            </g>
            <g class="fp-pool-anim d2">
                <ellipse cx="388" cy="120" rx="46" ry="11" fill="url(#fpPoolGlow)"/>
                <ellipse cx="388" cy="119" rx="22" ry="5" fill="#fffbeb"/>
                <ellipse cx="642" cy="92" rx="28" ry="6" fill="url(#fpPoolGlow)"/>
            </g>
            <g class="fp-pool-anim d3">
                <ellipse cx="1018" cy="138" rx="50" ry="12" fill="url(#fpPoolGlow)"/>
                <ellipse cx="1018" cy="137" rx="24" ry="5" fill="#fffbeb"/>
                <ellipse cx="268" cy="176" rx="34" ry="8" fill="url(#fpPoolGlow)"/>
                <ellipse cx="868" cy="152" rx="32" ry="7" fill="url(#fpPoolGlow)"/>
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
                <stop offset="0%" stop-color="#fffbeb"/>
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
            <ellipse cx="198" cy="316" rx="48" ry="56" fill="url(#fpCrystalGlow)" opacity="0.78"/>
            <ellipse cx="198" cy="316" rx="22" ry="30" transform="rotate(-8 198 316)" fill="#fde047"/>
            <ellipse cx="194" cy="310" rx="10" ry="15" transform="rotate(-8 194 310)" fill="#fffbeb"/>
        </g>
        <g class="fp-pool-anim d2">
            <ellipse cx="1102" cy="340" rx="62" ry="36" fill="url(#fpCrystalGlow)" opacity="0.74"/>
            <ellipse cx="1084" cy="342" rx="18" ry="14" fill="#fde047"/>
            <ellipse cx="1114" cy="336" rx="22" ry="16" fill="#fef08a"/>
            <ellipse cx="1166" cy="346" rx="18" ry="11" fill="#fde047"/>
        </g>
        <polygon points="1206,420 1232,272 1266,198 1304,116 1334,158 1356,222 1384,148 1422,126 1440,164 1440,420" fill="url(#fpSpireR)"/>
        <polygon points="1232,272 1266,198 1304,116 1292,262 1252,420 1206,420" fill="#82356c" opacity="0.56"/>
        <polygon points="1356,222 1384,148 1422,126 1440,164 1440,420 1344,420" fill="#1c092d" opacity="0.82"/>
    </svg>
    <div class="fp-embers">
        <span class="fp-ember ea" style="left:6%;width:6px;height:6px;background:#fef08a;box-shadow:0 0 12px #fbbf24;animation-duration:7.6s;animation-delay:0s;"></span>
        <span class="fp-ember eb" style="left:13%;width:5px;height:5px;background:#fde047;box-shadow:0 0 10px #f59e0b;animation-duration:9.2s;animation-delay:1.4s;"></span>
        <span class="fp-ember ea" style="left:21%;width:4px;height:4px;background:#fffbeb;box-shadow:0 0 10px #fde047;animation-duration:10.8s;animation-delay:2.6s;"></span>
        <span class="fp-ember eb" style="left:30%;width:6px;height:6px;background:#fdba74;box-shadow:0 0 12px #fb923c;animation-duration:8.4s;animation-delay:0.8s;"></span>
        <span class="fp-ember ea" style="left:37%;width:4px;height:4px;background:#fef08a;box-shadow:0 0 10px #fbbf24;animation-duration:11.2s;animation-delay:3.2s;"></span>
        <span class="fp-ember eb" style="left:45%;width:7px;height:7px;background:#fffbeb;box-shadow:0 0 14px #fde047;animation-duration:7.8s;animation-delay:1.9s;"></span>
        <span class="fp-ember ea" style="left:52%;width:5px;height:5px;background:#fda4af;box-shadow:0 0 12px #f472b6;animation-duration:9.6s;animation-delay:0.4s;"></span>
        <span class="fp-ember eb" style="left:58%;width:4px;height:4px;background:#fde68a;box-shadow:0 0 10px #f59e0b;animation-duration:10.4s;animation-delay:4.1s;"></span>
        <span class="fp-ember ea" style="left:65%;width:6px;height:6px;background:#fef08a;box-shadow:0 0 12px #fbbf24;animation-duration:8.0s;animation-delay:2.2s;"></span>
        <span class="fp-ember eb" style="left:72%;width:5px;height:5px;background:#fdba74;box-shadow:0 0 10px #fb923c;animation-duration:9.8s;animation-delay:3.6s;"></span>
        <span class="fp-ember ea" style="left:78%;width:4px;height:4px;background:#fffbeb;box-shadow:0 0 10px #fde047;animation-duration:7.2s;animation-delay:1.1s;"></span>
        <span class="fp-ember eb" style="left:85%;width:6px;height:6px;background:#fef08a;box-shadow:0 0 12px #fbbf24;animation-duration:8.8s;animation-delay:2.8s;"></span>
        <span class="fp-ember ea" style="left:90%;width:5px;height:5px;background:#fda4af;box-shadow:0 0 12px #fb7185;animation-duration:10.2s;animation-delay:0.6s;"></span>
        <span class="fp-ember eb" style="left:95%;width:6px;height:6px;background:#fde047;box-shadow:0 0 12px #fbbf24;animation-duration:7.5s;animation-delay:3.9s;"></span>
        <span class="fp-ember ea" style="left:16%;width:3px;height:3px;background:#fffbeb;box-shadow:0 0 8px #fde047;animation-duration:6.6s;animation-delay:4.8s;"></span>
        <span class="fp-ember eb" style="left:74%;width:3px;height:3px;background:#fffbeb;box-shadow:0 0 8px #fb923c;animation-duration:6.8s;animation-delay:5.2s;"></span>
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
    """Nạp CSS trang đăng nhập (đã nén sạch) và nền 3D toàn màn hình."""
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
                            <stop offset="0%" stop-color="#7a2072"/>
                            <stop offset="50%" stop-color="#3f1156"/>
                            <stop offset="100%" stop-color="#1e0834"/>
                        </linearGradient>
                        <linearGradient id="fcRimGrad" x1="0%" y1="0%" x2="100%" y2="18%">
                            <stop offset="0%" stop-color="#fb7185"/>
                            <stop offset="50%" stop-color="#fb923c"/>
                            <stop offset="100%" stop-color="#fde047"/>
                        </linearGradient>
                        <linearGradient id="fcScreenBg" x1="0%" y1="0%" x2="100%" y2="100%">
                            <stop offset="0%" stop-color="#361052"/>
                            <stop offset="55%" stop-color="#1e0836"/>
                            <stop offset="100%" stop-color="#120526"/>
                        </linearGradient>
                        <linearGradient id="fcScreenRim" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#fb7185"/>
                            <stop offset="100%" stop-color="#fde047"/>
                        </linearGradient>
                        <linearGradient id="fcChartFill" x1="0%" y1="0%" x2="0%" y2="100%">
                            <stop offset="0%" stop-color="#fde047" stop-opacity="0.40"/>
                            <stop offset="65%" stop-color="#fb923c" stop-opacity="0.14"/>
                            <stop offset="100%" stop-color="#fb7185" stop-opacity="0.0"/>
                        </linearGradient>
                        <linearGradient id="fcChartStroke" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#fb7185"/>
                            <stop offset="50%" stop-color="#fb923c"/>
                            <stop offset="100%" stop-color="#fde047"/>
                        </linearGradient>
                        <linearGradient id="fcSide3D" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stop-color="#2e0848"/>
                            <stop offset="100%" stop-color="#19072d"/>
                        </linearGradient>
                        <clipPath id="fcScreenClip">
                            <rect x="97" y="29" width="246" height="186" rx="10"/>
                        </clipPath>
                    </defs>
                    <g transform="translate(280,162) rotate(-6) translate(-220,-122)">
                        <rect x="42" y="-12" width="66" height="22" rx="9" fill="#9d174d" stroke="#fb7185" stroke-width="1.6"/>
                        <rect x="332" y="-12" width="66" height="22" rx="9" fill="#b45309" stroke="#fde047" stroke-width="1.6"/>
                        <rect x="6" y="13" width="440" height="244" rx="28" fill="url(#fcSide3D)" stroke="#6b2166" stroke-width="2"/>
                        <rect x="0" y="0" width="440" height="244" rx="28" fill="url(#fcShellGrad)" stroke="url(#fcRimGrad)" stroke-width="4"/>
                        <rect x="10" y="10" width="420" height="224" rx="21" fill="none" stroke="rgba(255,237,213,0.18)" stroke-width="1.4"/>
                        <g fill="#160626" opacity="0.88">
                            <circle cx="30" cy="30" r="2.1"/><circle cx="39" cy="30" r="2.1"/><circle cx="48" cy="30" r="2.1"/><circle cx="57" cy="30" r="2.1"/><circle cx="66" cy="30" r="2.1"/><circle cx="75" cy="30" r="2.1"/>
                            <circle cx="30" cy="39" r="2.1"/><circle cx="39" cy="39" r="2.1"/><circle cx="48" cy="39" r="2.1"/><circle cx="57" cy="39" r="2.1"/><circle cx="66" cy="39" r="2.1"/><circle cx="75" cy="39" r="2.1"/>
                            <circle cx="30" cy="48" r="2.1"/><circle cx="39" cy="48" r="2.1"/><circle cx="48" cy="48" r="2.1"/><circle cx="57" cy="48" r="2.1"/><circle cx="66" cy="48" r="2.1"/><circle cx="75" cy="48" r="2.1"/>
                            <circle cx="365" cy="30" r="2.1"/><circle cx="374" cy="30" r="2.1"/><circle cx="383" cy="30" r="2.1"/><circle cx="392" cy="30" r="2.1"/><circle cx="401" cy="30" r="2.1"/><circle cx="410" cy="30" r="2.1"/>
                            <circle cx="365" cy="39" r="2.1"/><circle cx="374" cy="39" r="2.1"/><circle cx="383" cy="39" r="2.1"/><circle cx="392" cy="39" r="2.1"/><circle cx="401" cy="39" r="2.1"/><circle cx="410" cy="39" r="2.1"/>
                            <circle cx="365" cy="48" r="2.1"/><circle cx="374" cy="48" r="2.1"/><circle cx="383" cy="48" r="2.1"/><circle cx="392" cy="48" r="2.1"/><circle cx="401" cy="48" r="2.1"/><circle cx="410" cy="48" r="2.1"/>
                        </g>
                        <rect x="92" y="24" width="256" height="196" rx="14" fill="#10041e" stroke="url(#fcScreenRim)" stroke-width="3.2"/>
                        <rect x="97" y="29" width="246" height="186" rx="10" fill="url(#fcScreenBg)"/>
                        <g clip-path="url(#fcScreenClip)">
                            <g stroke="#fda4af" stroke-opacity="0.16" stroke-width="1">
                                <line x1="97" y1="68" x2="343" y2="68"/><line x1="97" y1="106" x2="343" y2="106"/><line x1="97" y1="144" x2="343" y2="144"/><line x1="97" y1="182" x2="343" y2="182"/>
                                <line x1="146" y1="29" x2="146" y2="215"/><line x1="195" y1="29" x2="195" y2="215"/><line x1="244" y1="29" x2="244" y2="215"/><line x1="293" y1="29" x2="293" y2="215"/>
                            </g>
                            <circle cx="114" cy="46" r="4" fill="#bef264"/>
                            <text x="124" y="50" font-family="Chakra Petch, sans-serif" font-size="11" font-weight="700" fill="#fef3c7" letter-spacing="1.2">FIN-CITY 2077</text>
                            <text x="328" y="50" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#fde047">MARKET LIVE</text>
                            <path d="M 108 168 L 138 154 L 166 160 L 198 124 L 228 134 L 264 96 L 296 108 L 330 74 L 330 180 L 108 180 Z" fill="url(#fcChartFill)"/>
                            <polyline class="fin-chart-line" points="108,168 138,154 166,160 198,124 228,134 264,96 296,108 330,74" fill="none" stroke="url(#fcChartStroke)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
                            <circle cx="330" cy="74" r="5" fill="#fffbeb" stroke="#fb7185" stroke-width="1.8"/>
                            <rect x="110" y="186" width="106" height="20" rx="6" fill="rgba(251,191,36,0.20)" stroke="rgba(253,224,71,0.68)" stroke-width="1"/>
                            <text x="163" y="199" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#fef08a">5 KÊNH ĐẦU TƯ</text>
                            <rect x="224" y="186" width="106" height="20" rx="6" fill="rgba(244,114,182,0.22)" stroke="rgba(251,113,133,0.68)" stroke-width="1"/>
                            <text x="277" y="199" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9.5" font-weight="700" fill="#ffe4e6">CYBER ARENA</text>
                            <polygon class="fin-screen-scan" points="90,29 148,29 116,215 58,215" fill="#fffbeb"/>
                        </g>
                        <g transform="translate(49,122)">
                            <circle cx="0" cy="0" r="33" fill="#230838" stroke="#f472b6" stroke-width="2"/>
                            <path d="M -8 -10 L 0 -25 L 8 -10 Z" fill="#4c1557" stroke="#fda4af" stroke-width="1.5"/>
                            <path d="M -8 10 L 0 25 L 8 10 Z" fill="#4c1557" stroke="#fde047" stroke-width="1.5"/>
                            <path d="M -10 -8 L -25 0 L -10 8 Z" fill="#4c1557" stroke="#fda4af" stroke-width="1.5"/>
                            <path d="M 10 -8 L 25 0 L 10 8 Z" fill="#4c1557" stroke="#fde047" stroke-width="1.5"/>
                            <circle cx="0" cy="0" r="9.5" fill="#3b0d4c" stroke="#fb923c" stroke-width="1.6"/>
                        </g>
                        <rect x="29" y="182" width="38" height="9" rx="4.5" fill="#280a3e" stroke="#fb7185" stroke-width="1.4"/>
                        <rect x="29" y="199" width="38" height="9" rx="4.5" fill="#280a3e" stroke="#fde047" stroke-width="1.4"/>
                        <rect x="362" y="92" width="54" height="13" rx="6.5" fill="#280a3e" stroke="#fde047" stroke-width="1.5"/>
                        <rect x="362" y="114" width="54" height="13" rx="6.5" fill="#280a3e" stroke="#fb923c" stroke-width="1.5"/>
                        <rect x="362" y="136" width="54" height="13" rx="6.5" fill="#280a3e" stroke="#fb7185" stroke-width="1.5"/>
                        <circle cx="375" cy="188" r="12.5" fill="#360c4c" stroke="#fb7185" stroke-width="2.2"/>
                        <circle cx="406" cy="178" r="12.5" fill="#360c4c" stroke="#fde047" stroke-width="2.2"/>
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
AUTH_GSAP_HTML = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;background:transparent;">
<script>
(function () {
    const MODE = "__MODE__";
    const REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    try {
        if (window.frameElement) {
            window.frameElement.style.cssText =
                "display:none;width:0;height:0;border:none;pointer-events:none;position:fixed;";
        }
    } catch (e) {}

    if (REDUCED) return;

    let parentWin = window;
    let parentDoc = document;
    try {
        if (window.parent && window.parent.document) {
            parentWin = window.parent;
            parentDoc = window.parent.document;
        } else {
            return;
        }
    } catch (e) {
        return;
    }

    if (typeof parentWin.__FIN_AUTH_GSAP_CLEANUP__ === "function") {
        try { parentWin.__FIN_AUTH_GSAP_CLEANUP__(); } catch (e) {}
    }

    function loadGsap(cb) {
        if (parentWin.gsap) { cb(parentWin.gsap); return; }
        parentWin.__FIN_GSAP_WAITERS__ = parentWin.__FIN_GSAP_WAITERS__ || [];
        parentWin.__FIN_GSAP_WAITERS__.push(cb);
        if (parentDoc.getElementById("fin-gsap-cdn")) return;

        const sc = parentDoc.createElement("script");
        sc.id = "fin-gsap-cdn";
        sc.src = "https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js";
        sc.async = true;
        sc.onload = function () {
            const g = parentWin.gsap;
            const list = parentWin.__FIN_GSAP_WAITERS__ || [];
            parentWin.__FIN_GSAP_WAITERS__ = [];
            if (g) list.forEach((fn) => { try { fn(g); } catch (e) {} });
        };
        sc.onerror = function () {
            parentWin.__FIN_GSAP_WAITERS__ = [];
        };
        parentDoc.head.appendChild(sc);
    }

    function start(gsap) {
        const cleanups = [];
        const activeTweens = [];
        const lockedEls = new Set();

        function track(tw) {
            activeTweens.push(tw);
            return tw;
        }

        function slideIn(target, opts) {
            const els = typeof target === "string"
                ? Array.from(parentDoc.querySelectorAll(target))
                : (target ? [target] : []);
            if (!els.length) return;

            const dx = opts.x || 0;
            const dy = opts.y || 0;
            const fromOp = typeof opts.opacity === "number" ? opts.opacity : 0;
            const dur = opts.duration || 0.62;
            const ease = opts.ease || "power3.out";
            const delay = opts.delay || 0;
            const stagger = opts.stagger || 0;

            els.forEach((el, i) => {
                el.dataset.finGsapLock = "1";
                lockedEls.add(el);
                const st = { x: dx, y: dy, o: fromOp };
                el.style.translate = `${dx}px ${dy}px`;
                el.style.opacity = String(fromOp);
                track(gsap.to(st, {
                    x: 0,
                    y: 0,
                    o: 1,
                    duration: dur,
                    delay: delay + i * stagger,
                    ease: ease,
                    onUpdate: () => {
                        if (!el.isConnected) return;
                        el.style.translate = `${st.x.toFixed(1)}px ${st.y.toFixed(1)}px`;
                        el.style.opacity = st.o.toFixed(3);
                    },
                    onComplete: () => {
                        if (!el.isConnected) return;
                        el.style.translate = "";
                        el.style.opacity = "";
                        delete el.dataset.finGsapLock;
                        lockedEls.delete(el);
                    }
                }));
            });
        }

        function shakeEl(el, dist) {
            if (!el) return;
            const st = { x: -dist };
            track(gsap.to(st, {
                x: 0,
                duration: 0.46,
                ease: "elastic.out(1.5, 0.24)",
                onUpdate: () => {
                    if (!el.isConnected) return;
                    el.style.translate = `${st.x.toFixed(1)}px 0px`;
                },
                onComplete: () => {
                    if (!el.isConnected) return;
                    el.style.translate = "";
                }
            }));
        }

        const formEl = parentDoc.querySelector('[data-testid="stForm"]');
        const alreadyPlayed = !!parentWin.__FIN_AUTH_GSAP_PLAYED__;

        // 1. Hoạt cảnh mở màn (chỉ chạy đúng 1 lần khi mở trang đăng nhập)
        if (!alreadyPlayed) {
            parentWin.__FIN_AUTH_GSAP_PLAYED__ = true;
            slideIn(".fin-auth-nav", { y: -28, duration: 0.56, delay: 0.04 });
            slideIn(".fin-console-3d-wrap", { x: -32, y: 20, duration: 0.76, delay: 0.12, ease: "back.out(1.3)" });
            slideIn(".fin-holo-badge", { y: -18, duration: 0.54, delay: 0.30, stagger: 0.09, ease: "back.out(1.8)" });
            slideIn(".fin-hero-tagline", { y: 18, duration: 0.56, delay: 0.36 });
            slideIn(formEl, { x: 32, y: 16, duration: 0.68, delay: 0.16, ease: "back.out(1.25)" });
            slideIn(".fin-brand-mark", { y: 14, duration: 0.48, delay: 0.48 });
            slideIn(".fin-hud-card", { y: 24, duration: 0.56, delay: 0.40, stagger: 0.09, ease: "back.out(1.4)" });
            slideIn(".fin-auth-ticker", { y: 26, duration: 0.50, delay: 0.56 });
        } else if (formEl && parentWin.__FIN_AUTH_LAST_MODE__ && parentWin.__FIN_AUTH_LAST_MODE__ !== MODE) {
            slideIn(formEl, {
                x: MODE === "register" ? 26 : -26,
                opacity: 0.68,
                duration: 0.42,
                ease: "back.out(1.6)"
            });
        }
        parentWin.__FIN_AUTH_LAST_MODE__ = MODE;

        // 2. Lắc ngang khung WELCOME khi sai mật khẩu / hiện cảnh báo
        const shakeTimer = setTimeout(() => {
            const alertEl = parentDoc.querySelector('[data-testid="stAlert"]');
            if (formEl && alertEl && !alertEl.dataset.finGsapShaken) {
                alertEl.dataset.finGsapShaken = "1";
                shakeEl(formEl, 11);
            }
        }, 140);
        cleanups.push(() => clearTimeout(shakeTimer));

        // 3. Độ nhún đàn hồi nút LOG IN / ĐĂNG KÝ NGAY (tách riêng thuộc tính scale khỏi CSS :hover)
        const submitBtn = parentDoc.querySelector('[data-testid="stFormSubmitButton"] > button');
        if (submitBtn) {
            const scState = { s: 1 };
            const setScale = (val, dur, ease) => {
                track(gsap.to(scState, {
                    s: val,
                    duration: dur,
                    ease: ease,
                    overwrite: true,
                    onUpdate: () => {
                        if (submitBtn.isConnected) submitBtn.style.scale = scState.s.toFixed(4);
                    }
                }));
            };
            const onEnter = () => setScale(1.02, 0.16, "power2.out");
            const onLeave = () => setScale(1.00, 0.22, "power2.out");
            const onDown  = () => setScale(0.94, 0.10, "power2.out");
            const onUp    = () => setScale(1.02, 0.18, "back.out(2.2)");

            submitBtn.addEventListener("pointerenter", onEnter);
            submitBtn.addEventListener("pointerleave", onLeave);
            submitBtn.addEventListener("pointerdown", onDown);
            submitBtn.addEventListener("pointerup", onUp);
            cleanups.push(() => {
                submitBtn.removeEventListener("pointerenter", onEnter);
                submitBtn.removeEventListener("pointerleave", onLeave);
                submitBtn.removeEventListener("pointerdown", onDown);
                submitBtn.removeEventListener("pointerup", onUp);
                submitBtn.style.scale = "";
            });
        }

        // 4. Hover nhấc nhẹ cho 3 thẻ 01–03
        parentDoc.querySelectorAll(".fin-hud-card").forEach((card) => {
            const st = { y: 0, s: 1 };
            const moveTo = (y, s, dur, ease) => {
                track(gsap.to(st, {
                    y: y,
                    s: s,
                    duration: dur,
                    ease: ease,
                    overwrite: true,
                    onUpdate: () => {
                        if (!card.isConnected || card.dataset.finGsapLock === "1") return;
                        card.style.translate = `0px ${st.y.toFixed(1)}px`;
                        card.style.scale = st.s.toFixed(4);
                    }
                }));
            };
            const onEnter = () => {
                if (card.dataset.finGsapLock === "1") return;
                moveTo(-4, 1.02, 0.20, "power2.out");
            };
            const onLeave = () => {
                if (card.dataset.finGsapLock === "1") return;
                moveTo(0, 1.00, 0.26, "power2.out");
            };
            card.addEventListener("pointerenter", onEnter);
            card.addEventListener("pointerleave", onLeave);
            cleanups.push(() => {
                card.removeEventListener("pointerenter", onEnter);
                card.removeEventListener("pointerleave", onLeave);
                card.style.translate = "";
                card.style.scale = "";
            });
        });

        // 5. Parallax đa lớp theo chuột (đã khóa mép chống hở khe & giữ kín chân trời)
        const layerCfg = [
            { sel: ".fp-stars",          mx: 12,  my: 8,   unit: "px" },
            { sel: ".fp-clouds-back",    mx: 0,   my: 8,   unit: "px" },
            { sel: ".fp-clouds-front",   mx: 0,   my: 13,  unit: "px" },
            { sel: ".fp-planet-lg",      mx: 30,  my: 18,  unit: "px" },
            { sel: ".fp-planet-sm",      mx: 22,  my: 14,  unit: "px" },
            { sel: ".fp-sun-wrap",       mx: 12,  my: 8,   unit: "px" },
            { sel: ".fp-mesas-far",      mx: 2.0, my: 6,   unit: "%",  overscanX: 1.08, downOnly: true },
            { sel: ".fp-monoliths-mid",  mx: 2.6, my: 8,   unit: "%",  overscanX: 1.08, downOnly: true },
            { sel: ".fp-float-layer",    mx: 42,  my: 22,  unit: "px" },
            { sel: ".fp-ground-wrap",    mx: 1.6, my: 0,   unit: "%",  overscanX: 1.06 },
            { sel: ".fp-fg-wrap",        mx: 2.8, my: 0,   unit: "%",  overscanX: 1.08 },
            { sel: ".fp-embers",         mx: 26,  my: 12,  unit: "px" },
            { sel: ".fin-holo-badge.b1", mx: -20, my: -14, unit: "px" },
            { sel: ".fin-holo-badge.b2", mx: -28, my: -11, unit: "px" },
            { sel: ".fin-holo-badge.b3", mx: -16, my: -16, unit: "px" }
        ];
        const layers = layerCfg
            .map((c) => {
                const el = parentDoc.querySelector(c.sel);
                if (!el) return null;
                if (c.overscanX) el.style.scale = `${c.overscanX} 1`;
                return { el, ...c };
            })
            .filter(Boolean);

        // Nghiêng 3D cho máy game (.fin-console-3d-wrap không có CSS animation/transform nên hoàn toàn mượt)
        const consoleWrap = parentDoc.querySelector(".fin-console-3d-wrap");
        if (consoleWrap) {
            gsap.set(consoleWrap, { transformPerspective: 1100 });
        }

        let targetX = 0, targetY = 0, curX = 0, curY = 0;
        const onMove = (ev) => {
            const w = parentWin.innerWidth || 1;
            const h = parentWin.innerHeight || 1;
            targetX = (ev.clientX / w - 0.5) * 2;
            targetY = (ev.clientY / h - 0.5) * 2;
        };
        const onLeaveWin = () => { targetX = 0; targetY = 0; };

        const onTick = () => {
            curX += (targetX - curX) * 0.08;
            curY += (targetY - curY) * 0.08;

            for (let i = 0; i < layers.length; i++) {
                const it = layers[i];
                if (!it.el.isConnected || it.el.dataset.finGsapLock === "1") continue;
                const tx = (-curX * it.mx).toFixed(2) + it.unit;
                const tyVal = it.downOnly ? (curY * 0.5 + 0.5) * it.my : -curY * it.my;
                const ty = tyVal.toFixed(1) + "px";
                it.el.style.translate = `${tx} ${ty}`;
            }

            if (consoleWrap && consoleWrap.isConnected) {
                gsap.set(consoleWrap, {
                    rotationY: curX * 7.5,
                    rotationX: -curY * 6.0
                });
            }
        };

        parentWin.addEventListener("mousemove", onMove, { passive: true });
        parentDoc.addEventListener("mouseleave", onLeaveWin, { passive: true });
        gsap.ticker.add(onTick);

        cleanups.push(() => {
            parentWin.removeEventListener("mousemove", onMove);
            parentDoc.removeEventListener("mouseleave", onLeaveWin);
            gsap.ticker.remove(onTick);
            layers.forEach((it) => {
                if (!it.el.isConnected) return;
                it.el.style.translate = "";
                if (it.overscanX) it.el.style.scale = "";
            });
            if (consoleWrap && consoleWrap.isConnected) {
                gsap.set(consoleWrap, { clearProps: "transform,transformPerspective" });
            }
        });

        parentWin.__FIN_AUTH_GSAP_CLEANUP__ = () => {
            activeTweens.forEach((t) => { try { t.kill(); } catch (e) {} });
            lockedEls.forEach((el) => {
                if (!el.isConnected) return;
                el.style.translate = "";
                el.style.opacity = "";
                delete el.dataset.finGsapLock;
            });
            cleanups.forEach((fn) => { try { fn(); } catch (e) {} });
        };
    }

    loadGsap((gsap) => {
        setTimeout(() => start(gsap), 80);
    });
})();
</script>
</body></html>
"""


def _inject_auth_gsap(mode="login"):
    """Chèn hoạt cảnh GSAP cho màn hình đăng nhập mà không đụng tới logic Supabase."""
    safe_mode = "register" if mode == "register" else "login"
    components.html(AUTH_GSAP_HTML.replace("__MODE__", safe_mode), height=0)      
def render_auth_gate():
    """Cổng đăng nhập/đăng ký 3D bằng Tên đăng nhập + Mật khẩu."""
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
    _inject_auth_gsap(st.session_state.get("fin_auth_mode", "login"))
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
