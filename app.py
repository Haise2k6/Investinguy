import os
import html
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import plotly.graph_objects as go
import random
import base64
import json
import zlib 
from fin_audio import sync_game_audio, queue_sfx
from fin_bg import inject_cosmic_bg
from fin_intro import play_anime_intro
from pathlib import Path
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from fin_chatbot import render_ai_chatbot
from fin_auth import render_auth_gate, render_user_bar
from fin_fx import queue_fx, render_fx_layer
from fin_cat_anim import render_fin_cat
from fin_extensions import (
    HISTORICAL_MODES,
    get_macro_phase_for_round,
    ensure_extension_state,
    apply_incoming_query_params,
    update_share_query_params,
    render_challenge_and_daily_bar,
    render_city_and_passport_drawer,
    render_short_selling_selector,
    evaluate_hedging_combo,
    render_black_market_panel,
    build_ghost_rival_curve,
    enhance_15_session_chart,
    record_round_journal_entry,
    render_post_mortem_review,
)
from fin_telemetry import (
    track_player_activity,
    track_round_allocation,
    track_match_end,
    render_server_announcement,
)
from fin_ui_kit import (
    inject_cyber_design_system,
    render_animated_capital_hud,
    render_asset_header,
    render_tactical_card_visual,
)
# ==============================================================================
# CẤU HÌNH MẬT MÃ TÁC GIẢ (BẠN CÓ THỂ ĐỔI THÀNH TÊN / KÊNH CỦA RIÊNG BẠN Ở ĐÂY)
# ==============================================================================
CREATOR_SECRET_CODES = {
    "FIN2077VIP": "Sếp Tổng FIN-CITY",
    "ADMINFIN": "Nhà Sáng Lập",
    "MEOFIN999": "Fan Cứng Mèo Fin",
}

# --- CẤU HÌNH TRANG ---
st.set_page_config(
    page_title="FIN-CITY 2077 | 3D Cyberpunk Edition",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CSS ẨN THANH CÔNG CỤ STREAMLIT, GLASSMORPHISM & CYBER-HUD ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=JetBrains+Mono:wght@600;800&family=Nunito:wght@600;700;800;900&display=swap');

/* ẨN TOÀN BỘ THANH CÔNG CỤ MẶC ĐỊNH CỦA STREAMLIT */
#MainMenu { visibility: hidden !important; }
header[data-testid="stHeader"] { display: none !important; }
footer { visibility: hidden !important; }
[data-testid="stToolbar"] { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }
[data-testid="stStatusWidget"] { display: none !important; }
.stDeployButton { display: none !important; }
[data-testid="manage-app-button"] { display: none !important; }
button[title="Manage app"] { display: none !important; }
div[class*="viewerBadge"] { display: none !important; }

html, body, [class*="css"] {
    font-family: 'Nunito', sans-serif;
    color: #F8FAFC;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section.main {
    background: transparent !important;
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 2;
    padding-top: 0.55rem !important;
    padding-bottom: 2rem !important;
}

/* ==========================================================================
   DẢI TICKER TIN TỨC CHẠY NGANG (FIN-WIRE)
   ========================================================================== */
.ticker-wrap {
    position: sticky;
    top: 0.35rem;
    z-index: 60;
    display: flex;
    align-items: center;
    width: 100%;
    margin-bottom: 0.65rem;
    background: rgba(8, 12, 28, 0.86);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1.5px solid rgba(56, 189, 248, 0.42);
    border-radius: 12px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.45), 0 0 16px rgba(56, 189, 248, 0.16);
    overflow: hidden;
}
.ticker-badge {
    flex-shrink: 0;
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 7px 12px;
    background: linear-gradient(90deg, #00F5D4, #38BDF8);
    color: #050811;
    font-family: 'Chakra Petch', sans-serif;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    z-index: 2;
}
.live-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #050811;
    animation: pulseLiveDot 1.1s ease-in-out infinite;
}
@keyframes pulseLiveDot {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.3; transform: scale(0.7); }
}
.ticker-viewport {
    overflow: hidden;
    flex: 1;
    mask-image: linear-gradient(to right, transparent, black 3%, black 97%, transparent);
    -webkit-mask-image: linear-gradient(to right, transparent, black 3%, black 97%, transparent);
}
.ticker-track {
    display: flex;
    width: max-content;
    animation: finTickerScroll 32s linear infinite;
}
.ticker-wrap:hover .ticker-track {
    animation-play-state: paused;
}
.ticker-group {
    display: flex;
    align-items: center;
    gap: 26px;
    padding-right: 26px;
    white-space: nowrap;
    font-family: 'JetBrains Mono', monospace;
    font-size: 12.5px;
}
.tk-label { color: #E2E8F0; font-weight: 800; margin-right: 4px; }
.tk-up { color: #34D399; font-weight: 800; }
.tk-down { color: #FB7185; font-weight: 800; }
.tk-news { color: #FDE047; font-weight: 600; }
@keyframes finTickerScroll {
    0% { transform: translateX(0); }
    100% { transform: translateX(-50%); }
}

/* ==========================================================================
   THẺ GLASSMORPHISM, METRIC & TERMINAL PHÂN TÍCH TA/FA
   ========================================================================== */
div[data-testid="stMetric"] {
    background: rgba(11, 17, 32, 0.85) !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1.5px solid rgba(56, 189, 248, 0.38);
    border-radius: 16px;
    padding: 11px 14px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.48);
}
div[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 800 !important;
    color: #38BDF8 !important;
    font-size: 1.22rem !important;
}
div[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(9, 14, 28, 0.86) !important;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1.5px solid rgba(56, 189, 248, 0.32) !important;
    border-radius: 18px !important;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.52);
}

/* Styling Tabs trong Terminal Phân Tích */
button[data-baseweb="tab"] {
    font-family: 'Nunito', sans-serif !important;
    font-weight: 800 !important;
    color: #CBD5E1 !important;
    background: rgba(15, 23, 42, 0.65) !important;
    border-radius: 10px 10px 0 0 !important;
    padding: 6px 12px !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #38BDF8 !important;
    background: rgba(14, 116, 144, 0.32) !important;
    border-bottom: 2px solid #38BDF8 !important;
}

.ta-fa-card {
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 14px;
    padding: 12px 14px;
    margin-bottom: 8px;
    height: 100%;
}
.ta-fa-title {
    font-family: 'Chakra Petch', sans-serif;
    font-size: 13.5px;
    font-weight: 700;
    letter-spacing: 0.5px;
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.ta-fa-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
    font-size: 12.8px;
    padding: 5px 0;
    border-bottom: 1px dashed rgba(148, 163, 184, 0.16);
}
.ta-fa-row:last-child {
    border-bottom: none;
}
.ta-fa-k {
    color: #94A3B8;
    font-weight: 700;
    flex-shrink: 0;
}
.ta-fa-v {
    color: #F8FAFC;
    font-weight: 800;
    text-align: right;
}
.sig-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    font-weight: 800;
    padding: 2px 9px;
    border-radius: 999px;
}
.sig-bull { background: rgba(16, 185, 129, 0.22); color: #34D399; border: 1px solid #34D399; }
.sig-neut { background: rgba(245, 158, 11, 0.20); color: #FBBF24; border: 1px solid #FBBF24; }
.sig-bear { background: rgba(244, 63, 94, 0.24); color: #FB7185; border: 1px solid #FB7185; }

/* ==========================================================================
   THANH TỶ LỆ TỔNG 100% CHIA MÀU 5 KÊNH
   ========================================================================== */
.alloc-header-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    gap: 8px;
    flex-wrap: wrap;
}
.alloc-badge {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 800;
    font-size: 12px;
    padding: 3px 10px;
    border-radius: 999px;
}
.alloc-badge-ok { background: rgba(16, 185, 129, 0.2); color: #34D399; border: 1px solid #34D399; }
.alloc-badge-warn { background: rgba(245, 158, 11, 0.2); color: #FBBF24; border: 1px solid #FBBF24; }
.alloc-badge-over { background: rgba(244, 63, 94, 0.25); color: #FB7185; border: 1px solid #FB7185; }

.stacked-bar-wrap {
    display: flex;
    width: 100%;
    height: 16px;
    border-radius: 999px;
    overflow: hidden;
    background: rgba(15, 23, 42, 0.9);
    border: 1.5px solid rgba(148, 163, 184, 0.35);
    margin-bottom: 8px;
}
.stacked-seg {
    height: 100%;
    transition: width 0.25s ease;
}
.alloc-legend-row {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    font-size: 12px;
    color: #CBD5E1;
    margin-bottom: 10px;
}
.legend-dot {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    margin-right: 4px;
}
.mini-channel-meter {
    width: 100%;
    height: 4px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.08);
    overflow: hidden;
    margin-top: 4px;
}
.mini-channel-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.2s ease;
}

/* ==========================================================================
   HỆ THỐNG NÚT BẤM 3D CYBER-HUD & ARCADE NEON
   ========================================================================== */
@keyframes cyberShimmer {
    0% { left: -120%; }
    35% { left: 140%; }
    100% { left: 140%; }
}

.stButton > button {
    position: relative !important;
    overflow: hidden !important;
    border-radius: 14px !important;
    font-family: 'Nunito', sans-serif !important;
    font-weight: 800 !important;
    font-size: 13.5px !important;
    letter-spacing: 0.25px !important;
    min-height: 44px !important;
    padding: 8px 10px !important;
    color: #F0F9FF !important;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.55) !important;
    background: linear-gradient(180deg, rgba(14, 116, 144, 0.82) 0%, rgba(15, 23, 42, 0.96) 100%) !important;
    border: 1.5px solid #38BDF8 !important;
    box-shadow:
        0 4px 0 #0369A1,
        0 7px 18px rgba(56, 189, 248, 0.30),
        inset 0 1px 0 rgba(186, 230, 253, 0.50) !important;
    transition: transform 0.14s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.16s ease, background 0.16s ease, border-color 0.16s ease !important;
    margin-bottom: 4px !important;
}

.stButton > button:hover:not(:disabled) {
    transform: translateY(-2px) !important;
    color: #FFFFFF !important;
    background: linear-gradient(180deg, rgba(2, 132, 199, 0.94) 0%, rgba(30, 41, 59, 0.98) 100%) !important;
    border-color: #7DD3FC !important;
    box-shadow:
        0 6px 0 #0284C7,
        0 0 24px rgba(56, 189, 248, 0.60),
        inset 0 1px 0 rgba(255, 255, 255, 0.70) !important;
}

.stButton > button:active:not(:disabled) {
    transform: translateY(3px) !important;
    box-shadow:
        0 1px 0 #0369A1,
        0 3px 8px rgba(56, 189, 248, 0.35),
        inset 0 1px 0 rgba(186, 230, 253, 0.35) !important;
}

.stButton > button[kind="primary"],
.stButton > button[data-testid="baseButton-primary"] {
    background: linear-gradient(180deg, #FBBF24 0%, #F59E0B 46%, #EA580C 100%) !important;
    color: #FFFFFF !important;
    font-weight: 900 !important;
    text-shadow: 0 1.5px 2px rgba(124, 45, 18, 0.75) !important;
    border: 1.5px solid #FDE68A !important;
    box-shadow:
        0 4px 0 #9A3412,
        0 8px 22px rgba(245, 158, 11, 0.48),
        inset 0 1.5px 0 rgba(255, 255, 255, 0.72) !important;
}

.stButton > button[kind="primary"]::after,
.stButton > button[data-testid="baseButton-primary"]::after {
    content: "";
    position: absolute;
    top: 0;
    left: -120%;
    width: 65%;
    height: 100%;
    background: linear-gradient(
        115deg,
        rgba(255, 255, 255, 0) 0%,
        rgba(255, 255, 255, 0.42) 50%,
        rgba(255, 255, 255, 0) 100%
    );
    transform: skewX(-22deg);
    animation: cyberShimmer 3.6s infinite ease-in-out;
    pointer-events: none;
}

.stButton > button[kind="primary"]:hover:not(:disabled),
.stButton > button[data-testid="baseButton-primary"]:hover:not(:disabled) {
    transform: translateY(-2px) !important;
    background: linear-gradient(180deg, #FDE047 0%, #F59E0B 50%, #F97316 100%) !important;
    border-color: #FEF9C3 !important;
    box-shadow:
        0 6px 0 #9A3412,
        0 0 28px rgba(251, 191, 36, 0.78),
        inset 0 1.5px 0 rgba(255, 255, 255, 0.85) !important;
}

.stButton > button[kind="primary"]:active:not(:disabled),
.stButton > button[data-testid="baseButton-primary"]:active:not(:disabled) {
    transform: translateY(3px) !important;
    box-shadow:
        0 1px 0 #9A3412,
        0 3px 10px rgba(245, 158, 11, 0.45) !important;
}

.stButton > button:disabled {
    background: rgba(15, 23, 42, 0.72) !important;
    color: #94A3B8 !important;
    text-shadow: none !important;
    border: 1.5px dashed rgba(148, 163, 184, 0.45) !important;
    box-shadow: none !important;
    opacity: 0.85 !important;
    cursor: not-allowed !important;
}
.stButton > button:disabled::after {
    display: none !important;
}

div[data-testid="stTextInput"] input {
    background: rgba(15, 23, 42, 0.94) !important;
    color: #F8FAFC !important;
    border: 2px solid #38BDF8 !important;
    border-radius: 14px !important;
    font-size: 15.5px !important;
    font-weight: 800 !important;
    padding: 10px 14px !important;
    text-align: center;
    box-shadow: 0 0 16px rgba(56, 189, 248, 0.22) !important;
}

.top-status-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    background: rgba(11, 17, 32, 0.88);
    backdrop-filter: blur(12px);
    border: 1.5px solid rgba(56, 189, 248, 0.38);
    border-radius: 14px;
    padding: 8px 14px;
    margin-bottom: 8px;
    font-size: 13.5px;
    flex-wrap: wrap;
}
.seed-badge {
    font-family: 'JetBrains Mono', monospace;
    background: rgba(30, 27, 75, 0.9);
    border: 1px solid #A855F7;
    color: #E9D5FF;
    padding: 2px 9px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 800;
}
.vip-tag {
    background: linear-gradient(90deg, #B45309, #D97706);
    color: #FEF3C7;
    border: 1px solid #FDE047;
    padding: 2px 8px;
    border-radius: 8px;
    font-size: 11.5px;
    font-weight: 900;
}
.coin-pill {
    background: rgba(120, 53, 15, 0.88);
    border: 1.5px solid #F59E0B;
    color: #FDE047;
    font-weight: 800;
    padding: 3px 11px;
    border-radius: 999px;
    font-size: 13px;
    box-shadow: 0 0 12px rgba(245, 158, 11, 0.3);
}

.passive-bar {
    background: rgba(14, 116, 144, 0.28);
    border: 1px solid rgba(56, 189, 248, 0.45);
    border-radius: 12px;
    padding: 7px 12px;
    margin-bottom: 8px;
    font-size: 12.8px;
    color: #BAE6FD;
}

.ach-toast {
    background: linear-gradient(90deg, rgba(120, 53, 15, 0.94) 0%, rgba(88, 28, 135, 0.94) 100%);
    border: 2px solid #FBBF24;
    border-radius: 14px;
    padding: 10px 14px;
    margin-bottom: 10px;
    color: #FEF3C7;
    font-size: 13.8px;
    box-shadow: 0 0 24px rgba(251, 191, 36, 0.42);
}

.news-banner {
    background: rgba(14, 24, 48, 0.90);
    backdrop-filter: blur(12px);
    border: 1.5px solid #38BDF8;
    border-radius: 15px;
    padding: 12px 15px;
    margin: 8px 0 8px 0;
    font-size: 14.5px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.38);
}

.rumor-banner {
    background: rgba(35, 17, 56, 0.90);
    backdrop-filter: blur(12px);
    border: 1.5px dashed #C084FC;
    border-radius: 14px;
    padding: 10px 14px;
    margin: 0 0 12px 0;
    font-size: 14px;
    color: #F3E8FF;
}

.intel-banner {
    background: rgba(49, 16, 66, 0.94);
    backdrop-filter: blur(12px);
    border: 1.5px solid #F472B6;
    border-radius: 14px;
    padding: 11px 14px;
    margin-bottom: 12px;
    color: #FCE7F3;
    font-size: 14px;
}

.fomo-card {
    background: linear-gradient(135deg, rgba(69, 10, 10, 0.94) 0%, rgba(49, 16, 66, 0.94) 100%);
    border: 2px solid #FB7185;
    border-radius: 20px;
    padding: 18px;
    margin: 8px 0 14px 0;
    box-shadow: 0 0 32px rgba(244, 63, 94, 0.42);
}

.archetype-box {
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.94) 0%, rgba(30, 27, 75, 0.94) 100%);
    border: 2px solid #A855F7;
    border-radius: 18px;
    padding: 16px;
    margin: 8px 0;
}

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"] {
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
        padding-top: 0.45rem !important;
    }
    h3 { font-size: 1.18rem !important; }
    div[data-testid="stMetricValue"] { font-size: 1.10rem !important; }
    .stButton > button { font-size: 12.5px !important; padding: 7px 6px !important; }
}
</style>
""", unsafe_allow_html=True)
if not render_auth_gate():
    st.stop()
render_user_bar()
inject_cosmic_bg()
# --- HÀM FORMAT TIỀN TỆ ---
def fmt_vnd(val):
    return f"{val:,.0f} đ"

def fmt_tr(val):
    return f"{val / 1_000_000:,.2f} triệu"

def fmt_delta_short(diff):
    sign = "+" if diff > 0 else "-"
    a = abs(diff)
    if a >= 1_000_000_000:
        return f"{sign}{a / 1_000_000_000:.2f}B"
    if a >= 1_000_000:
        return f"{sign}{a / 1_000_000:.1f}M"
    if a >= 1_000:
        return f"{sign}{a / 1_000:.0f}K"
    return f"{sign}{a:,.0f}"

def trigger_sfx(event_name):
    st.session_state.sfx_counter += 1
    st.session_state.sfx_event = f"{event_name}_{st.session_state.sfx_counter}"

def normalize_seed_code(raw_code):
    cleaned = "".join(ch for ch in (raw_code or "").upper().strip() if ch.isalnum() or ch == "-")
    if not cleaned:
        return f"FIN-{random.randint(1000, 9999)}"
    if not cleaned.startswith(("FIN-", "DAILY-", "HIST-")):
        cleaned = f"FIN-{cleaned}"
    return cleaned[:14]

# --- DẢI TICKER TIN TỨC CHẠY NGANG ---
def render_market_ticker(items):
    parts = []
    for it in items:
        trend = it.get("trend", "news")
        if trend == "up":
            badge = f'<span class="tk-up">▲ {it["value"]}</span>'
        elif trend == "down":
            badge = f'<span class="tk-down">▼ {it["value"]}</span>'
        else:
            badge = f'<span class="tk-news">{it["value"]}</span>'
        parts.append(f'<span><strong class="tk-label">{it["label"]}</strong> {badge}</span>')
    track_html = "".join(parts)

    st.markdown(f"""
    <div class="ticker-wrap">
        <div class="ticker-badge"><span class="live-dot"></span> FIN-WIRE</div>
        <div class="ticker-viewport">
            <div class="ticker-track">
                <div class="ticker-group">{track_html}</div>
                <div class="ticker-group" aria-hidden="true">{track_html}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- GAME JUICE 1: THẺ SỐ DƯ CUỘN MƯỢT 0.7S + CHỮ BAY MỜ LÊN TRÊN ---
def render_animated_balance_card(prev_cap, cur_cap, label_text, trigger_id):
    diff = cur_cap - prev_cap
    delta_txt = fmt_delta_short(diff) if abs(diff) >= 1 else ""
    delta_cls = "up" if diff > 0 else ("down" if diff < 0 else "flat")
    accent = "#34D399" if diff > 0 else ("#FB7185" if diff < 0 else "#38BDF8")

    html = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700;800&family=Nunito:wght@700;800&display=swap" rel="stylesheet">
    <style>
      * { box-sizing: border-box; margin: 0; padding: 0; }
      html, body { background: transparent; overflow: visible; font-family: 'Nunito', sans-serif; }
      .bal-box {
        position: relative;
        background: rgba(11, 17, 32, 0.88);
        backdrop-filter: blur(12px);
        border: 1.5px solid rgba(56, 189, 248, 0.42);
        border-radius: 16px;
        padding: 11px 15px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.48);
      }
      .bal-box::before {
        content: "";
        position: absolute;
        top: 0; left: 14px; right: 14px; height: 2px;
        background: linear-gradient(90deg, transparent, __ACCENT__, transparent);
      }
      .bal-lbl {
        color: #CBD5E1;
        font-size: 13px;
        font-weight: 700;
        margin-bottom: 3px;
      }
      .bal-row {
        position: relative;
        display: flex;
        align-items: baseline;
        justify-content: space-between;
      }
      .bal-num {
        font-family: 'JetBrains Mono', monospace;
        font-size: 20px;
        font-weight: 800;
        color: #38BDF8;
        transition: color 0.25s ease;
      }
      .bal-num.flash-up { color: #34D399; text-shadow: 0 0 14px rgba(52, 211, 153, 0.6); }
      .bal-num.flash-down { color: #FB7185; text-shadow: 0 0 14px rgba(251, 113, 133, 0.6); }
      .float-delta {
        position: absolute;
        right: 2px;
        top: -6px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 16px;
        font-weight: 800;
        pointer-events: none;
        opacity: 0;
        animation: floatDeltaUp 1.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
      }
      .float-delta.up { color: #34D399; text-shadow: 0 0 12px rgba(52, 211, 153, 0.85); }
      .float-delta.down { color: #FB7185; text-shadow: 0 0 12px rgba(251, 113, 133, 0.85); }
      @keyframes floatDeltaUp {
        0%   { opacity: 0; transform: translateY(10px) scale(0.85); }
        18%  { opacity: 1; transform: translateY(0px) scale(1.08); }
        72%  { opacity: 0.92; transform: translateY(-18px) scale(1); }
        100% { opacity: 0; transform: translateY(-30px) scale(0.95); }
      }
    </style>
    </head>
    <body>
      <div class="bal-box">
        <div class="bal-lbl">__LABEL__</div>
        <div class="bal-row">
          <div id="bal-val" class="bal-num"></div>
          <div id="delta-slot"></div>
        </div>
      </div>
      <script>
        (function() {
          const startVal = __START__, endVal = __END__, duration = 700;
          const deltaClass = "__DELTA_CLS__", deltaText = __DELTA_TXT__, triggerId = __TRIGGER_ID__;
          const el = document.getElementById("bal-val");
          const slot = document.getElementById("delta-slot");
          const fmt = (v) => (v / 1000000).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + " triệu";

          let played = false;
          try {
            const p = window.parent;
            p.__finBalAnim = p.__finBalAnim || {};
            if (p.__finBalAnim[triggerId]) played = true;
            else p.__finBalAnim[triggerId] = true;
          } catch (e) {}

          if (Math.abs(startVal - endVal) < 1 || played) {
            el.textContent = fmt(endVal);
            return;
          }

          if (deltaText) {
            slot.innerHTML = '<div class="float-delta ' + deltaClass + '">' + deltaText + '</div>';
          }
          if (deltaClass === "up") el.classList.add("flash-up");
          if (deltaClass === "down") el.classList.add("flash-down");

          const t0 = performance.now();
          function step(now) {
            const prog = Math.min((now - t0) / duration, 1);
            const eased = 1 - Math.pow(1 - prog, 3);
            el.textContent = fmt(startVal + (endVal - startVal) * eased);
            if (prog < 1) requestAnimationFrame(step);
            else {
              el.textContent = fmt(endVal);
              setTimeout(() => el.classList.remove("flash-up", "flash-down"), 350);
            }
          }
          requestAnimationFrame(step);
        })();
      </script>
    </body>
    </html>
    """
    rendered = (
        html.replace("__ACCENT__", accent)
        .replace("__LABEL__", label_text)
        .replace("__START__", str(prev_cap))
        .replace("__END__", str(cur_cap))
        .replace("__DELTA_CLS__", delta_cls)
        .replace("__DELTA_TXT__", json.dumps(delta_txt))
        .replace("__TRIGGER_ID__", json.dumps(trigger_id))
    )
    components.html(rendered, height=74)

# --- GAME JUICE 2: PHÁO GIẤY NEON & RUNG MÀN HÌNH 200MS ---
def trigger_screen_juice(effect, trigger_id):
    if effect not in ("confetti", "shake"):
        return
    js = """
    <!DOCTYPE html><html><head><meta charset="utf-8"/></head><body>
    <script>
      try {
        if (window.frameElement) {
          window.frameElement.style.cssText =
            "position: fixed; width: 0; height: 0; border: none; pointer-events: none; opacity: 0;";
        }
      } catch (e) {}

      (function() {
        const effect = __EFFECT__, triggerId = __TRIGGER_ID__;
        const win = window.parent || window;
        const doc = win.document;

        win.__finJuiceHistory = win.__finJuiceHistory || {};
        if (win.__finJuiceHistory[triggerId]) return;
        win.__finJuiceHistory[triggerId] = true;

        if (effect === "shake") {
          const app = doc.querySelector('[data-testid="stAppViewContainer"]') || doc.body;
          if (!doc.getElementById("fin-shake-css")) {
            const st = doc.createElement("style");
            st.id = "fin-shake-css";
            st.textContent = `
              @keyframes finScreenShake {
                0%   { transform: translate(0, 0) rotate(0deg); }
                20%  { transform: translate(-7px, 3px) rotate(-0.35deg); }
                40%  { transform: translate(7px, -3px) rotate(0.35deg); }
                60%  { transform: translate(-5px, -2px) rotate(-0.2deg); }
                80%  { transform: translate(5px, 2px) rotate(0.2deg); }
                100% { transform: translate(0, 0) rotate(0deg); }
              }
              .fin-shaking { animation: finScreenShake 210ms cubic-bezier(.36,.07,.19,.97) both; }
              .fin-crash-flash {
                position: fixed; inset: 0; z-index: 99998; pointer-events: none;
                box-shadow: inset 0 0 90px rgba(244, 63, 94, 0.78);
                background: rgba(244, 63, 94, 0.14);
                animation: finCrashFade 460ms ease-out forwards;
              }
              @keyframes finCrashFade { 0% { opacity: 1; } 100% { opacity: 0; } }
            `;
            doc.head.appendChild(st);
          }
          app.classList.remove("fin-shaking");
          void app.offsetWidth;
          app.classList.add("fin-shaking");
          const flash = doc.createElement("div");
          flash.className = "fin-crash-flash";
          doc.body.appendChild(flash);
          setTimeout(() => { app.classList.remove("fin-shaking"); flash.remove(); }, 480);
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

          const colors = ["#00F5D4", "#38BDF8", "#FBBF24", "#F43F5E", "#C084FC"];
          const particles = [], W = win.innerWidth, H = win.innerHeight;
          for (let i = 0; i < 110; i++) {
            const fromLeft = i % 2 === 0;
            const angle = fromLeft ? -(Math.PI / 4 + Math.random() * 0.45) : -(Math.PI * 3 / 4 - Math.random() * 0.45);
            const speed = 11 + Math.random() * 11;
            particles.push({
              x: fromLeft ? 0 : W, y: H * 0.82,
              vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed - 3,
              w: 6 + Math.random() * 6, h: 3 + Math.random() * 4,
              color: colors[i % colors.length], rot: Math.random() * Math.PI * 2,
              vrot: (Math.random() - 0.5) * 0.28, alpha: 1,
            });
          }
          let frame = 0;
          function animate() {
            ctx.clearRect(0, 0, W, H);
            let alive = 0;
            for (const p of particles) {
              p.x += p.vx; p.y += p.vy; p.vy += 0.34; p.vx *= 0.985; p.rot += p.vrot;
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
            if (alive > 0 && frame < 180) win.requestAnimationFrame(animate);
            else canvas.remove();
          }
          win.requestAnimationFrame(animate);
        }
      })();
    </script>
    </body></html>
    """
    components.html(
        js.replace("__EFFECT__", json.dumps(effect)).replace("__TRIGGER_ID__", json.dumps(trigger_id)),
        height=0
    )

# --- BỘ TỔNG HỢP ÂM THANH CYBERPUNK TÍCH HỢP ---
def render_cyber_sound_engine(sound_enabled=True, sfx_event=None):
    payload = json.dumps({
        "enabled": bool(sound_enabled),
        "event": sfx_event or ""
    })

    template = """
    <!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"></head>
    <body>
    <script>
        try {
            if (window.frameElement) {
                window.frameElement.style.cssText =
                    "position: fixed; width: 0; height: 0; border: none; pointer-events: none; opacity: 0;";
            }
        } catch (e) {}

        const CFG = __PAYLOAD__;
        const host = (() => {
            try { return window.parent || window; } catch (e) { return window; }
        })();

        host.__finSoundEnabled = CFG.enabled;

        function getAudioCtx() {
            const AC = host.AudioContext || host.webkitAudioContext || window.AudioContext || window.webkitAudioContext;
            if (!AC) return null;
            if (!host.__finAudioCtx) {
                host.__finAudioCtx = new AC();
            }
            if (host.__finAudioCtx.state === "suspended") {
                host.__finAudioCtx.resume().catch(() => {});
            }
            return host.__finAudioCtx;
        }

        function playTone(ctx, freqStart, freqEnd, duration, type = "sine", gainVal = 0.08, delay = 0) {
            const now = ctx.currentTime + delay;
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = type;
            osc.frequency.setValueAtTime(freqStart, now);
            if (freqEnd !== freqStart) {
                osc.frequency.exponentialRampToValueAtTime(Math.max(20, freqEnd), now + duration);
            }
            gain.gain.setValueAtTime(0.0001, now);
            gain.gain.linearRampToValueAtTime(gainVal, now + 0.012);
            gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);

            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now);
            osc.stop(now + duration + 0.02);
        }

        function playSfx(name) {
            if (!host.__finSoundEnabled) return;
            const ctx = getAudioCtx();
            if (!ctx) return;

            if (name === "click") {
                playTone(ctx, 760, 1180, 0.055, "sine", 0.065, 0);
            } else if (name === "primary_click") {
                playTone(ctx, 523.25, 783.99, 0.09, "triangle", 0.09, 0);
            } else if (name === "confirm") {
                playTone(ctx, 523.25, 523.25, 0.09, "triangle", 0.08, 0.00);
                playTone(ctx, 659.25, 659.25, 0.09, "triangle", 0.08, 0.07);
                playTone(ctx, 783.99, 1046.5, 0.16, "sine", 0.09, 0.14);
            } else if (name === "coin") {
                playTone(ctx, 987.77, 987.77, 0.08, "sine", 0.085, 0.00);
                playTone(ctx, 1318.51, 1318.51, 0.22, "sine", 0.095, 0.075);
            } else if (name === "card") {
                playTone(ctx, 360, 920, 0.18, "sawtooth", 0.055, 0.00);
                playTone(ctx, 880, 1320, 0.16, "sine", 0.08, 0.10);
            } else if (name === "siren") {
                playTone(ctx, 680, 920, 0.16, "sawtooth", 0.07, 0.00);
                playTone(ctx, 920, 620, 0.18, "sawtooth", 0.07, 0.16);
                playTone(ctx, 680, 980, 0.20, "sawtooth", 0.075, 0.34);
            } else if (name === "win") {
                playTone(ctx, 523.25, 523.25, 0.10, "triangle", 0.09, 0.00);
                playTone(ctx, 659.25, 659.25, 0.10, "triangle", 0.09, 0.09);
                playTone(ctx, 783.99, 783.99, 0.10, "triangle", 0.09, 0.18);
                playTone(ctx, 1046.5, 1046.5, 0.28, "sine", 0.11, 0.27);
            } else if (name === "lose") {
                playTone(ctx, 349.23, 311.13, 0.16, "sawtooth", 0.065, 0.00);
                playTone(ctx, 293.66, 220.00, 0.28, "triangle", 0.08, 0.15);
            } else if (name === "victory") {
                const notes = [523.25, 659.25, 783.99, 1046.5, 783.99, 1046.5];
                const times = [0.00, 0.10, 0.20, 0.30, 0.44, 0.56];
                notes.forEach((n, idx) => {
                    playTone(ctx, n, n, idx === 5 ? 0.36 : 0.11, "triangle", 0.10, times[idx]);
                });
            } else if (name === "gameover") {
                playTone(ctx, 329.63, 293.66, 0.18, "sawtooth", 0.06, 0.00);
                playTone(ctx, 261.63, 220.00, 0.20, "sawtooth", 0.06, 0.18);
                playTone(ctx, 196.00, 146.83, 0.38, "triangle", 0.08, 0.36);
            }
        }

        try {
            const pDoc = host.document;
            if (pDoc && !host.__finClickBound) {
                host.__finClickBound = true;
                pDoc.addEventListener("pointerdown", (e) => {
                    getAudioCtx();
                    if (!host.__finSoundEnabled) return;
                    const btn = e.target.closest("button");
                    if (btn && !btn.disabled) {
                        const isPrimary = btn.getAttribute("kind") === "primary" ||
                            btn.getAttribute("data-testid") === "baseButton-primary";
                        playSfx(isPrimary ? "primary_click" : "click");
                    }
                }, true);
            }
        } catch (e) {}

        if (CFG.enabled && CFG.event && host.__finLastSfx !== CFG.event) {
            host.__finLastSfx = CFG.event;
            const baseName = CFG.event.split("_")[0];
            setTimeout(() => playSfx(baseName), 40);
        }
    </script>
    </body>
    </html>
    """
    html_code = template.replace("__PAYLOAD__", payload)
    components.html(html_code, height=0)

# --- DỮ LIỆU PHỤ KIỆN CỬA HÀNG + NỘI TẠI (PASSIVE SKILLS) ---
SHOP_ACCESSORIES = [
    {
        "id": "tophat",
        "name": "🎩 Mũ Chóp Phố Wall",
        "price": 15,
        "slot": "head",
        "passive_short": "🎩 +1.5% lãi Trái phiếu/vòng",
        "desc": "Nội tại Lãi Kép: Tăng thêm +1.5% lợi nhuận mỗi vòng cho kênh Trái phiếu & Tiết kiệm."
    },
    {
        "id": "vr_visor",
        "name": "🥽 Kính Cyber-VR Neon",
        "price": 35,
        "slot": "eyes",
        "passive_short": "🥽 Quét Tin Giả Vòng 1",
        "desc": "Nội tại Máy Quét: Tự động cảnh báo đỏ nếu Tin Đồn Hành Lang ở Vòng 1 là Bẫy Úp Bô."
    },
    {
        "id": "briefcase",
        "name": "💼 Cặp Táp Quỹ Đầu Tư",
        "price": 45,
        "slot": "hand",
        "passive_short": "💼 +15% FinCoin cuối trận",
        "desc": "Nội tại Phí Quản Lý: Cộng thêm +15% FinCoin thưởng khi kết thúc mỗi trận đấu."
    },
    {
        "id": "crown",
        "name": "👑 Vương Miện Cá Mập",
        "price": 60,
        "slot": "head",
        "passive_short": "👑 +3% lãi kênh chủ lực",
        "desc": "Nội tại Uy Quyền: Tăng thêm +3% lợi nhuận cho kênh chiếm tỷ trọng cao nhất (khi có lãi)."
    },
    {
        "id": "jetpack",
        "name": "🚀 Tên Lửa Phản Lực",
        "price": 80,
        "slot": "back",
        "passive_short": "🚀 Hoàn 20% tiền lỗ vòng",
        "desc": "Nội tại Giảm Chấn: Tự động hoàn lại 20% mức thiệt hại nếu tổng kết vòng bị lỗ."
    },
    {
        "id": "founder_aura",
        "name": "🌟 Hào Quang Nhà Sáng Lập",
        "price": 0,
        "slot": "back",
        "exclusive": True,
        "passive_short": "🌟 +2% nhóm tăng trưởng & +20% FC",
        "desc": "Độc quyền Mật Mã Tác Giả: Tăng +2% lãi cho VN30, Tech, Crypto và +20% FinCoin cuối trận."
    }
]


# --- HỆ THỐNG TÙY CHỈNH NHÂN VẬT (COSMETIC, KHÔNG TÁC ĐỘNG LỢI SUẤT) ---
AVATAR_OPTIONS = {
    "🐱": "Mèo Neon",
    "🤖": "Robot Fin",
    "🦊": "Cáo Quant",
    "🐼": "Gấu Trader",
    "🐉": "Rồng Crypto",
    "🦈": "Cá Mập Phố Wall",
    "🐸": "Ếch Bull Market",
    "🐙": "Bạch Tuộc Analyst",
}
AVATAR_THEMES = {
    "Cyan": "#38BDF8",
    "Magenta": "#E879F9",
    "Gold": "#FBBF24",
    "Emerald": "#34D399",
    "Crimson": "#FB7185",
    "Violet": "#A78BFA",
}
PLAYER_TITLE_OPTIONS = [
    "Cư dân mới", "Nhà đầu tư tập sự", "Thợ săn xu hướng", "Bậc thầy quản trị rủi ro",
    "Cá mập FIN-CITY", "Huyền thoại phố tài chính"
]

# NPC Rival là đối thủ mô phỏng, dùng cùng dữ liệu biến động thị trường với người chơi.
RIVAL_CONFIG = [
    {"id": "shark", "name": "SharkBot", "avatar": "🦈", "style": "Tấn công", "tagline": "Ưa cổ phiếu và tài sản tăng trưởng", "risk": "Cao"},
    {"id": "professor", "name": "Professor Mèo", "avatar": "🧠", "style": "Phòng thủ", "tagline": "Ưu tiên trái phiếu và vàng", "risk": "Thấp"},
    {"id": "ghost", "name": "Ghost Trader", "avatar": "👻", "style": "Theo tín hiệu", "tagline": "Phân bổ theo điểm TA/FA", "risk": "Trung bình"},
    {"id": "whale", "name": "Whale-09", "avatar": "🐋", "style": "Theo dòng tiền", "tagline": "Chọn nhóm tài sản có động lực vĩ mô", "risk": "Cao"},
]

# --- FACTION SYSTEM: PHE PHÁI CƯ DÂN FIN-CITY ---
FACTION_CONFIG = {
    "quant": {
        "name": "Quant Corporation", "icon": "🧠", "tagline": "Dữ liệu là quyền lực",
        "description": "Mạng lưới Quant chuyên phát hiện tín hiệu bất thường và hành vi thao túng.",
        "perk": "Giảm 25% tác động trực tiếp của một cú thao túng lên tài sản mục tiêu.",
        "effect": "quant_shield"
    },
    "gold": {
        "name": "Gold Syndicate", "icon": "🥇", "tagline": "Phòng thủ trước bão tố",
        "description": "Liên minh tài sản trú ẩn, ưu tiên sức bền của danh mục.",
        "perk": "Giảm 10% mức lỗ tương đối ở Trái phiếu và Vàng SJC.",
        "effect": "safe_loss_damp"
    },
    "crypto": {
        "name": "Crypto Rebels", "icon": "🪙", "tagline": "Biến động tạo cơ hội",
        "description": "Những nhà giao dịch chấp nhận rủi ro để săn tìm mức tăng trưởng lớn.",
        "perk": "Tăng 7% độ lớn biến động của Tech/Crypto theo cả hai chiều.",
        "effect": "risk_amplifier"
    },
    "central": {
        "name": "Central Bank Alliance", "icon": "🏦", "tagline": "Ổn định là nền móng",
        "description": "Liên minh ngân hàng chú trọng thanh khoản và kiểm soát thua lỗ.",
        "perk": "Giảm 5% mức lỗ tương đối trên tất cả tài sản.",
        "effect": "portfolio_loss_damp"
    },
}

# --- DỮ LIỆU 8 HUY HIỆU THÀNH TỰU ẨN (MỖI HUY HIỆU THƯỞNG +15 FINCOIN) ---
ACHIEVEMENTS_CONFIG = [
    {
        "id": "sharp_eye",
        "icon": "👁️",
        "name": "Tỉnh Táo Tàu",
        "reward": 15,
        "desc": "Né thành công 3 Tin Đồn Giả (Bẫy Úp Bô) trong cùng một trận đấu."
    },
    {
        "id": "steel_heart",
        "icon": "🫀",
        "name": "Tim Thép Gan Vàng",
        "reward": 15,
        "desc": "Chọn Gồng Lệnh / Bắt Đáy trong sự kiện FOMO và chốt vòng lãi từ +25% trở lên."
    },
    {
        "id": "rags_to_riches",
        "icon": "🎓",
        "name": "Tay Trắng Dựng Nghiệp",
        "reward": 15,
        "desc": "Phá đảo thành công kịch bản Sinh Viên Khởi Nghiệp từ vốn 15 triệu."
    },
    {
        "id": "debt_slayer",
        "icon": "💳",
        "name": "Người Hùng Thoát Nợ",
        "reward": 15,
        "desc": "Hoàn thành mục tiêu trả sạch nợ trong kịch bản Vượt Bão Nợ Nần."
    },
    {
        "id": "diamond_fortress",
        "icon": "🏰",
        "name": "Pháo Đài Bất Khả Xâm Phạm",
        "reward": 15,
        "desc": "Hoàn thành trọn vẹn một trận đấu mà không bị lỗ bất kỳ vòng nào."
    },
    {
        "id": "whale_roi",
        "icon": "🐋",
        "name": "Cá Mập X2 Tài Khoản",
        "reward": 15,
        "desc": "Đạt mức sinh lời ROI từ +100% trở lên (nhân đôi tài sản ban đầu)."
    },
    {
        "id": "collector",
        "icon": "🛍️",
        "name": "Tín Đồ Thời Trang 2077",
        "reward": 15,
        "desc": "Sở hữu từ 3 phụ kiện trở lên trong Cửa Hàng Mèo Fin."
    },
    {
        "id": "founder_fan",
        "icon": "🌟",
        "name": "Fan Cứng Của Tác Giả",
        "reward": 15,
        "desc": "Kích hoạt thành công Mật Mã Tác Giả bí mật."
    }
]

def unlock_achievement(ach_id):
    if ach_id in st.session_state.unlocked_achievements:
        return False
    ach = next((a for a in ACHIEVEMENTS_CONFIG if a["id"] == ach_id), None)
    if not ach:
        return False
    st.session_state.unlocked_achievements.append(ach_id)
    actual_reward = mint_fincoin(st.session_state.get("player_name", ""), ach["reward"], f"Thành tựu: {ach['name']}")
    st.session_state.achievement_notifications.append(
        f"{ach['icon']} Mở khóa thành tựu <b>{ach['name']}</b> (+{actual_reward} 🪙 FC)!"
        if actual_reward else f"{ach['icon']} Mở khóa thành tựu <b>{ach['name']}</b>! Hard Cap đã đạt, không phát hành thêm FC."
    )
    save_player_profile()
    return True

# --- FIN-EX: KINH TẾ FINCOIN NỘI BỘ (DYNAMIC ECONOMY + HARD CAP) ---
FINCOIN_HARD_CAP = 10_000_000
FINCOIN_INITIAL_GRANT = 25
FINCREDITS_INITIAL_GRANT = 10_000
FINCOIN_INITIAL_MARKET_PRICE = 100  # CR cho mỗi FC; chỉ là giá tham chiếu ban đầu
FINEX_FEE_BPS = 50  # 0,50% phí giao dịch, thu bằng FIN Credits (CR)
FINEX_MAX_ORDER_QTY = 1_000_000
FINEX_MAX_ORDER_PRICE = 1_000_000

# --- LƯU TRỮ DÀI HẠN: SQLITE (CÓ THỂ THAY BẰNG SUPABASE KHI DEPLOY CLOUD) ---
def _db_path():
    configured = os.getenv("FIN_CITY_DB_PATH", "").strip()
    candidates = [Path(configured)] if configured else []
    candidates += [Path(__file__).parent / "fin_city_data.sqlite3", Path.home() / ".fin_city_2077" / "fin_city_data.sqlite3"]
    for candidate in candidates:
        try:
            candidate.parent.mkdir(parents=True, exist_ok=True)
            probe = sqlite3.connect(str(candidate))
            probe.execute("SELECT 1")
            probe.close()
            return candidate
        except Exception:
            continue
    return None


def _db_connect():
    path = _db_path()
    if path is None:
        return None
    try:
        conn = sqlite3.connect(str(path), timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 15000")
        return conn
    except Exception:
        return None


def init_persistence_db():
    conn = _db_connect()
    if conn is None:
        return False
    try:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS player_profiles (
            player_name TEXT PRIMARY KEY,
            fin_coins INTEGER NOT NULL DEFAULT 25,
            owned_accessories TEXT NOT NULL DEFAULT '[]',
            equipped_accessories TEXT NOT NULL DEFAULT '[]',
            unlocked_achievements TEXT NOT NULL DEFAULT '[]',
            city_upgrades TEXT NOT NULL DEFAULT '{"quant":0,"bank":0,"exchange":0}',
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS match_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            archetype TEXT,
            diff_name TEXT,
            diff_key TEXT,
            profit REAL,
            roi REAL,
            seed_code TEXT,
            day_key TEXT,
            is_daily INTEGER NOT NULL DEFAULT 0,
            history_json TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(player_name, seed_code, diff_key, day_key)
        );
        CREATE INDEX IF NOT EXISTS idx_match_seed ON match_results(seed_code, roi DESC);
        CREATE INDEX IF NOT EXISTS idx_match_daily ON match_results(day_key, is_daily, roi DESC);
        CREATE TABLE IF NOT EXISTS community_clubs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL COLLATE NOCASE UNIQUE,
            description TEXT NOT NULL DEFAULT '',
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS community_members (
            club_id INTEGER NOT NULL,
            player_name TEXT NOT NULL COLLATE NOCASE,
            role TEXT NOT NULL DEFAULT 'member',
            joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (club_id, player_name),
            FOREIGN KEY (club_id) REFERENCES community_clubs(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS community_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            club_id INTEGER NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (club_id) REFERENCES community_clubs(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS community_post_likes (
            post_id INTEGER NOT NULL,
            player_name TEXT NOT NULL COLLATE NOCASE,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (post_id, player_name),
            FOREIGN KEY (post_id) REFERENCES community_posts(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS community_comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            player_name TEXT NOT NULL,
            body TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (post_id) REFERENCES community_posts(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS fincoin_economy (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            hard_cap INTEGER NOT NULL,
            minted_total INTEGER NOT NULL DEFAULT 0,
            burned_total INTEGER NOT NULL DEFAULT 0,
            treasury_credits INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS fincoin_wallets (
            player_name TEXT PRIMARY KEY COLLATE NOCASE,
            balance_fc INTEGER NOT NULL DEFAULT 0 CHECK (balance_fc >= 0),
            balance_credits INTEGER NOT NULL DEFAULT 0 CHECK (balance_credits >= 0),
            locked_fc INTEGER NOT NULL DEFAULT 0 CHECK (locked_fc >= 0),
            locked_credits INTEGER NOT NULL DEFAULT 0 CHECK (locked_credits >= 0),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS fincoin_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL COLLATE NOCASE,
            side TEXT NOT NULL CHECK (side IN ('buy', 'sell')),
            price INTEGER NOT NULL CHECK (price > 0),
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            remaining INTEGER NOT NULL CHECK (remaining >= 0),
            locked_fc INTEGER NOT NULL DEFAULT 0 CHECK (locked_fc >= 0),
            locked_credits INTEGER NOT NULL DEFAULT 0 CHECK (locked_credits >= 0),
            status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'filled', 'cancelled')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_fincoin_orders_book ON fincoin_orders(status, side, price, id);
        CREATE INDEX IF NOT EXISTS idx_fincoin_orders_player ON fincoin_orders(player_name, status, id DESC);
        CREATE TABLE IF NOT EXISTS fincoin_trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buy_order_id INTEGER NOT NULL,
            sell_order_id INTEGER NOT NULL,
            buyer TEXT NOT NULL,
            seller TEXT NOT NULL,
            price INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            fee_credits INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_fincoin_trades_time ON fincoin_trades(id DESC);
        CREATE TABLE IF NOT EXISTS fincoin_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL COLLATE NOCASE,
            entry_type TEXT NOT NULL,
            delta_fc INTEGER NOT NULL DEFAULT 0,
            delta_credits INTEGER NOT NULL DEFAULT 0,
            reference TEXT,
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_fincoin_ledger_player ON fincoin_ledger(player_name, id DESC);
        CREATE TABLE IF NOT EXISTS fincoin_market_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            last_price INTEGER NOT NULL DEFAULT 100,
            last_trade_at TEXT,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """)
        # Migration an toàn cho database đã được tạo bởi phiên bản trước.
        profile_columns = {row[1] for row in conn.execute("PRAGMA table_info(player_profiles)").fetchall()}
        if "avatar_config" not in profile_columns:
            conn.execute("ALTER TABLE player_profiles ADD COLUMN avatar_config TEXT NOT NULL DEFAULT '{}'")
        if "faction_id" not in profile_columns:
            conn.execute("ALTER TABLE player_profiles ADD COLUMN faction_id TEXT NOT NULL DEFAULT ''")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_community_posts ON community_posts(club_id, id DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_community_members ON community_members(player_name COLLATE NOCASE)")
        conn.execute("INSERT OR IGNORE INTO fincoin_economy (id, hard_cap, minted_total, burned_total, treasury_credits) VALUES (1, ?, 0, 0, 0)", (FINCOIN_HARD_CAP,))
        conn.execute("INSERT OR IGNORE INTO fincoin_market_state (id, last_price) VALUES (1, ?)", (FINCOIN_INITIAL_MARKET_PRICE,))
        # Di trú ví cũ: số dư FC hiện có được giữ nguyên; mỗi hồ sơ cũ nhận 10.000 CR khởi tạo.
        conn.execute("""
            INSERT OR IGNORE INTO fincoin_wallets (player_name, balance_fc, balance_credits)
            SELECT player_name, MAX(0, fin_coins), ? FROM player_profiles
        """, (FINCREDITS_INITIAL_GRANT,))
        # Tổng phát hành ban đầu phải bao phủ toàn bộ FC đã tồn tại từ các phiên bản cũ.
        wallet_total = conn.execute("SELECT COALESCE(SUM(balance_fc + locked_fc), 0) FROM fincoin_wallets").fetchone()[0]
        econ = conn.execute("SELECT minted_total, hard_cap, burned_total FROM fincoin_economy WHERE id=1").fetchone()
        migrated_minted = max(int(econ[0]), int(wallet_total) + int(econ[2]))
        conn.execute("UPDATE fincoin_economy SET minted_total=?, updated_at=CURRENT_TIMESTAMP WHERE id=1", (migrated_minted,))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


init_persistence_db()


# ==============================================================================
# FIN-EX CORE • HARD-CAP MINTING, BURN SINKS, ESCROW, ORDER MATCHING & LEDGER
# ==============================================================================
def _finex_record_ledger(conn, player_name, entry_type, delta_fc=0, delta_credits=0, reference=None, note=""):
    conn.execute(
        "INSERT INTO fincoin_ledger(player_name, entry_type, delta_fc, delta_credits, reference, note) VALUES (?, ?, ?, ?, ?, ?)",
        (str(player_name), str(entry_type), int(delta_fc), int(delta_credits), str(reference) if reference is not None else None, str(note)[:240])
    )


def _ensure_fincoin_wallet_conn(conn, player_name):
    clean_name = " ".join(str(player_name or "").split())[:40]
    if not clean_name or clean_name == "Cư dân FIN-CITY":
        return False
    row = conn.execute("SELECT player_name FROM fincoin_wallets WHERE player_name = ? COLLATE NOCASE", (clean_name,)).fetchone()
    if row:
        return True
    economy = conn.execute("SELECT hard_cap, minted_total FROM fincoin_economy WHERE id=1").fetchone()
    if not economy:
        conn.execute("INSERT OR IGNORE INTO fincoin_economy(id, hard_cap, minted_total) VALUES (1, ?, 0)", (FINCOIN_HARD_CAP,))
        economy = conn.execute("SELECT hard_cap, minted_total FROM fincoin_economy WHERE id=1").fetchone()
    grant = max(0, min(FINCOIN_INITIAL_GRANT, int(economy["hard_cap"]) - int(economy["minted_total"])))
    conn.execute(
        "INSERT INTO fincoin_wallets(player_name, balance_fc, balance_credits) VALUES (?, ?, ?)",
        (clean_name, grant, FINCREDITS_INITIAL_GRANT)
    )
    if grant:
        conn.execute("UPDATE fincoin_economy SET minted_total=minted_total+?, updated_at=CURRENT_TIMESTAMP WHERE id=1", (grant,))
        _finex_record_ledger(conn, clean_name, "initial_mint", delta_fc=grant, note="Phát hành FC khởi tạo cư dân mới")
    _finex_record_ledger(conn, clean_name, "credit_grant", delta_credits=FINCREDITS_INITIAL_GRANT, note="FIN Credits khởi tạo; chỉ là đơn vị định giá nội bộ")
    return True


def ensure_fincoin_wallet(player_name):
    conn = _db_connect()
    if conn is None:
        return False
    try:
        conn.execute("BEGIN IMMEDIATE")
        ok = _ensure_fincoin_wallet_conn(conn, player_name)
        conn.commit()
        return ok
    except Exception:
        conn.rollback()
        return False
    finally:
        conn.close()


def get_fincoin_wallet(player_name):
    conn = _db_connect()
    if conn is None or not player_name:
        return {"balance_fc": 0, "balance_credits": 0, "locked_fc": 0, "locked_credits": 0}
    try:
        row = conn.execute("SELECT balance_fc, balance_credits, locked_fc, locked_credits FROM fincoin_wallets WHERE player_name=? COLLATE NOCASE", (player_name,)).fetchone()
        return dict(row) if row else {"balance_fc": 0, "balance_credits": 0, "locked_fc": 0, "locked_credits": 0}
    finally:
        conn.close()


def refresh_fincoin_wallet_session():
    player_name = st.session_state.get("player_name", "")
    wallet = get_fincoin_wallet(player_name)
    st.session_state.fin_coins = int(wallet.get("balance_fc", 0))
    st.session_state.market_credits = int(wallet.get("balance_credits", 0))
    st.session_state.fincoin_locked_fc = int(wallet.get("locked_fc", 0))
    st.session_state.fincoin_locked_credits = int(wallet.get("locked_credits", 0))
    return wallet


def mint_fincoin(player_name, amount, reason="Phần thưởng FIN-CITY"):
    """Phát hành FC mới, luôn kiểm tra Hard Cap trong transaction khóa ghi."""
    amount = max(0, int(amount))
    if amount <= 0 or not ensure_fincoin_wallet(player_name):
        return 0
    conn = _db_connect()
    if conn is None:
        return 0
    actual = 0
    try:
        conn.execute("BEGIN IMMEDIATE")
        wallet = conn.execute("SELECT balance_fc FROM fincoin_wallets WHERE player_name=? COLLATE NOCASE", (player_name,)).fetchone()
        economy = conn.execute("SELECT hard_cap, minted_total FROM fincoin_economy WHERE id=1").fetchone()
        if not wallet or not economy:
            conn.rollback()
            return 0
        actual = max(0, min(amount, int(economy["hard_cap"]) - int(economy["minted_total"])))
        if actual:
            conn.execute("UPDATE fincoin_wallets SET balance_fc=balance_fc+?, updated_at=CURRENT_TIMESTAMP WHERE player_name=? COLLATE NOCASE", (actual, player_name))
            conn.execute("UPDATE fincoin_economy SET minted_total=minted_total+?, updated_at=CURRENT_TIMESTAMP WHERE id=1", (actual,))
            _finex_record_ledger(conn, player_name, "mint", delta_fc=actual, note=reason)
        conn.commit()
    except Exception:
        conn.rollback()
        actual = 0
    finally:
        conn.close()
    if st.session_state.get("player_name", "").lower() == str(player_name).lower():
        refresh_fincoin_wallet_session()
    return actual


def spend_fincoin(player_name, amount, reason="Chi tiêu trong FIN-CITY"):
    """Đốt FC khi sử dụng sink; burned_total tăng nhưng không tái mở Hard Cap."""
    amount = max(0, int(amount))
    if amount <= 0 or not ensure_fincoin_wallet(player_name):
        return amount == 0
    conn = _db_connect()
    if conn is None:
        return False
    ok = False
    try:
        conn.execute("BEGIN IMMEDIATE")
        cur = conn.execute(
            "UPDATE fincoin_wallets SET balance_fc=balance_fc-?, updated_at=CURRENT_TIMESTAMP WHERE player_name=? COLLATE NOCASE AND balance_fc>=?",
            (amount, player_name, amount)
        )
        if cur.rowcount == 1:
            conn.execute("UPDATE fincoin_economy SET burned_total=burned_total+?, updated_at=CURRENT_TIMESTAMP WHERE id=1", (amount,))
            _finex_record_ledger(conn, player_name, "burn", delta_fc=-amount, note=reason)
            ok = True
        conn.commit()
    except Exception:
        conn.rollback()
        ok = False
    finally:
        conn.close()
    if st.session_state.get("player_name", "").lower() == str(player_name).lower():
        refresh_fincoin_wallet_session()
    return ok


def get_fincoin_economy():
    conn = _db_connect()
    if conn is None:
        return {"hard_cap": FINCOIN_HARD_CAP, "minted_total": 0, "burned_total": 0, "treasury_credits": 0, "last_price": FINCOIN_INITIAL_MARKET_PRICE, "volume_24h": 0}
    try:
        economy = conn.execute("SELECT hard_cap, minted_total, burned_total, treasury_credits FROM fincoin_economy WHERE id=1").fetchone()
        market = conn.execute("SELECT last_price, last_trade_at FROM fincoin_market_state WHERE id=1").fetchone()
        volume = conn.execute("SELECT COALESCE(SUM(price*quantity),0) FROM fincoin_trades WHERE created_at >= datetime('now','-1 day')").fetchone()[0]
        result = dict(economy) if economy else {"hard_cap": FINCOIN_HARD_CAP, "minted_total": 0, "burned_total": 0, "treasury_credits": 0}
        result["last_price"] = int(market["last_price"]) if market else FINCOIN_INITIAL_MARKET_PRICE
        result["last_trade_at"] = market["last_trade_at"] if market else None
        result["volume_24h"] = int(volume or 0)
        result["circulating_supply"] = max(0, int(result["minted_total"]) - int(result["burned_total"]))
        return result
    finally:
        conn.close()


def get_fincoin_order_book(limit=12):
    conn = _db_connect()
    if conn is None:
        return {"bids": [], "asks": []}
    try:
        bids = conn.execute("""
            SELECT price, SUM(remaining) AS quantity, COUNT(*) AS orders
            FROM fincoin_orders WHERE status='open' AND side='buy' AND remaining>0
            GROUP BY price ORDER BY price DESC LIMIT ?
        """, (int(limit),)).fetchall()
        asks = conn.execute("""
            SELECT price, SUM(remaining) AS quantity, COUNT(*) AS orders
            FROM fincoin_orders WHERE status='open' AND side='sell' AND remaining>0
            GROUP BY price ORDER BY price ASC LIMIT ?
        """, (int(limit),)).fetchall()
        return {"bids": [dict(r) for r in bids], "asks": [dict(r) for r in asks]}
    finally:
        conn.close()


def get_fincoin_open_orders(player_name, limit=30):
    conn = _db_connect()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT id, side, price, quantity, remaining, locked_fc, locked_credits, status, created_at
            FROM fincoin_orders WHERE player_name=? COLLATE NOCASE AND status='open'
            ORDER BY id DESC LIMIT ?
        """, (player_name, int(limit))).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_fincoin_trades(limit=50):
    conn = _db_connect()
    if conn is None:
        return []
    try:
        rows = conn.execute("SELECT id, buyer, seller, price, quantity, fee_credits, created_at FROM fincoin_trades ORDER BY id DESC LIMIT ?", (int(limit),)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_fincoin_ledger(player_name, limit=40):
    conn = _db_connect()
    if conn is None:
        return []
    try:
        rows = conn.execute("SELECT id, entry_type, delta_fc, delta_credits, reference, note, created_at FROM fincoin_ledger WHERE player_name=? COLLATE NOCASE ORDER BY id DESC LIMIT ?", (player_name, int(limit))).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def place_fincoin_limit_order(player_name, side, price, quantity):
    """Đặt limit order FC/CR. Lệnh khớp theo giá maker, có escrow và chống tự khớp."""
    side = str(side).lower().strip()
    price = int(price)
    quantity = int(quantity)
    if side not in ("buy", "sell"):
        return False, "Loại lệnh không hợp lệ.", None
    if price < 1 or price > FINEX_MAX_ORDER_PRICE or quantity < 1 or quantity > FINEX_MAX_ORDER_QTY:
        return False, "Giá hoặc khối lượng nằm ngoài giới hạn giao dịch.", None
    if not ensure_fincoin_wallet(player_name):
        return False, "Không thể khởi tạo ví FIN-EX. Hãy kiểm tra cơ sở dữ liệu.", None
    conn = _db_connect()
    if conn is None:
        return False, "FIN-EX hiện không kết nối được cơ sở dữ liệu.", None
    filled = 0
    order_id = None
    try:
        conn.execute("BEGIN IMMEDIATE")
        wallet = conn.execute("SELECT balance_fc, balance_credits FROM fincoin_wallets WHERE player_name=? COLLATE NOCASE", (player_name,)).fetchone()
        if side == "buy":
            required = price * quantity
            if int(wallet["balance_credits"]) < required:
                conn.rollback()
                return False, f"Bạn cần {required:,} CR nhưng ví hiện có {int(wallet['balance_credits']):,} CR.", None
            conn.execute("UPDATE fincoin_wallets SET balance_credits=balance_credits-?, locked_credits=locked_credits+?, updated_at=CURRENT_TIMESTAMP WHERE player_name=? COLLATE NOCASE", (required, required, player_name))
            locked_fc, locked_credits = 0, required
        else:
            if int(wallet["balance_fc"]) < quantity:
                conn.rollback()
                return False, f"Bạn cần {quantity:,} FC nhưng ví khả dụng chỉ có {int(wallet['balance_fc']):,} FC.", None
            conn.execute("UPDATE fincoin_wallets SET balance_fc=balance_fc-?, locked_fc=locked_fc+?, updated_at=CURRENT_TIMESTAMP WHERE player_name=? COLLATE NOCASE", (quantity, quantity, player_name))
            locked_fc, locked_credits = quantity, 0
        cur = conn.execute("""
            INSERT INTO fincoin_orders(player_name, side, price, quantity, remaining, locked_fc, locked_credits)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (player_name, side, price, quantity, quantity, locked_fc, locked_credits))
        order_id = int(cur.lastrowid)
        _finex_record_ledger(conn, player_name, "order_lock", reference=order_id, note=f"Khóa tài sản cho lệnh {'mua' if side=='buy' else 'bán'} {quantity} FC @ {price} CR")

        remaining = quantity
        new_locked_fc = locked_fc
        new_locked_credits = locked_credits
        if side == "buy":
            counterparties = conn.execute("""
                SELECT * FROM fincoin_orders
                WHERE status='open' AND side='sell' AND remaining>0 AND price<=? AND LOWER(player_name)<>LOWER(?) AND id<>?
                ORDER BY price ASC, id ASC
            """, (price, player_name, order_id)).fetchall()
        else:
            counterparties = conn.execute("""
                SELECT * FROM fincoin_orders
                WHERE status='open' AND side='buy' AND remaining>0 AND price>=? AND LOWER(player_name)<>LOWER(?) AND id<>?
                ORDER BY price DESC, id ASC
            """, (price, player_name, order_id)).fetchall()

        for opposite in counterparties:
            if remaining <= 0:
                break
            opposite_remaining = int(opposite["remaining"])
            if opposite_remaining <= 0:
                continue
            trade_qty = min(remaining, opposite_remaining)
            if side == "buy":
                buyer = player_name
                seller = opposite["player_name"]
                buy_order_id, sell_order_id = order_id, int(opposite["id"])
                trade_price = int(opposite["price"])  # Giá của lệnh bán đang chờ (maker)
                buyer_limit = price
                buyer_locked_release = buyer_limit * trade_qty
                seller_locked_release = trade_qty
                new_locked_credits -= buyer_locked_release
                opposite_locked_fc = max(0, int(opposite["locked_fc"]) - seller_locked_release)
                opposite_locked_credits = int(opposite["locked_credits"])
                opposite_locked_fc_new = opposite_locked_fc
                opposite_locked_credits_new = opposite_locked_credits
                buyer_credit_refund = max(0, (buyer_limit - trade_price) * trade_qty)
            else:
                buyer = opposite["player_name"]
                seller = player_name
                buy_order_id, sell_order_id = int(opposite["id"]), order_id
                trade_price = int(opposite["price"])  # Giá của lệnh mua đang chờ (maker)
                buyer_limit = int(opposite["price"])
                buyer_locked_release = buyer_limit * trade_qty
                seller_locked_release = trade_qty
                new_locked_fc -= seller_locked_release
                opposite_locked_credits_new = max(0, int(opposite["locked_credits"]) - buyer_locked_release)
                opposite_locked_fc_new = int(opposite["locked_fc"])
                buyer_credit_refund = 0

            gross = trade_price * trade_qty
            fee = min(gross, max(1, (gross * FINEX_FEE_BPS) // 10_000))
            seller_net = gross - fee

            # Chuyển FC từ escrow người bán sang số dư khả dụng người mua.
            conn.execute("""
                UPDATE fincoin_wallets SET balance_fc=balance_fc+?, updated_at=CURRENT_TIMESTAMP
                WHERE player_name=? COLLATE NOCASE
            """, (trade_qty, buyer))
            conn.execute("""
                UPDATE fincoin_wallets SET locked_fc=locked_fc-?, balance_credits=balance_credits+?, updated_at=CURRENT_TIMESTAMP
                WHERE player_name=? COLLATE NOCASE AND locked_fc>=?
            """, (trade_qty, seller_net, seller, trade_qty))
            # Giải ngân CR đã escrow của bên mua; phần chênh lệch giá limit được hoàn lại.
            conn.execute("""
                UPDATE fincoin_wallets SET locked_credits=locked_credits-?, balance_credits=balance_credits+?, updated_at=CURRENT_TIMESTAMP
                WHERE player_name=? COLLATE NOCASE AND locked_credits>=?
            """, (buyer_locked_release, buyer_credit_refund, buyer, buyer_locked_release))

            if side == "buy":
                opposite_remaining -= trade_qty
                opposite_locked = opposite_locked_fc_new
                conn.execute("UPDATE fincoin_orders SET remaining=?, locked_fc=?, status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (opposite_remaining, opposite_locked, "filled" if opposite_remaining == 0 else "open", int(opposite["id"])))
            else:
                opposite_remaining -= trade_qty
                opposite_locked = opposite_locked_credits_new
                conn.execute("UPDATE fincoin_orders SET remaining=?, locked_credits=?, status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (opposite_remaining, opposite_locked, "filled" if opposite_remaining == 0 else "open", int(opposite["id"])))

            remaining -= trade_qty
            filled += trade_qty
            conn.execute("UPDATE fincoin_economy SET treasury_credits=treasury_credits+?, updated_at=CURRENT_TIMESTAMP WHERE id=1", (fee,))
            conn.execute("INSERT INTO fincoin_trades(buy_order_id, sell_order_id, buyer, seller, price, quantity, fee_credits) VALUES (?, ?, ?, ?, ?, ?, ?)", (buy_order_id, sell_order_id, buyer, seller, trade_price, trade_qty, fee))
            trade_ref = f"TRADE-{conn.execute('SELECT last_insert_rowid()').fetchone()[0]}"
            _finex_record_ledger(conn, buyer, "trade_buy", delta_fc=trade_qty, delta_credits=-gross, reference=trade_ref, note=f"Mua {trade_qty} FC @ {trade_price} CR")
            _finex_record_ledger(conn, seller, "trade_sell", delta_fc=-trade_qty, delta_credits=seller_net, reference=trade_ref, note=f"Bán {trade_qty} FC @ {trade_price} CR; phí {fee} CR")
            _finex_record_ledger(conn, "FIN-EX Treasury", "trade_fee", delta_credits=fee, reference=trade_ref, note="Phí giao dịch 0,50% bằng CR")
            conn.execute("UPDATE fincoin_market_state SET last_price=?, last_trade_at=CURRENT_TIMESTAMP, updated_at=CURRENT_TIMESTAMP WHERE id=1", (trade_price,))

        status = "filled" if remaining == 0 else "open"
        conn.execute("UPDATE fincoin_orders SET remaining=?, locked_fc=?, locked_credits=?, status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (remaining, new_locked_fc, new_locked_credits, status, order_id))
        conn.commit()
        return True, f"Đã nhận lệnh #{order_id}. Khớp {filled:,}/{quantity:,} FC; còn treo {remaining:,} FC.", {"order_id": order_id, "filled": filled, "remaining": remaining}
    except Exception as exc:
        conn.rollback()
        return False, f"Không thể xử lý lệnh FIN-EX: {exc}", None
    finally:
        conn.close()
        if st.session_state.get("player_name", "").lower() == str(player_name).lower():
            refresh_fincoin_wallet_session()


def cancel_fincoin_order(order_id, player_name):
    conn = _db_connect()
    if conn is None:
        return False, "Không kết nối được FIN-EX."
    try:
        conn.execute("BEGIN IMMEDIATE")
        order = conn.execute("SELECT * FROM fincoin_orders WHERE id=? AND player_name=? COLLATE NOCASE AND status='open'", (int(order_id), player_name)).fetchone()
        if not order:
            conn.rollback()
            return False, "Lệnh không tồn tại, đã khớp hết hoặc không thuộc về bạn."
        locked_fc = int(order["locked_fc"])
        locked_credits = int(order["locked_credits"])
        conn.execute("""
            UPDATE fincoin_wallets SET balance_fc=balance_fc+?, locked_fc=locked_fc-?,
                balance_credits=balance_credits+?, locked_credits=locked_credits-?, updated_at=CURRENT_TIMESTAMP
            WHERE player_name=? COLLATE NOCASE AND locked_fc>=? AND locked_credits>=?
        """, (locked_fc, locked_fc, locked_credits, locked_credits, player_name, locked_fc, locked_credits))
        conn.execute("UPDATE fincoin_orders SET remaining=0, locked_fc=0, locked_credits=0, status='cancelled', updated_at=CURRENT_TIMESTAMP WHERE id=?", (int(order_id),))
        _finex_record_ledger(conn, player_name, "order_cancel", reference=order_id, note="Hủy lệnh; tài sản escrow được hoàn lại")
        conn.commit()
        return True, f"Đã hủy lệnh #{int(order_id)} và hoàn lại tài sản đang khóa."
    except Exception:
        conn.rollback()
        return False, "Không thể hủy lệnh ở thời điểm này."
    finally:
        conn.close()
        if st.session_state.get("player_name", "").lower() == str(player_name).lower():
            refresh_fincoin_wallet_session()


def load_player_profile(player_name):
    conn = _db_connect()
    if conn is None or not player_name:
        return None
    try:
        row = conn.execute("SELECT * FROM player_profiles WHERE player_name = ?", (player_name,)).fetchone()
        if not row:
            return None
        wallet = conn.execute("SELECT balance_fc, balance_credits FROM fincoin_wallets WHERE player_name=? COLLATE NOCASE", (player_name,)).fetchone()
        return {
            "fin_coins": int(wallet["balance_fc"]) if wallet else int(row["fin_coins"]),
            "market_credits": int(wallet["balance_credits"]) if wallet else FINCREDITS_INITIAL_GRANT,
            "owned_accessories": json.loads(row["owned_accessories"] or "[]"),
            "equipped_accessories": json.loads(row["equipped_accessories"] or "[]"),
            "unlocked_achievements": json.loads(row["unlocked_achievements"] or "[]"),
            "city_upgrades": json.loads(row["city_upgrades"] or '{"quant":0,"bank":0,"exchange":0}'),
            "avatar_config": json.loads(row["avatar_config"] or '{"icon":"🐱","theme":"Cyan","title":"Cư dân mới"}'),
            "faction_id": str(row["faction_id"] or ""),
        }
    except Exception:
        return None
    finally:
        conn.close()


def save_player_profile():
    player_name = st.session_state.get("player_name", "")
    if not player_name or player_name == "Cư dân FIN-CITY":
        return False
    conn = _db_connect()
    if conn is None:
        return False
    try:
        wallet_row = conn.execute("SELECT balance_fc FROM fincoin_wallets WHERE player_name=? COLLATE NOCASE", (player_name,)).fetchone()
        persisted_fin_coins = int(wallet_row["balance_fc"]) if wallet_row else int(st.session_state.get("fin_coins", 0))
        conn.execute("""
            INSERT INTO player_profiles (player_name, fin_coins, owned_accessories, equipped_accessories, unlocked_achievements, city_upgrades, avatar_config, faction_id, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(player_name) DO UPDATE SET
                fin_coins=excluded.fin_coins,
                owned_accessories=excluded.owned_accessories,
                equipped_accessories=excluded.equipped_accessories,
                unlocked_achievements=excluded.unlocked_achievements,
                city_upgrades=excluded.city_upgrades,
                avatar_config=excluded.avatar_config,
                faction_id=excluded.faction_id,
                updated_at=CURRENT_TIMESTAMP
        """, (
            player_name,
            persisted_fin_coins,
            json.dumps(st.session_state.get("owned_accessories", []), ensure_ascii=False),
            json.dumps(st.session_state.get("equipped_accessories", []), ensure_ascii=False),
            json.dumps(st.session_state.get("unlocked_achievements", []), ensure_ascii=False),
            json.dumps(st.session_state.get("city_upgrades", {"quant": 0, "bank": 0, "exchange": 0}), ensure_ascii=False),
            json.dumps(st.session_state.get("avatar_config", {"icon":"🐱", "theme":"Cyan", "title":"Cư dân mới"}), ensure_ascii=False),
            str(st.session_state.get("faction_id", "")),
        ))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def save_match_result(archetype, diff_name, profit, roi_pct):
    conn = _db_connect()
    if conn is None:
        return False
    day_key = st.session_state.get("daily_date") if st.session_state.get("is_daily_challenge") else datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d")
    try:
        conn.execute("""
            INSERT INTO match_results (player_name, archetype, diff_name, diff_key, profit, roi, seed_code, day_key, is_daily, history_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(player_name, seed_code, diff_key, day_key) DO UPDATE SET
                archetype=excluded.archetype,
                diff_name=excluded.diff_name,
                profit=CASE WHEN excluded.roi >= match_results.roi THEN excluded.profit ELSE match_results.profit END,
                roi=MAX(match_results.roi, excluded.roi),
                history_json=CASE WHEN excluded.roi >= match_results.roi THEN excluded.history_json ELSE match_results.history_json END,
                is_daily=MAX(match_results.is_daily, excluded.is_daily)
        """, (
            st.session_state.player_name, archetype, diff_name, st.session_state.diff_key,
            float(profit), float(roi_pct), st.session_state.seed_code, day_key,
            1 if st.session_state.get("is_daily_challenge") else 0,
            json.dumps(st.session_state.get("history", []), ensure_ascii=False),
        ))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def get_saved_leaderboard(limit=12):
    conn = _db_connect()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT m.player_name AS name, m.archetype, m.diff_name AS diff, m.profit, m.roi
            FROM match_results AS m
            WHERE m.is_daily = 0
              AND m.roi = (
                  SELECT MAX(best.roi) FROM match_results AS best
                  WHERE best.is_daily = 0
                    AND best.player_name = m.player_name
                    AND best.diff_key = m.diff_key
              )
            GROUP BY m.player_name, m.diff_key
            ORDER BY m.roi DESC, m.profit DESC LIMIT ?
        """, (int(limit),)).fetchall()
        return [dict(row) for row in rows]
    except Exception:
        return []
    finally:
        conn.close()


def get_daily_leaderboard(day_key=None, limit=10):
    day_key = day_key or datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d")
    conn = _db_connect()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT player_name AS name, archetype, diff_name AS diff, profit, roi
            FROM match_results
            WHERE is_daily = 1 AND day_key = ?
            ORDER BY roi DESC, profit DESC LIMIT ?
        """, (day_key, int(limit))).fetchall()
        return [dict(row) for row in rows]
    except Exception:
        return []
    finally:
        conn.close()


def get_ghost_history(seed_code, player_name):
    conn = _db_connect()
    if conn is None:
        return None
    try:
        row = conn.execute("""
            SELECT player_name, history_json, roi
            FROM match_results
            WHERE seed_code = ? AND LOWER(player_name) != LOWER(?)
            ORDER BY roi DESC LIMIT 1
        """, (seed_code, player_name)).fetchone()
        if not row:
            return None
        return {"name": row["player_name"], "history": json.loads(row["history_json"] or "[]"), "roi": row["roi"]}
    except Exception:
        return None
    finally:
        conn.close()


def build_passport_code():
    payload = {
        "v": 1,
        "name": st.session_state.get("player_name", ""),
        # FC nằm trong ví máy chủ, không xuất vào hộ chiếu để tránh sao chép số dư.
        "owned_accessories": st.session_state.get("owned_accessories", []),
        "equipped_accessories": st.session_state.get("equipped_accessories", []),
        "unlocked_achievements": st.session_state.get("unlocked_achievements", []),
        "city_upgrades": st.session_state.get("city_upgrades", {"quant": 0, "bank": 0, "exchange": 0}),
        "avatar_config": st.session_state.get("avatar_config", {"icon":"🐱", "theme":"Cyan", "title":"Cư dân mới"}),
        "faction_id": st.session_state.get("faction_id", ""),
    }
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return "FINPASS-" + base64.urlsafe_b64encode(zlib.compress(raw)).decode("ascii").rstrip("=")


def restore_passport_code(code):
    try:
        token = (code or "").strip()
        if not token.startswith("FINPASS-"):
            return False, "Mã hộ chiếu không đúng định dạng FINPASS."
        encoded = token[len("FINPASS-"):]
        encoded += "=" * (-len(encoded) % 4)
        payload = json.loads(zlib.decompress(base64.urlsafe_b64decode(encoded.encode("ascii"))).decode("utf-8"))
        if payload.get("v") != 1 or not payload.get("name"):
            return False, "Mã hộ chiếu không hợp lệ hoặc thiếu tên cư dân."
        st.session_state.player_name = str(payload["name"])[:40]
        ensure_fincoin_wallet(st.session_state.player_name)
        refresh_fincoin_wallet_session()
        st.session_state.owned_accessories = list(payload.get("owned_accessories", []))
        st.session_state.equipped_accessories = list(payload.get("equipped_accessories", []))
        st.session_state.unlocked_achievements = list(payload.get("unlocked_achievements", []))
        st.session_state.city_upgrades = payload.get("city_upgrades", {"quant": 0, "bank": 0, "exchange": 0})
        faction_from_passport = str(payload.get("faction_id", ""))
        st.session_state.faction_id = faction_from_passport if faction_from_passport in FACTION_CONFIG else ""
        avatar = payload.get("avatar_config", {})
        st.session_state.avatar_config = {
            "icon": avatar.get("icon", "🐱") if avatar.get("icon", "🐱") in AVATAR_OPTIONS else "🐱",
            "theme": avatar.get("theme", "Cyan") if avatar.get("theme", "Cyan") in AVATAR_THEMES else "Cyan",
            "title": avatar.get("title", "Cư dân mới") if avatar.get("title", "Cư dân mới") in PLAYER_TITLE_OPTIONS else "Cư dân mới",
        }
        save_player_profile()
        return True, f"Đã khôi phục hồ sơ cư dân {st.session_state.player_name}."
    except Exception:
        return False, "Không thể đọc mã hộ chiếu. Hãy kiểm tra xem mã có bị thiếu ký tự không."


def apply_black_market_purchase(item, currency, target_key=None):
    costs = {"shield": (3_000_000, 12), "intel": (2_000_000, 8), "bollinger": (4_000_000, 15)}
    vnd_cost, coin_cost = costs[item]
    if currency == "profit":
        available = max(0, st.session_state.current_capital - st.session_state.initial_capital)
        if available < vnd_cost:
            return False, "Bạn chưa có đủ tiền lãi để mua đặc quyền này."
        st.session_state.current_capital -= vnd_cost
        if st.session_state.history:
            st.session_state.history[-1]["Tổng vốn (triệu)"] = round(st.session_state.current_capital / 1_000_000, 2)
    else:
        discount = max(0.70, 1.0 - 0.10 * int(st.session_state.get("city_upgrades", {}).get("exchange", 0)))
        actual_cost = int(round(coin_cost * discount))
        if st.session_state.fin_coins < actual_cost:
            return False, f"Bạn cần {actual_cost} FinCoin để mua đặc quyền này."
        if not spend_fincoin(st.session_state.player_name, actual_cost, f"Chợ Đen: {item}"):
            return False, "Không thể trừ FC từ ví. Hãy thử lại."
    if item == "shield":
        st.session_state.black_market_shield_key = target_key
    elif item == "intel":
        st.session_state.macro_intel_next = True
    elif item == "bollinger":
        st.session_state.round_bollinger_unlocked = True
    save_player_profile()
    return True, "Giao dịch thành công! Đặc quyền đã được kích hoạt."


def upgrade_city_tower(tower_key):
    costs = {"quant": [20, 45, 80], "bank": [25, 50, 85], "exchange": [20, 40, 70]}
    level = int(st.session_state.city_upgrades.get(tower_key, 0))
    if level >= 3:
        return False, "Công trình đã đạt cấp tối đa."
    cost = costs[tower_key][level]
    if st.session_state.fin_coins < cost:
        return False, f"Bạn cần {cost} FinCoin để nâng cấp."
    if not spend_fincoin(st.session_state.player_name, cost, f"Nâng cấp công trình: {tower_key}"):
        return False, "Không thể trừ FC từ ví. Hãy thử lại."
    st.session_state.city_upgrades[tower_key] = level + 1
    save_player_profile()
    return True, f"Đã nâng cấp công trình lên cấp {level + 1}!"



# ==============================================================================
# FIN AI COMPANION • NPC RIVAL • CỘNG ĐỒNG CƯ DÂN
# ==============================================================================
def fin_ai_companion_reply(topic="overview"):
    """Cố vấn theo luật và dữ liệu mô phỏng trong trận; không gọi mô hình AI bên ngoài."""
    round_no = int(st.session_state.get("current_round", 1))
    max_rounds = int(st.session_state.get("max_rounds", 1))
    scen = st.session_state.get("scenario", {}) or {}
    analytics = st.session_state.get("round_analytics", {}) or {}
    allocations = {a["key"]: int(st.session_state.get(f"alloc_{a['key']}", a["default_pct"])) for a in ASSETS_CONFIG}
    top_alloc_key = max(allocations, key=allocations.get) if allocations else None
    top_asset = next((a["name"] for a in ASSETS_CONFIG if a["key"] == top_alloc_key), "chưa xác định")
    top_signal_key = max(analytics, key=lambda k: analytics.get(k, {}).get("score", 0)) if analytics else top_alloc_key
    top_signal_asset = next((a["name"] for a in ASSETS_CONFIG if a["key"] == top_signal_key), "chưa xác định")
    total_risky = allocations.get("stocks", 0) + allocations.get("tech", 0) + allocations.get("crypto", 0)
    overbought = [a["name"] for a in ASSETS_CONFIG if analytics.get(a["key"], {}).get("rsi", 50) > 75]
    next_phase = scen.get("next_phase", "chưa có dự báo")
    phase = scen.get("phase", "thị trường hiện tại")
    rumor = st.session_state.get("current_rumor", {}) or {}

    if topic == "portfolio":
        if overbought:
            warning = " RSI đang ở vùng quá mua tại " + ", ".join(overbought) + ". Tránh dồn tỷ trọng lớn chỉ vì giá vừa tăng mạnh."
        else:
            warning = " Chưa thấy RSI vượt ngưỡng quá mua 75 trong các kênh hiện tại."
        if total_risky >= 60:
            risk_note = "Tỷ trọng nhóm rủi ro đang cao; hãy kiểm tra xem bạn có đủ tài sản phòng thủ và vốn chịu lỗ hay không."
        elif total_risky <= 25:
            risk_note = "Danh mục thiên về phòng thủ; điều này giảm độ nhạy với cú sốc nhưng cũng có thể hạn chế mức tăng."
        else:
            risk_note = "Tỷ trọng nhóm rủi ro đang ở mức trung gian; hãy so sánh lợi suất kỳ vọng với khả năng chịu lỗ."
        return f"Bạn đang phân bổ nhiều nhất vào {top_asset} ({allocations.get(top_alloc_key, 0)}%).{warning} {risk_note} Đây là tín hiệu mô phỏng để tham khảo, không phải lời khuyên đầu tư thật."
    if topic == "macro":
        return f"Chu kỳ hiện tại là **{phase}**. Mắt xích kế tiếp trong mô hình trận đấu là **{next_phase}**. Hãy quan sát lãi suất, lạm phát và độ rộng biến động trước khi chuyển danh mục; dự báo chu kỳ không đảm bảo kết quả vòng sau."
    if topic == "rumor":
        target = rumor.get("target_name", "một kênh tài sản")
        intel_tip = st.session_state.get("intel_tip") or ""
        if intel_tip:
            status = "Thông tin Tình Báo đang có cho thấy: " + intel_tip
        else:
            status = "Mình chưa thể xác minh tin này chỉ từ tiêu đề. Bạn cần đối chiếu điểm TA/FA, RSI và có thể dùng thẻ Tình Báo để mở thêm dữ kiện."
        return f"Tin đồn hiện tại nhắm vào {target}. {status} Đừng ra quyết định chỉ dựa vào lời truyền miệng."
    if topic == "rivals":
        rivals = st.session_state.get("rivals", [])
        if not rivals:
            return "Các đối thủ sẽ xuất hiện khi bạn bắt đầu một trận mới. Mỗi người có phong cách phân bổ khác nhau và cùng chịu biến động thị trường."
        leader = max(rivals, key=lambda r: r.get("capital", 0))
        return f"Hiện {leader['avatar']} **{leader['name']}** đang dẫn đầu nhóm Rival với {fmt_vnd(leader['capital'])}. Bạn có thể xem bảng so sánh vốn ở mục NPC Rival. Đừng cố sao chép đối thủ nếu tín hiệu và mức chịu rủi ro của bạn khác họ."
    if topic == "fomo":
        return "Khi thị trường biến động mạnh, hãy tạm dừng và tự hỏi: luận điểm đầu tư có thay đổi không, dữ liệu nào xác nhận tin tức, và nếu sai thì mức lỗ tối đa là bao nhiêu? Một quyết định tốt không nhất thiết phải giao dịch ở mọi vòng."
    if topic == "world":
        event = scen.get("world_event") or {}
        if not event:
            return "Vòng này chưa ghi nhận sự kiện thế giới đặc biệt. Hãy tập trung vào chu kỳ vĩ mô và dữ liệu của từng tài sản."
        return f"Sự kiện thế giới hiện tại là **{event.get('title', 'Sự kiện thị trường')}**. {event.get('summary', '')} Tác động theo từng tài sản là mô phỏng; hãy xem phần World Event để biết các nhóm chịu ảnh hưởng chính."
    if topic == "manipulation":
        manip = scen.get("market_manipulation") or {}
        if not manip:
            return "Fin chưa ghi nhận dấu hiệu thao túng nổi bật trong vòng này. Điều đó không có nghĩa mọi tín hiệu đều chắc chắn; hãy đối chiếu giá, khối lượng, RSI và tin tức."
        clue = manip.get("clue", "Có dấu hiệu bất thường trong dòng lệnh.")
        faction_note = " Phe Quant Corporation có lợi thế giảm một phần tác động trực tiếp của cú thao túng." if st.session_state.get("faction_id") == "quant" else ""
        return f"Có nghi vấn **{manip.get('title', 'thao túng thị trường')}** tại {manip.get('target_name', 'một tài sản')}. Dấu vết: {clue}.{faction_note} Đừng kết luận chỉ từ một chỉ báo đơn lẻ."
    return f"Chào bạn! Mình là Fin AI Companion 🐱. Đây là vòng {round_no}/{max_rounds}, thị trường đang ở pha **{phase}** và mô hình dự báo mắt xích tiếp theo là **{next_phase}**. Kênh có điểm TA/FA nổi bật nhất hiện tại là {top_signal_asset}; còn tỷ trọng lớn nhất của bạn đang ở {top_asset}. Bạn có thể hỏi mình về danh mục, chu kỳ, tin đồn, đối thủ, sự kiện thế giới, thao túng hoặc tâm lý FOMO."


def initialize_rivals(seed_code, initial_capital):
    rivals = []
    for cfg in RIVAL_CONFIG:
        rivals.append({
            **cfg,
            "capital": float(initial_capital),
            "history": [{"Vòng": 0, "Tổng vốn (triệu)": round(initial_capital / 1_000_000, 2)}],
            "last_allocations": {},
            "last_pnl": 0.0,
        })
    st.session_state.rivals = rivals
    st.session_state.rival_seed = seed_code


def get_rival_allocations(rival, analytics, scenario, round_no, seed_code):
    keys = [a["key"] for a in ASSETS_CONFIG]
    if rival["id"] == "shark":
        base = {"bonds": 5, "gold": 10, "stocks": 25, "tech": 30, "crypto": 30}
    elif rival["id"] == "professor":
        base = {"bonds": 45, "gold": 30, "stocks": 15, "tech": 5, "crypto": 5}
    elif rival["id"] == "ghost":
        ranked = sorted(keys, key=lambda k: analytics.get(k, {}).get("score", 50), reverse=True)
        weights = [35, 25, 20, 10, 10]
        base = {k: 0 for k in keys}
        for key, weight in zip(ranked, weights):
            base[key] = weight
    else:  # Whale: thiên về nhóm có động lực xác suất vĩ mô cao nhất.
        shifts = scenario.get("prob_shift", {})
        ranked = sorted(keys, key=lambda k: shifts.get(k, 0), reverse=True)
        weights = [50, 25, 10, 10, 5]
        base = {k: 0 for k in keys}
        for key, weight in zip(ranked, weights):
            base[key] = weight

    # Biến thiên nhẹ nhưng lặp lại được theo mã trận, giúp Rival không cứng nhắc.
    rng = random.Random(f"{seed_code}|{rival['id']}|{round_no}")
    donor = rng.choice(keys)
    receiver = rng.choice([k for k in keys if k != donor])
    if base[donor] >= 5:
        base[donor] -= 5
        base[receiver] += 5
    return base


def update_rivals_for_round():
    rivals = st.session_state.get("rivals", [])
    outcomes = st.session_state.get("pre_rolled_outcomes", {})
    analytics = st.session_state.get("round_analytics", {})
    scenario = st.session_state.get("scenario", {})
    round_no = int(st.session_state.get("current_round", 1))
    seed_code = st.session_state.get("seed_code", "FIN-2077")
    for rival in rivals:
        alloc = get_rival_allocations(rival, analytics, scenario, round_no, seed_code)
        before = float(rival.get("capital", st.session_state.get("initial_capital", 0)))
        weighted_return = sum((alloc.get(k, 0) / 100.0) * outcomes.get(k, {}).get("ret_rate", 0.0) for k in alloc)
        after = max(0.0, before * (1.0 + weighted_return))
        rival["capital"] = after
        rival["last_allocations"] = alloc
        rival["last_pnl"] = after - before
        rival["history"].append({"Vòng": round_no, "Tổng vốn (triệu)": round(after / 1_000_000, 2)})
    st.session_state.rivals = rivals


def community_create_club(name, description, player_name):
    name = " ".join((name or "").split())[:32]
    description = (description or "").strip()[:180]
    if len(name) < 3:
        return False, "Tên câu lạc bộ cần từ 3 ký tự trở lên."
    conn = _db_connect()
    if conn is None:
        return False, "Không kết nối được SQLite để tạo câu lạc bộ."
    try:
        cur = conn.execute("INSERT INTO community_clubs(name, description, created_by) VALUES (?, ?, ?)", (name, description, player_name))
        club_id = cur.lastrowid
        conn.execute("INSERT OR IGNORE INTO community_members(club_id, player_name, role) VALUES (?, ?, 'founder')", (club_id, player_name))
        conn.commit()
        return True, f"Đã tạo câu lạc bộ {name}!"
    except sqlite3.IntegrityError:
        return False, "Tên câu lạc bộ đã được sử dụng. Hãy chọn tên khác."
    except Exception:
        return False, "Chưa thể tạo câu lạc bộ lúc này."
    finally:
        conn.close()


def community_list_clubs(player_name=None):
    conn = _db_connect()
    if conn is None:
        return []
    try:
        rows = conn.execute("""
            SELECT c.id, c.name, c.description, c.created_by, c.created_at,
                   COUNT(m.player_name) AS members,
                   MAX(CASE WHEN LOWER(m.player_name)=LOWER(?) THEN 1 ELSE 0 END) AS is_member
            FROM community_clubs c LEFT JOIN community_members m ON m.club_id=c.id
            GROUP BY c.id ORDER BY members DESC, c.id DESC LIMIT 50
        """, (player_name or "",)).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        conn.close()


def community_join_club(club_id, player_name):
    conn = _db_connect()
    if conn is None:
        return False
    try:
        conn.execute("INSERT OR IGNORE INTO community_members(club_id, player_name, role) VALUES (?, ?, 'member')", (int(club_id), player_name))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def community_leave_club(club_id, player_name):
    conn = _db_connect()
    if conn is None:
        return False, "Không kết nối được cơ sở dữ liệu."
    try:
        row = conn.execute("SELECT role FROM community_members WHERE club_id=? AND LOWER(player_name)=LOWER(?)", (int(club_id), player_name)).fetchone()
        if not row:
            return False, "Bạn chưa tham gia câu lạc bộ này."
        if row["role"] == "founder":
            return False, "Người sáng lập không thể rời câu lạc bộ. Hãy giữ vai trò chủ nhiệm hoặc tạo câu lạc bộ khác."
        conn.execute("DELETE FROM community_members WHERE club_id=? AND LOWER(player_name)=LOWER(?)", (int(club_id), player_name))
        conn.commit()
        return True, "Đã rời câu lạc bộ."
    except Exception:
        return False, "Chưa thể rời câu lạc bộ lúc này."
    finally:
        conn.close()


def community_create_post(body, player_name, club_id=None):
    body = (body or "").strip()
    if len(body) < 3:
        return False, "Bài viết cần ít nhất 3 ký tự."
    if len(body) > 500:
        return False, "Bài viết tối đa 500 ký tự."
    conn = _db_connect()
    if conn is None:
        return False, "Không kết nối được cơ sở dữ liệu."
    try:
        if club_id is not None:
            member = conn.execute("SELECT 1 FROM community_members WHERE club_id=? AND LOWER(player_name)=LOWER(?)", (int(club_id), player_name)).fetchone()
            if not member:
                return False, "Bạn cần tham gia câu lạc bộ trước khi đăng bài."
        conn.execute("INSERT INTO community_posts(player_name, club_id, body) VALUES (?, ?, ?)", (player_name, club_id, body))
        conn.commit()
        return True, "Đã đăng bài thành công!"
    except Exception:
        return False, "Chưa thể đăng bài lúc này."
    finally:
        conn.close()


def community_list_posts(club_id=None, limit=30):
    conn = _db_connect()
    if conn is None:
        return []
    try:
        if club_id is None:
            rows = conn.execute("""
                SELECT p.id, p.player_name, p.body, p.created_at, p.club_id, c.name AS club_name,
                       (SELECT COUNT(*) FROM community_post_likes l WHERE l.post_id=p.id) AS likes
                FROM community_posts p LEFT JOIN community_clubs c ON c.id=p.club_id
                WHERE p.club_id IS NULL ORDER BY p.id DESC LIMIT ?
            """, (int(limit),)).fetchall()
        else:
            rows = conn.execute("""
                SELECT p.id, p.player_name, p.body, p.created_at, p.club_id, c.name AS club_name,
                       (SELECT COUNT(*) FROM community_post_likes l WHERE l.post_id=p.id) AS likes
                FROM community_posts p LEFT JOIN community_clubs c ON c.id=p.club_id
                WHERE p.club_id=? ORDER BY p.id DESC LIMIT ?
            """, (int(club_id), int(limit))).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        conn.close()


def community_like_post(post_id, player_name):
    conn = _db_connect()
    if conn is None:
        return False
    try:
        conn.execute("INSERT OR IGNORE INTO community_post_likes(post_id, player_name) VALUES (?, ?)", (int(post_id), player_name))
        conn.commit()
        return True
    except Exception:
        return False
    finally:
        conn.close()


def community_add_comment(post_id, player_name, body):
    body = (body or "").strip()
    if len(body) < 1 or len(body) > 250:
        return False, "Bình luận cần từ 1 đến 250 ký tự."
    conn = _db_connect()
    if conn is None:
        return False, "Không kết nối được cơ sở dữ liệu."
    try:
        conn.execute("INSERT INTO community_comments(post_id, player_name, body) VALUES (?, ?, ?)", (int(post_id), player_name, body))
        conn.commit()
        return True, "Đã gửi bình luận."
    except Exception:
        return False, "Chưa thể gửi bình luận."
    finally:
        conn.close()


def community_get_comments(post_id, limit=8):
    conn = _db_connect()
    if conn is None:
        return []
    try:
        rows = conn.execute("SELECT player_name, body, created_at FROM community_comments WHERE post_id=? ORDER BY id DESC LIMIT ?", (int(post_id), int(limit))).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
    finally:
        conn.close()

def _daily_seed():
    day = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%d%m%Y")
    return f"DAILY-{day}"


def _app_challenge_link(seed_code, mode):
    # Dùng JS ở browser để lấy origin/path thực tế, không cần hard-code tên app Streamlit.
    return "?" + urlencode({"seed": seed_code, "mode": mode})

# --- BẢNG XẾP HẠNG CÁ MẬP DÙNG CHUNG QUA CACHE ---
@st.cache_resource
def get_global_leaderboard():
    board = [
        {"name": "Warren Mèofett", "archetype": "🛡️ Hệ Pháo Đài Phòng Thủ", "diff": "🟡 Trung bình", "profit": 58_500_000, "roi": 58.5},
        {"name": "Sói Già Phố Fin", "archetype": "🦈 Hệ Chiến Thần All-In", "diff": "🔴 Khó", "profit": 94_000_000, "roi": 94.0},
        {"name": "Nữ Hoàng Trái Phiếu", "archetype": "⚖️ Hệ Kiến Trúc Sư Cân Bằng", "diff": "🟢 Dễ", "profit": 34_200_000, "roi": 34.2},
        {"name": "Elon Meowsk", "archetype": "🚀 Hệ Thợ Săn Kỳ Lân", "diff": "🎓 Sinh Viên", "profit": 13_200_000, "roi": 88.0},
        {"name": "Cá Mập Quận 1", "archetype": "🏄 Hệ Thánh Lướt Sóng", "diff": "💳 Trả Nợ", "profit": 45_600_000, "roi": 76.0},
    ]
    for saved in get_saved_leaderboard(12):
        saved["diff"] = str(saved.get("diff", "")).split("•")[0].strip()
        existing = next((x for x in board if x["name"].lower() == saved["name"].lower() and x["diff"] == saved["diff"]), None)
        if existing:
            if float(saved.get("roi") or 0) > float(existing.get("roi") or 0):
                existing.update(saved)
        else:
            board.append(saved)
    board.sort(key=lambda x: x.get("roi", 0), reverse=True)
    return board[:12]

def record_to_leaderboard(player_name, archetype_title, diff_name, profit, roi_pct):
    _dk = st.session_state.get("diff_key", "")
    _tp = ALL_MODES.get(_dk, {}).get("target_profit", 0)
    track_match_end(
        player_name=player_name,
        diff_name=diff_name,
        seed_code=st.session_state.get("seed_code", "N/A"),
        init_cap=st.session_state.get("initial_capital", 0),
        final_cap=st.session_state.get("current_capital", 0),
        roi_pct=roi_pct,
        is_win=(profit >= _tp),
        archetype_title=archetype_title,
    )
    board = get_global_leaderboard()
    short_diff = diff_name.split("•")[0].strip()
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
            "advice": "Ở các mức độ Khó hoặc Kịch Bản Nợ Nần, hãy mạnh dạn trích 25–35% sang VN30 hoặc Tech để kịp chạm mốc."
        }
    elif avg_shift >= 32:
        return {
            "title": "🏄 Hệ Thánh Lướt Sóng Tin Tức",
            "tagline": "Phản xạ cực nhạy bén theo từng bản tin vĩ mô và lọc nhiễu tin đồn!",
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
            "advice": "Bạn có tố chất của một nhà quản lý quỹ chuyên nghiệp — hãy thử thách bạn bè bằng Mã Trận Đấu!"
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

# --- COMPONENT 1: NỀN ĐÔ THỊ CYBERPUNK 3D BIẾN HÌNH THEO KHẨU VỊ RỦI RO ---
def render_fullscreen_cyberpunk_city(mood_state="neutral", growth_ratio=1.0, risk_appetite="balanced"):
    inject_cosmic_bg()
    sound_enabled = st.session_state.get("sound_on", True)  # đổi "sound_on" đúng tên biến của nút Tiếng: Bật
    sync_game_audio(enabled=sound_enabled, mood=st.session_state.get("world_mood", "neutral"), volume=0.40)
    return  # Tắt nền Cyberpunk 3D cũ để hiện nền hành tinh fin_bg.py
    payload = json.dumps({
        "mood": mood_state,
        "growth": max(0.7, min(2.2, float(growth_ratio))),
        "risk": risk_appetite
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
        const isMobile = window.innerWidth < 680;
        const isBear = (DATA.mood === "bear" || DATA.mood === "lose");
        const isBull = (DATA.mood === "bull" || DATA.mood === "win");
        const isSafeRisk = (DATA.risk === "safe");
        const isHighRisk = (DATA.risk === "risky");

        const canvas = document.getElementById("bg-canvas");
        const scene = new THREE.Scene();

        let skyHex = 0x060b19;
        if (isBear) skyHex = 0x16060b;
        else if (isBull) skyHex = 0x06161d;
        else if (isSafeRisk) skyHex = 0x120e06;
        else if (isHighRisk) skyHex = 0x11061c;

        scene.background = new THREE.Color(skyHex);
        scene.fog = new THREE.FogExp2(skyHex, isHighRisk ? 0.015 : 0.018);

        const camera = new THREE.PerspectiveCamera(isMobile ? 60 : 52, window.innerWidth / window.innerHeight, 0.1, 180);
        camera.position.set(0, 11, 28);
        camera.lookAt(0, 6, -15);

        const renderer = new THREE.WebGLRenderer({ canvas, antialias: !isMobile });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, isMobile ? 1.5 : 2));

        const ambient = new THREE.AmbientLight(0xffffff, 0.45);
        scene.add(ambient);

        const c1 = isBear ? 0xf43f5e : (isSafeRisk ? 0xfbbf24 : (isHighRisk ? 0xd946ef : 0x00f5d4));
        const c2 = isBull ? 0xfbbf24 : (isSafeRisk ? 0xf59e0b : (isHighRisk ? 0x00f5d4 : 0xd946ef));

        const neonCyan = new THREE.PointLight(c1, isHighRisk ? 3.1 : 2.5, 95);
        neonCyan.position.set(-14, 18, 10);
        scene.add(neonCyan);

        const neonMagenta = new THREE.PointLight(c2, isHighRisk ? 3.0 : 2.4, 95);
        neonMagenta.position.set(16, 20, -10);
        scene.add(neonMagenta);

        const gridMain = isBear ? 0xe11d48 : (isSafeRisk ? 0xd97706 : (isHighRisk ? 0xc026d3 : 0x0284c7));
        const gridHelper = new THREE.GridHelper(140, isMobile ? 45 : 70, gridMain, 0x111c33);
        scene.add(gridHelper);

        const roadGeo = new THREE.PlaneGeometry(10, 140);
        const roadMat = new THREE.MeshBasicMaterial({
            color: isBear ? 0x2a0811 : (isSafeRisk ? 0x1f1608 : 0x091326),
            side: THREE.DoubleSide
        });
        const road = new THREE.Mesh(roadGeo, roadMat);
        road.rotation.x = -Math.PI / 2;
        road.position.y = 0.02;
        scene.add(road);

        const cityGroup = new THREE.Group();
        scene.add(cityGroup);

        let palette = [0x38bdf8, 0xa855f7, 0x00f5d4, 0xf43f5e];
        if (isBear) palette = [0xf43f5e, 0xfb923c, 0x991b1b];
        else if (isSafeRisk) palette = [0xfbbf24, 0xf59e0b, 0xfde047, 0x34d399];
        else if (isHighRisk) palette = [0xe879f9, 0x00f5d4, 0xf43f5e, 0x38bdf8];
        else if (isBull) palette = [0xfbbf24, 0x34d399, 0x38bdf8];

        const buildingTotal = isMobile ? 40 : 64;
        for (let i = 0; i < buildingTotal; i++) {
            const side = (i % 2 === 0) ? -1 : 1;
            const laneOffset = 8.5 + (i % 4) * 5.2 + Math.random() * 2.2;
            const bx = side * laneOffset;
            const bz = 22 - Math.floor(i / 2) * 4.5;

            const bw = (isSafeRisk ? 2.6 : 2.1) + (i % 3) * 0.85;
            const bd = (isSafeRisk ? 2.6 : 2.1) + ((i + 1) % 3) * 0.85;
            const bh = (5 + ((i * 13) % 16)) * DATA.growth;

            const bGeo = new THREE.BoxGeometry(bw, bh, bd);
            const bMat = new THREE.MeshStandardMaterial({
                color: isSafeRisk ? 0x141008 : 0x090f1e,
                roughness: 0.35,
                metalness: 0.78
            });
            const building = new THREE.Mesh(bGeo, bMat);
            building.position.set(bx, bh / 2, bz);

            const accentColor = palette[i % palette.length];
            const edges = new THREE.EdgesGeometry(bGeo);
            const lineMat = new THREE.LineBasicMaterial({
                color: accentColor,
                transparent: true,
                opacity: isHighRisk ? 0.85 : 0.65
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
        const flyerCount = isHighRisk ? (isMobile ? 16 : 28) : (isSafeRisk ? 6 : (isMobile ? 10 : 16));
        const flyerSpeedMult = isHighRisk ? 2.1 : (isSafeRisk ? 0.55 : 1.0);

        for (let i = 0; i < flyerCount; i++) {
            const fGeo = isHighRisk ? new THREE.BoxGeometry(0.45, 0.22, 3.6) : new THREE.BoxGeometry(0.35, 0.16, 2.4);
            const fColor = palette[i % palette.length];
            const fMat = new THREE.MeshBasicMaterial({ color: fColor });
            const flyer = new THREE.Mesh(fGeo, fMat);

            const dir = (i % 2 === 0) ? 1 : -1;
            flyer.position.set(
                (Math.random() - 0.5) * 28,
                3 + Math.random() * 16,
                (Math.random() - 0.5) * 90
            );
            flyers.push({ mesh: flyer, speed: (0.28 + Math.random() * 0.35) * flyerSpeedMult * dir });
            scene.add(flyer);
        }

        const partCount = isMobile ? 160 : 320;
        const partGeo = new THREE.BufferGeometry();
        const pos = new Float32Array(partCount * 3);
        for (let i = 0; i < partCount * 3; i += 3) {
            pos[i] = (Math.random() - 0.5) * 60;
            pos[i + 1] = Math.random() * 28;
            pos[i + 2] = (Math.random() - 0.5) * 75;
        }
        partGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
        const partMat = new THREE.PointsMaterial({
            color: isBear ? 0xf87171 : (isSafeRisk ? 0xfbbf24 : (isHighRisk ? 0xe879f9 : 0x38bdf8)),
            size: isHighRisk ? 0.28 : 0.20,
            transparent: true,
            opacity: 0.85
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
            clock += isHighRisk ? 0.022 : 0.01;

            if (isHighRisk) {
                neonCyan.intensity = 2.6 + Math.sin(clock * 4) * 0.9;
                neonMagenta.intensity = 2.6 + Math.cos(clock * 4) * 0.9;
            }

            const camTargetX = targetMouseX * 4.2 + Math.sin(clock * 0.6) * (isHighRisk ? 1.8 : 1.1);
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
            const pSpeed = isHighRisk ? 0.11 : (isSafeRisk ? 0.025 : 0.05);
            for (let i = 1; i < arr.length; i += 3) {
                if (isBear) {
                    arr[i] -= 0.14;
                    if (arr[i] < 0) arr[i] = 28;
                } else {
                    arr[i] += pSpeed;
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

# --- COMPONENT 2: MÈO FIN "BIẾT THỞ" + TRANG BỊ PHỤ KIỆN + TIẾNG KÊU MEOW ---
def render_interactive_meo_fin(
    npc_mood,
    player_name,
    message_html,
    equipped_items=None,
    sound_enabled=True,
    dialogue_id="dlg_0",
    lottie_sources=None,
    rive_src=None,
    rive_state_machine="CatState",
    rive_mood_input="mood",
):
    sprites = load_all_npc_sprites()
    safe_name = html.escape(str(player_name)) if player_name else "Bạn"
    equipped_items = equipped_items or []

    mood_reactions = {
        "npc_hi": f"Chào <span class='hl-orange'>{safe_name}</span>! Mèo Fin đã sẵn sàng cùng bạn chinh phục phố tài chính!",
        "npc_cheer": f"Cố lên <span class='hl-orange'>{safe_name}</span> ơi!! Tin vào chiến lược của mình, cú bứt phá đang ở ngay phía trước!",
        "npc_sad": f"Huhu đừng buồn nha <span class='hl-orange'>{safe_name}</span>... Thị trường có lúc thăng trầm, vòng sau tụi mình làm lại!",
        "npc_rich": f"Đỉnh nóc kịch trần luôn <span class='hl-orange'>{safe_name}</span>! Phong thái của một bậc thầy đầu tư đích thực!"
    }
    if lottie_sources is None:
        lottie_sources = {
            "npc_hi": "assets/cat_hi.json",
        }
    base_dir = Path(__file__).resolve().parent
    lottie_map = {}
    if isinstance(lottie_sources, dict):
        for k, src in lottie_sources.items():
            if not src:
                continue
            s = str(src).strip()
            if s.startswith(("http://", "https://")):
                lottie_map[k] = {"url": s}
            else:
                p = Path(s)
                if not p.is_absolute():
                    p = base_dir / p
                if p.is_file():
                    try:
                        lottie_map[k] = {"data": json.loads(p.read_text(encoding="utf-8-sig"))}
                    except Exception as e:
                        st.warning(f"Lỗi đọc Lottie ({p}): {e}")
                else:
                    st.warning(f"Không tìm thấy file Lottie: {p}")

    # Tạm để soi lỗi (chạy xong nhớ xóa dòng này)
    st.caption(f"DEBUG Lottie | sources={lottie_sources} | loaded={list(lottie_map.keys())}")

    rive_payload = None
    if rive_src:
        rs = str(rive_src).strip()
        if rs.startswith(("http://", "https://")):
            rive_payload = {"url": rs, "sm": rive_state_machine, "input": rive_mood_input}
        else:
            p = Path(rs)
            if p.is_file():
                try:
                    rive_payload = {
                        "b64": base64.b64encode(p.read_bytes()).decode("ascii"),
                        "sm": rive_state_machine,
                        "input": rive_mood_input,
                    }
                except Exception:
                    pass

    valid_moods = {"npc_hi", "npc_cheer", "npc_sad", "npc_rich"}
    resolved_mood = npc_mood if (npc_mood in sprites or npc_mood in valid_moods) else "npc_hi"

    payload = json.dumps(
        {
            "mood": resolved_mood,
            "sprites": sprites,
            "equipped": equipped_items,
            "msg": message_html,
            "moodReactions": mood_reactions,
            "soundEnabled": bool(sound_enabled),
            "id": dialogue_id,
            "lottie": lottie_map,
            "rive": rive_payload,
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    template = """
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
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
            min-height: 236px;
            max-width: 1180px;
            margin: 0 auto;
            padding-bottom: 10px;
        }
        #cat-actor {
            position: absolute;
            left: 16px;
            top: 8px;
            width: 152px;
            height: 170px;
            cursor: grab;
            z-index: 10;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: flex-end;
            touch-action: none;
        }
        #cat-actor:active { cursor: grabbing; }

        @keyframes auraPulse {
            0%, 100% { transform: scale(0.95); opacity: 0.72; }
            50% { transform: scale(1.08); opacity: 1; }
        }
        .cat-aura {
            position: absolute;
            bottom: 14px;
            width: 134px;
            height: 134px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(56,189,248,0.42) 0%, rgba(168,85,247,0.12) 55%, rgba(15,23,42,0) 75%);
            pointer-events: none;
            animation: auraPulse 2.6s ease-in-out infinite;
        }

        @keyframes catBreathing {
            0%, 100% { transform: translateY(0px) scaleX(1) scaleY(1) rotate(0deg); }
            50%      { transform: translateY(-4px) scaleX(1.022) scaleY(0.985) rotate(1.1deg); }
        }
        #cat-visual-rig {
            position: relative;
            width: 146px;
            height: 148px;
            display: flex;
            align-items: center;
            justify-content: center;
            pointer-events: none;
            transform-origin: bottom center;
            animation: catBreathing 2.6s ease-in-out infinite;
        }
        .cat-img {
            width: 144px;
            height: 144px;
            object-fit: contain;
            filter: drop-shadow(0 8px 14px rgba(0,0,0,0.5));
            position: relative;
            z-index: 2;
        }
        .cat-fallback {
            font-size: 84px;
            position: relative;
            z-index: 2;
        }
        #cat-sprite {
            position: relative;
            width: 144px;
            height: 144px;
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 2;
        }
        .cat-lottie-box,
        .cat-rive-canvas {
            width: 144px;
            height: 144px;
            display: block;
            filter: drop-shadow(0 8px 14px rgba(0,0,0,0.5));
        }
        .acc-layer {
            position: absolute;
            pointer-events: none;
            filter: drop-shadow(0 4px 6px rgba(0,0,0,0.55));
        }
        .acc-head { top: -12px; left: 50%; transform: translateX(-50%); z-index: 5; }
        .acc-eyes { top: 44px; left: 50%; transform: translateX(-50%); z-index: 4; }
        .acc-hand { bottom: 22px; right: 4px; z-index: 5; }
        .acc-back { bottom: 18px; left: 50%; transform: translateX(-50%); z-index: 1; }
        .cat-shadow {
            width: 82px;
            height: 13px;
            background: rgba(0, 0, 0, 0.55);
            border-radius: 50%;
            margin-top: -8px;
            filter: blur(2px);
            pointer-events: none;
        }
        .cat-controls {
            position: absolute;
            left: 12px;
            top: 184px;
            z-index: 12;
            display: flex;
            gap: 6px;
            flex-wrap: wrap;
        }
        .mini-btn {
            background: linear-gradient(180deg, rgba(14, 116, 144, 0.85) 0%, rgba(15, 23, 42, 0.96) 100%);
            border: 1.5px solid #38BDF8;
            color: #F0F9FF;
            font-family: 'Nunito', sans-serif;
            font-size: 11.5px;
            font-weight: 800;
            padding: 5px 11px;
            border-radius: 999px;
            cursor: pointer;
            box-shadow: 0 3px 0 #0369A1, 0 4px 12px rgba(56, 189, 248, 0.25);
            transition: transform 0.14s ease, box-shadow 0.14s ease, background 0.14s ease, border-color 0.14s ease;
        }
        .mini-btn:hover {
            background: linear-gradient(180deg, #0284C7 0%, #1E293B 100%);
            border-color: #7DD3FC;
            color: #FFFFFF;
            transform: translateY(-1.5px);
            box-shadow: 0 4px 0 #0284C7, 0 0 14px rgba(56, 189, 248, 0.55);
        }
        .mini-btn:active {
            transform: translateY(2px);
            box-shadow: 0 1px 0 #0369A1;
        }
        .mini-btn.active {
            background: linear-gradient(180deg, #FBBF24 0%, #D97706 100%);
            border-color: #FDE68A;
            color: #FFFFFF;
            box-shadow: 0 3px 0 #92400E, 0 0 14px rgba(245, 158, 11, 0.55);
        }
        #bubble-wrap {
            position: relative;
            margin-top: 22px;
            margin-left: 184px;
            margin-right: 10px;
            cursor: pointer;
            z-index: 5;
            transition: margin 0.35s ease;
        }
        .name-pill {
            position: absolute;
            top: -15px;
            left: 24px;
            background: linear-gradient(90deg, #92400E 0%, #B45309 100%);
            color: #FEF3C7;
            font-size: 13px;
            font-weight: 900;
            padding: 4px 16px;
            border-radius: 999px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.35);
            z-index: 2;
            border: 2px solid #FBBF24;
        }
        .speech-box {
            background: #FFFBEB;
            color: #451A03;
            border-radius: 26px;
            padding: 20px 24px 24px 24px;
            min-height: 118px;
            display: flex;
            align-items: center;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.45), inset 0 -4px 0 #FDE68A;
            border: 3px solid #FDE68A;
            position: relative;
        }
        .speech-text {
            font-size: 16.5px;
            font-weight: 800;
            line-height: 1.48;
            color: #451A03;
            word-break: break-word;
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
            border-left: 10px solid transparent;
            border-right: 10px solid transparent;
            border-top: 12px solid #F59E0B;
        }
        .skip-hint {
            position: absolute;
            right: 20px;
            bottom: 6px;
            font-size: 10.5px;
            color: #B45309;
            opacity: 0.78;
            font-weight: 700;
        }
        .emote-pop {
            position: absolute;
            font-size: 22px;
            pointer-events: none;
            z-index: 20;
        }

        @media (max-width: 640px) {
            .playground {
                display: flex;
                flex-direction: column;
                align-items: center;
                min-height: auto;
                padding: 4px 2px 12px 2px;
            }
            #cat-actor {
                position: relative;
                left: auto !important;
                top: auto !important;
                width: 118px;
                height: 124px;
                margin: 0 auto;
            }
            .cat-aura { width: 104px; height: 104px; bottom: 8px; }
            #cat-visual-rig { width: 112px; height: 114px; }
            .cat-img { width: 110px; height: 110px; }
            #cat-sprite, .cat-lottie-box, .cat-rive-canvas { width: 110px; height: 110px; }
            .cat-fallback { font-size: 66px; }
            .acc-head { top: -10px; transform: translateX(-50%) scale(0.8); }
            .acc-eyes { top: 33px; transform: translateX(-50%) scale(0.8); }
            .acc-hand { bottom: 16px; right: 2px; transform: scale(0.8); }
            .acc-back { bottom: 12px; left: 50%; transform: translateX(-50%) scale(0.8); }
            .cat-shadow { width: 64px; height: 10px; margin-top: -6px; }
            .cat-controls {
                position: relative;
                left: auto;
                top: auto;
                justify-content: center;
                margin: 6px 0 18px 0;
                gap: 5px;
                width: 100%;
            }
            .mini-btn { font-size: 11px; padding: 5px 9px; }
            #bubble-wrap { margin: 0 !important; width: 100%; }
            .name-pill {
                left: 50%;
                transform: translateX(-50%);
                font-size: 12.5px;
                padding: 3px 16px;
                white-space: nowrap;
            }
            .speech-box { border-radius: 22px; padding: 18px 16px 24px 16px; min-height: 92px; }
            .speech-text { font-size: 15px; line-height: 1.45; text-align: center; width: 100%; }
            .skip-hint { right: 14px; bottom: 5px; font-size: 10px; }
        }
    </style>
    </head>
    <body>
        <div class="playground" id="stage">
            <div id="cat-actor" title="Kéo thả Mèo Fin hoặc chạm để đổi biểu cảm!">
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

            <div id="bubble-wrap" title="Chạm vào khung để hiện nhanh toàn bộ chữ">
                <div class="name-pill" id="speaker-badge">🐾 Mèo Fin</div>
                <div class="speech-box">
                    <div class="speech-text" id="speech-txt"></div>
                    <div class="skip-hint">Chạm để hiện nhanh ▸</div>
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

            function playMeowSound(moodKey) {
                if (!DATA.soundEnabled) return;
                try {
                    const host = window.parent || window;
                    const AC = host.AudioContext || host.webkitAudioContext || window.AudioContext || window.webkitAudioContext;
                    if (!AC) return;
                    if (!host.__finAudioCtx) host.__finAudioCtx = new AC();
                    const ctx = host.__finAudioCtx;
                    if (ctx.state === "suspended") ctx.resume().catch(() => {});

                    const now = ctx.currentTime;
                    const osc = ctx.createOscillator();
                    const gain = ctx.createGain();
                    osc.type = "triangle";

                    if (moodKey === "npc_sad") {
                        osc.frequency.setValueAtTime(520, now);
                        osc.frequency.exponentialRampToValueAtTime(340, now + 0.28);
                    } else if (moodKey === "npc_cheer" || moodKey === "npc_rich") {
                        osc.frequency.setValueAtTime(560, now);
                        osc.frequency.exponentialRampToValueAtTime(860, now + 0.11);
                        osc.frequency.exponentialRampToValueAtTime(640, now + 0.24);
                    } else {
                        osc.frequency.setValueAtTime(540, now);
                        osc.frequency.exponentialRampToValueAtTime(760, now + 0.10);
                        osc.frequency.exponentialRampToValueAtTime(490, now + 0.24);
                    }

                    gain.gain.setValueAtTime(0.0001, now);
                    gain.gain.linearRampToValueAtTime(0.08, now + 0.025);
                    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.27);

                    osc.connect(gain);
                    gain.connect(ctx.destination);
                    osc.start(now);
                    osc.stop(now + 0.29);
                } catch (e) {}
            }

            function isMobileView() {
                return window.innerWidth <= 640;
            }

            function syncFrameHeight() {
                try {
                    if (window.frameElement) {
                        const h = Math.max(stage.scrollHeight + 8, isMobileView() ? 275 : 238);
                        window.frameElement.style.height = h + "px";
                    }
                } catch (e) {}
            }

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

                if (items.includes("founder_aura")) {
                    backSlot.innerHTML = `
                        <svg width="136" height="122" viewBox="0 0 136 122">
                            <circle cx="68" cy="62" r="54" fill="none" stroke="#FBBF24" stroke-width="3" stroke-dasharray="10 6"/>
                            <circle cx="68" cy="62" r="44" fill="none" stroke="#38BDF8" stroke-width="2" stroke-dasharray="6 6"/>
                            <polygon points="12,58 34,40 34,76" fill="#F59E0B" opacity="0.85"/>
                            <polygon points="124,58 102,40 102,76" fill="#F59E0B" opacity="0.85"/>
                        </svg>`;
                } else if (items.includes("jetpack")) {
                    backSlot.innerHTML = `
                        <svg width="96" height="64" viewBox="0 0 96 64">
                            <rect x="8" y="8" width="18" height="34" rx="7" fill="#334155" stroke="#38BDF8" stroke-width="2"/>
                            <polygon points="10,42 17,58 24,42" fill="#F97316"/>
                            <polygon points="13,42 17,52 21,42" fill="#FDE047"/>
                        </svg>`;
                }
            }

            renderAccessories(DATA.equipped);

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

           const MOOD_TO_INDEX = { npc_hi: 0, npc_cheer: 1, npc_sad: 2, npc_rich: 3 };
            const EMOJI_MAP = { npc_hi: "🐱", npc_cheer: "🦁", npc_sad: "😿", npc_rich: "😎" };
            const LOTTIE_CDN = "https://cdnjs.cloudflare.com/ajax/libs/lottie-web/5.12.2/lottie.min.js";
            const RIVE_CDN = "https://unpkg.com/@rive-app/canvas@2";

            const scriptPromises = {};
            function loadScriptOnce(url) {
                if (scriptPromises[url]) return scriptPromises[url];
                scriptPromises[url] = new Promise((resolve, reject) => {
                    const s = document.createElement("script");
                    s.src = url;
                    s.async = true;
                    s.onload = () => resolve();
                    s.onerror = () => reject(new Error("Load failed: " + url));
                    document.head.appendChild(s);
                });
                return scriptPromises[url];
            }

            let activeLottie = null;
            let activeRive = null;
            let riveMoodInputObj = null;
            let riveReady = false;
            let riveFailed = false;
            let spriteReqId = 0;

            function destroyLottie() {
                if (activeLottie) {
                    try { activeLottie.destroy(); } catch (e) {}
                    activeLottie = null;
                }
            }

            function renderPngFallback(moodKey, reqId) {
                destroyLottie();
                const rawSrc = DATA.sprites[moodKey] || DATA.sprites["npc_hi"] || "";
                if (!rawSrc) {
                    spriteBox.innerHTML = `<div class="cat-fallback">${EMOJI_MAP[moodKey] || "🐱"}</div>`;
                    syncFrameHeight();
                    return;
                }
                removeOuterWhiteBg(rawSrc, (cleanSrc) => {
                    if (reqId !== spriteReqId) return;
                    spriteBox.innerHTML = `<img src="${cleanSrc}" class="cat-img" draggable="false" alt="Mèo Fin"/>`;
                    syncFrameHeight();
                });
            }

            function applyRiveMood(moodKey) {
                if (!riveReady || !riveMoodInputObj) return;
                try {
                    const isTrigger =
                        window.rive &&
                        window.rive.StateMachineInputType &&
                        riveMoodInputObj.type === window.rive.StateMachineInputType.Trigger;
                    if (isTrigger && typeof riveMoodInputObj.fire === "function") {
                        riveMoodInputObj.fire();
                    } else {
                        riveMoodInputObj.value = MOOD_TO_INDEX[moodKey] ?? 0;
                    }
                } catch (e) {}
            }

            function mountRive(moodKey, reqId) {
                const cfg = DATA.rive;
                if (!cfg || riveFailed) return false;

                if (activeRive && riveReady) {
                    applyRiveMood(moodKey);
                    return true;
                }

                destroyLottie();
                spriteBox.innerHTML = `<canvas class="cat-rive-canvas" id="cat-rive-canvas" width="288" height="288"></canvas>`;
                const canvas = document.getElementById("cat-rive-canvas");
                syncFrameHeight();

                loadScriptOnce(RIVE_CDN).then(() => {
                    if (reqId !== spriteReqId || !window.rive) return;
                    const smName = cfg.sm || "CatState";
                    const opts = {
                        canvas,
                        stateMachines: smName,
                        autoplay: true,
                        onLoad: () => {
                            try {
                                if (!activeRive) return;
                                activeRive.resizeDrawingSurfaceToCanvas();
                                const inputs = activeRive.stateMachineInputs(smName) || [];
                                riveMoodInputObj = inputs.find(i => i.name === (cfg.input || "mood")) || null;
                                riveReady = true;
                                applyRiveMood(currentMood);
                            } catch (e) {
                                riveFailed = true;
                                renderPngFallback(currentMood, spriteReqId);
                            }
                        },
                        onLoadError: () => {
                            riveFailed = true;
                            activeRive = null;
                            renderPngFallback(currentMood, spriteReqId);
                        }
                    };
                    if (window.rive.Fit) opts.fit = window.rive.Fit.Contain;
                    if (window.rive.Alignment) opts.alignment = window.rive.Alignment.Center;

                    if (cfg.b64) {
                        const bin = atob(cfg.b64);
                        const bytes = new Uint8Array(bin.length);
                        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
                        opts.buffer = bytes.buffer;
                    } else if (cfg.url) {
                        opts.src = cfg.url;
                    } else {
                        throw new Error("Missing Rive source");
                    }
                    activeRive = new window.rive.Rive(opts);
                }).catch(() => {
                    riveFailed = true;
                    activeRive = null;
                    if (reqId === spriteReqId) renderPngFallback(moodKey, reqId);
                });
                return true;
            }

            function mountLottie(moodKey, reqId) {
                const lMap = DATA.lottie || {};
                const cfg = lMap[moodKey] || lMap["npc_hi"];
                if (!cfg) return false;

                loadScriptOnce(LOTTIE_CDN).then(() => {
                    if (reqId !== spriteReqId || !window.lottie) return;
                    destroyLottie();
                    spriteBox.innerHTML = `<div class="cat-lottie-box" id="cat-lottie-el"></div>`;
                    const box = document.getElementById("cat-lottie-el");
                    const opts = {
                        container: box,
                        renderer: "svg",
                        loop: true,
                        autoplay: true
                    };
                    if (cfg.data) opts.animationData = cfg.data;
                    else if (cfg.url) opts.path = cfg.url;
                    else throw new Error("Missing Lottie source");

                    activeLottie = window.lottie.loadAnimation(opts);
                    activeLottie.addEventListener("data_failed", () => {
                        if (reqId === spriteReqId) renderPngFallback(moodKey, reqId);
                    });
                    syncFrameHeight();
                }).catch(() => {
                    if (reqId === spriteReqId) renderPngFallback(moodKey, reqId);
                });
                return true;
            }

            let currentMood = DATA.mood;
            function setCatSprite(moodKey) {
                currentMood = moodKey;
                const reqId = ++spriteReqId;
                moodBtns.forEach(b => b.classList.toggle("active", b.dataset.mood === moodKey));

                if (DATA.rive && !riveFailed && mountRive(moodKey, reqId)) return;
                if (DATA.lottie && mountLottie(moodKey, reqId)) return;
                renderPngFallback(moodKey, reqId);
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
                syncFrameHeight();

                activeTimer = setInterval(() => {
                    if (idx >= tokens.length) {
                        clearInterval(activeTimer);
                        isTyping = false;
                        syncFrameHeight();
                        return;
                    }
                    out += tokens[idx++];
                    while (idx < tokens.length && tokens[idx].startsWith("<")) {
                        out += tokens[idx++];
                    }
                    target.innerHTML = out;
                    if (idx % 8 === 0) syncFrameHeight();
                }, 16);
            }

            playTypewriter(DATA.msg);

            bubble.addEventListener("click", () => {
                if (isTyping) {
                    clearInterval(activeTimer);
                    target.innerHTML = currentFullHtml;
                    isTyping = false;
                    syncFrameHeight();
                }
            });

            if (window.gsap) {
                gsap.from("#bubble-wrap", { scale: 0.95, opacity: 0, duration: 0.35, ease: "back.out(1.6)" });
                gsap.to("#tri-node", { y: 4, duration: 0.55, repeat: -1, yoyo: true, ease: "sine.inOut" });
            }

            function updateBubbleSide(catX) {
                if (isMobileView()) {
                    bubble.style.marginLeft = "0px";
                    bubble.style.marginRight = "0px";
                    return;
                }
                const stageW = stage.clientWidth;
                if (catX > stageW * 0.46) {
                    bubble.style.marginLeft = "10px";
                    bubble.style.marginRight = "184px";
                } else {
                    bubble.style.marginLeft = "184px";
                    bubble.style.marginRight = "10px";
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
                    el.style.left = (x + 42 + (Math.random() - 0.5) * 45) + "px";
                    el.style.top = (y + 15) + "px";
                    stage.appendChild(el);
                    if (window.gsap) {
                        gsap.to(el, {
                            y: -48 - Math.random() * 20,
                            x: (Math.random() - 0.5) * 50,
                            opacity: 0,
                            scale: 1.3,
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
                playMeowSound(moodKey);
                spawnEmotes(cat.offsetLeft, cat.offsetTop, moodKey);
                if (window.gsap) {
                    if (moodKey === "npc_cheer" || moodKey === "npc_rich") {
                        gsap.fromTo("#cat-visual-rig",
                            { scale: 1 },
                            { y: -18, scale: 1.08, duration: 0.45, ease: "back.out(2)", clearProps: "scale,y" }
                        );
                    } else if (moodKey === "npc_sad") {
                        gsap.fromTo("#cat-visual-rig",
                            { x: -6 },
                            { x: 0, duration: 0.4, ease: "elastic.out(1, 0.3)" }
                        );
                    } else {
                        gsap.fromTo("#cat-visual-rig",
                            { rotation: -8 },
                            { rotation: 0, duration: 0.45, ease: "elastic.out(1, 0.4)", clearProps: "rotation" }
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
            let startX = 0, startY = 0, origLeft = 16, origTop = 8;
            let patrolActive = false;
            let patrolTimer = null;
            let patrolDir = 1;

            function stopPatrol() {
                patrolActive = false;
                btnPatrol.classList.remove("active");
                btnPatrol.textContent = "🚶 Đi dạo";
                if (patrolTimer) clearInterval(patrolTimer);
                if (isMobileView() && window.gsap) {
                    gsap.to("#cat-visual-rig", { x: 0, duration: 0.25 });
                }
            }

            function startPatrol() {
                patrolActive = true;
                btnPatrol.classList.add("active");
                btnPatrol.textContent = "🧍 Dừng";
                playMeowSound("npc_hi");
                let stepToggle = false;
                let mobileOffset = 0;

                patrolTimer = setInterval(() => {
                    if (isDragging) return;
                    stepToggle = !stepToggle;

                    if (isMobileView()) {
                        const maxSlide = Math.max(40, (stage.clientWidth / 2) - 65);
                        mobileOffset += patrolDir * 14;
                        if (mobileOffset >= maxSlide) {
                            mobileOffset = maxSlide;
                            patrolDir = -1;
                            rig.style.transform = "scaleX(-1)";
                        } else if (mobileOffset <= -maxSlide) {
                            mobileOffset = -maxSlide;
                            patrolDir = 1;
                            rig.style.scale = "1 1";
                        }
                        if (window.gsap) {
                            gsap.to("#cat-visual-rig", {
                                x: mobileOffset,
                                y: stepToggle ? -6 : 0,
                                duration: 0.26,
                                ease: "power1.out"
                            });
                        }
                        return;
                    }

                    const maxX = Math.max(20, stage.clientWidth - cat.offsetWidth - 16);
                    let nextX = cat.offsetLeft + patrolDir * 16;
                    if (nextX >= maxX) {
                        nextX = maxX;
                        patrolDir = -1;
                        rig.style.scale = "-1 1";
                    } else if (nextX <= 16) {
                        nextX = 16;
                        patrolDir = 1;
                        rig.style.transform = "scaleX(1)";
                    }
                    if (window.gsap) {
                        gsap.to(cat, {
                            left: nextX,
                            top: stepToggle ? 4 : 12,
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

                if (dx > 2) rig.style.transform = "scaleX(1)";
                if (dx < -2) rig.style.transform = "scaleX(-1)";

                if (isMobileView()) {
                    const maxSlide = Math.max(40, (stage.clientWidth / 2) - 60);
                    const clampedX = Math.max(-maxSlide, Math.min(maxSlide, dx));
                    rig.style.marginLeft = clampedX + "px";
                    return;
                }

                const maxX = Math.max(10, stage.clientWidth - cat.offsetWidth - 10);
                const maxY = Math.max(4, 155 - cat.offsetHeight);
                const newLeft = Math.max(10, Math.min(maxX, origLeft + dx));
                const newTop = Math.max(2, Math.min(maxY, origTop + dy));

                cat.style.left = newLeft + "px";
                cat.style.top = newTop + "px";
                updateBubbleSide(newLeft);
            }

            function onPointerUp() {
                if (!isDragging) return;
                isDragging = false;
                if (isMobileView()) {
                    rig.style.marginLeft = "0px";
                }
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

           let lastTouchAt = 0;

            cat.addEventListener("mousedown", (e) => {
                if (Date.now() - lastTouchAt < 500) return;
                e.preventDefault();
                onPointerDown(e.clientX, e.clientY);
            });
            window.addEventListener("mousemove", (e) => onPointerMove(e.clientX, e.clientY));
            window.addEventListener("mouseup", () => {
                if (Date.now() - lastTouchAt < 500) return;
                onPointerUp();
            });

            cat.addEventListener("touchstart", (e) => {
                if (!e.touches.length) return;
                lastTouchAt = Date.now();
                const t = e.touches[0];
                onPointerDown(t.clientX, t.clientY);
            }, { passive: true });
            window.addEventListener("touchmove", (e) => {
                if (!isDragging || !e.touches.length) return;
                const t = e.touches[0];
                onPointerMove(t.clientX, t.clientY);
            }, { passive: true });
            window.addEventListener("touchend", () => {
                lastTouchAt = Date.now();
                onPointerUp();
            });

            window.addEventListener("resize", () => {
                updateBubbleSide(cat.offsetLeft);
                syncFrameHeight();
                if (typeof activeRive !== "undefined" && activeRive) {
                    try { activeRive.resizeDrawingSurfaceToCanvas(); } catch (e) {}
                }
            });
            setTimeout(syncFrameHeight, 120);
        </script>
    </body>
    </html>
    """
    html_code = template.replace("__PAYLOAD__", payload)
    components.html(html_code, height=290)

# --- COMPONENT 3: THẺ THÀNH TÍCH 3D ÁNH KIM NGHIÊNG THEO CHUỘT / CHẠM ---
def render_holo_3d_card(player_name, vip_title, earned_title, archetype_title, diff_name, seed_code, final_cap, roi_pct, earned_fc, is_victory, npc_mood, equipped_items):
    sprites = load_all_npc_sprites()
    cat_src = sprites.get(npc_mood) or sprites.get("npc_hi") or ""
    tier_color = "#FBBF24" if is_victory else "#FB7185"
    tier_label = "MYTHIC // CHỨNG NHẬN CƯ DÂN" if is_victory else "SURVIVOR // BẢN GHI THỊ TRƯỜNG"
    roi_str = f"{roi_pct:+.1f}%"
    roi_color = "#34D399" if roi_pct >= 0 else "#FB7185"

    acc_badges = []
    for it in SHOP_ACCESSORIES:
        if it["id"] in (equipped_items or []):
            acc_badges.append(it["name"].split(" ")[0])
    acc_str = " ".join(acc_badges) if acc_badges else "🐾"

    avatar_html = (
        f'<img src="{cat_src}" class="cat-pic" alt="Mèo Fin"/>'
        if cat_src else '<div class="cat-emoji">🐱</div>'
    )

    vip_line = f'<div class="vip-chip">🌟 {vip_title}</div>' if vip_title else ""

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=JetBrains+Mono:wght@700;800&family=Nunito:wght@700;900&display=swap" rel="stylesheet">
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; user-select: none; }}
      html, body {{
        background: transparent;
        font-family: 'Nunito', sans-serif;
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 440px;
        overflow: hidden;
      }}
      .scene {{ perspective: 1000px; padding: 12px; width: 100%; display: flex; justify-content: center; }}
      .holo-card {{
        position: relative;
        width: 100%;
        max-width: 365px;
        border-radius: 22px;
        padding: 18px 20px;
        background: linear-gradient(145deg, #0b1228 0%, #19133d 52%, #08192f 100%);
        border: 2px solid {tier_color};
        box-shadow: 0 20px 46px rgba(0, 0, 0, 0.7), 0 0 28px {tier_color}55;
        transform-style: preserve-3d;
        transition: transform 0.12s ease-out;
        overflow: hidden;
        color: #F8FAFC;
        cursor: grab;
      }}
      .holo-foil {{
        position: absolute;
        inset: 0;
        pointer-events: none;
        opacity: 0.42;
        background: radial-gradient(
          circle at var(--mx, 50%) var(--my, 50%),
          rgba(255, 255, 255, 0.8) 0%,
          rgba(56, 189, 248, 0.35) 24%,
          rgba(217, 70, 239, 0.32) 50%,
          transparent 74%
        );
        mix-blend-mode: color-dodge;
      }}
      .top-meta {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-family: 'JetBrains Mono', monospace;
        font-size: 11px;
        color: {tier_color};
        margin-bottom: 10px;
      }}
      .avatar-ring {{
        width: 102px;
        height: 102px;
        margin: 0 auto 8px auto;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(56,189,248,0.28) 0%, rgba(15,23,42,0.9) 74%);
        border: 2px solid {tier_color};
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        box-shadow: 0 0 20px {tier_color}44;
      }}
      .cat-pic {{ width: 88px; height: 88px; object-fit: contain; }}
      .cat-emoji {{ font-size: 56px; }}
      .acc-pill {{
        position: absolute;
        bottom: -6px;
        background: #0F172A;
        border: 1px solid {tier_color};
        border-radius: 999px;
        padding: 1px 8px;
        font-size: 13px;
      }}
      .p-name {{
        text-align: center;
        font-size: 21px;
        font-weight: 900;
        color: #FFFFFF;
      }}
      .vip-chip {{
        text-align: center;
        font-size: 11px;
        font-weight: 900;
        color: #FDE047;
        margin-top: 2px;
      }}
      .title-tag {{
        text-align: center;
        font-family: 'Chakra Petch', sans-serif;
        font-size: 12.5px;
        font-weight: 700;
        letter-spacing: 0.06em;
        color: {tier_color};
        margin: 4px 0 2px 0;
      }}
      .arch-tag {{
        text-align: center;
        font-size: 12.5px;
        font-weight: 800;
        color: #D8B4FE;
        margin-bottom: 12px;
      }}
      .grid-stats {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
        background: rgba(5, 8, 17, 0.62);
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 14px;
        padding: 10px 12px;
        margin-bottom: 12px;
      }}
      .s-lbl {{ font-size: 10px; color: #94A3B8; text-transform: uppercase; font-weight: 800; }}
      .s-val {{ font-family: 'JetBrains Mono', monospace; font-size: 14px; font-weight: 800; margin-top: 2px; }}
      .foot-row {{
        display: flex;
        justify-content: space-between;
        font-family: 'JetBrains Mono', monospace;
        font-size: 10.5px;
        color: #94A3B8;
        border-top: 1px dashed rgba(148, 163, 184, 0.28);
        padding-top: 8px;
      }}
    </style>
    </head>
    <body>
      <div class="scene">
        <div id="holo" class="holo-card">
          <div class="holo-foil"></div>
          <div class="top-meta"><span>FIN-CITY 2077</span><span>{tier_label}</span></div>
          <div class="avatar-ring">
            {avatar_html}
            <div class="acc-pill">{acc_str}</div>
          </div>
          <div class="p-name">{player_name}</div>
          {vip_line}
          <div class="title-tag">{earned_title}</div>
          <div class="arch-tag">{archetype_title}</div>
          <div class="grid-stats">
            <div><div class="s-lbl">Tổng vốn cuối</div><div class="s-val" style="color:#38BDF8;">{fmt_tr(final_cap)}</div></div>
            <div><div class="s-lbl">Tỷ suất ROI</div><div class="s-val" style="color:{roi_color};">{roi_str}</div></div>
            <div><div class="s-lbl">Chế độ</div><div class="s-val" style="font-size:11.5px;">{diff_name.split('•')[0].strip()}</div></div>
            <div><div class="s-lbl">Thưởng trận</div><div class="s-val" style="color:#FDE047;">+{earned_fc} 🪙 FC</div></div>
          </div>
          <div class="foot-row"><span>MÃ: {seed_code}</span><span>Chạm / di chuột để nghiêng</span></div>
        </div>
      </div>
      <script>
        const card = document.getElementById("holo");
        function handleTilt(cx, cy) {{
          const r = card.getBoundingClientRect();
          const px = (cx - r.left) / r.width;
          const py = (cy - r.top) / r.height;
          const rx = (0.5 - py) * 20;
          const ry = (px - 0.5) * 24;
          card.style.transform = `rotateX(${{rx}}deg) rotateY(${{ry}}deg) scale(1.02)`;
          card.style.setProperty("--mx", (px * 100) + "%");
          card.style.setProperty("--my", (py * 100) + "%");
        }}
        card.addEventListener("mousemove", (e) => handleTilt(e.clientX, e.clientY));
        card.addEventListener("touchmove", (e) => {{
          if (e.touches[0]) handleTilt(e.touches[0].clientX, e.touches[0].clientY);
        }}, {{ passive: true }});
        card.addEventListener("mouseleave", () => {{
          card.style.transform = "rotateX(0deg) rotateY(0deg) scale(1)";
        }});
        card.addEventListener("touchend", () => {{
          card.style.transform = "rotateX(0deg) rotateY(0deg) scale(1)";
        }});
      </script>
    </body>
    </html>
    """
    components.html(html, height=455)

# --- DỮ LIỆU CHẾ ĐỘ CHƠI: 3 MỨC CHUẨN + 2 KỊCH BẢN NHẬP VAI ĐỜI THỰC ---
STANDARD_MODES = {
    "easy": {
        "name": "🟢 DỄ • Tập Sự Phố Wall",
        "capital": 100_000_000,
        "rounds": 8,
        "target_profit": 25_000_000,
        "desc": "8 vòng đầu tư • Vốn 100 triệu • Mục tiêu lãi +25 triệu. Thời gian rộng rãi để làm quen quy luật thị trường.",
        "win_title": "🌟 NHÀ ĐẦU TƯ TRIỂN VỌNG",
    },
    "medium": {
        "name": "🟡 TRUNG BÌNH • Chiến Lược Gia",
        "capital": 100_000_000,
        "rounds": 6,
        "target_profit": 40_000_000,
        "desc": "6 vòng đầu tư • Vốn 100 triệu • Mục tiêu lãi +40 triệu. Cần kết hợp danh mục an toàn và tăng trưởng hợp lý.",
        "win_title": "🦁 BẬC THẦY PHÂN BỔ VỐN",
    },
    "hard": {
        "name": "🔴 KHÓ • Cá Mập Tài Chính",
        "capital": 100_000_000,
        "rounds": 5,
        "target_profit": 65_000_000,
        "desc": "5 vòng đầu tư • Vốn 100 triệu • Mục tiêu lãi +65 triệu. Áp lực cực căng, đòi hỏi bắt sóng chính xác.",
        "win_title": "👑 HUYỀN THOẠI PHỐ TÀI CHÍNH",
    }
}

ROLEPLAY_MODES = {
    "student": {
        "name": "🎓 Sinh Viên Khởi Nghiệp",
        "capital": 15_000_000,
        "rounds": 7,
        "target_profit": 12_000_000,
        "desc": "Vốn tích cóp 15 triệu tiền làm thêm • 7 vòng • Mục tiêu lãi +12 triệu (+80% ROI) để mở shop riêng!",
        "win_title": "🚀 THỦ LĨNH STARTUP TRẺ",
    },
    "debt": {
        "name": "💳 Vượt Bão Nợ Nần",
        "capital": 60_000_000,
        "rounds": 6,
        "target_profit": 40_000_000,
        "desc": "Cầm 60 triệu vốn cuối cùng để gồng khoản nợ 40 triệu đáo hạn sau 6 vòng • Mục tiêu lãi +40 triệu để xóa sạch nợ!",
        "win_title": "🛡️ CHIẾN THẦN THOÁT NỢ",
    }
}

ALL_MODES = {**STANDARD_MODES, **ROLEPLAY_MODES}

# --- CẤU HÌNH 5 DANH MỤC ĐẦU TƯ KÈM MÀU NEON RIÊNG ---
ASSETS_CONFIG = [
    {
        "key": "bonds",
        "name": "🏦 Trái phiếu & Tiết kiệm",
        "short_name": "Trái phiếu",
        "color": "#2DD4BF",
        "unit": "điểm",
        "base_price": 102.5,
        "vol_scale": 0.008,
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
        "short_name": "Vàng SJC",
        "color": "#FBBF24",
        "unit": "tr/lượng",
        "base_price": 86.5,
        "vol_scale": 0.022,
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
        "short_name": "VN30",
        "color": "#38BDF8",
        "unit": "điểm",
        "base_price": 1315.0,
        "vol_scale": 0.035,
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
        "short_name": "Tech / AI",
        "color": "#FB7185",
        "unit": "nghìn đ",
        "base_price": 74.0,
        "vol_scale": 0.065,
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
        "short_name": "Crypto",
        "color": "#C084FC",
        "unit": "USDT",
        "base_price": 64800.0,
        "vol_scale": 0.095,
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

# Chu kỳ vĩ mô nối tiếp: mỗi vòng là một mắt xích, không bốc tin độc lập.
MACRO_CYCLE = [
    {
        "phase": "1/5 • BƠM TIỀN",
        "headline": "📰 Ngân hàng Trung ương hạ lãi suất, thanh khoản được bơm vào hệ thống.",
        "hint": "Dòng tiền rẻ thường hỗ trợ VN30, công nghệ và tài sản rủi ro; trái phiếu mới có thể kém hấp dẫn hơn.",
        "forecast": "Lạm phát có độ trễ và có thể nóng lên ở vòng kế tiếp.",
        "prob_shift": {"bonds": -0.02, "gold": 0.02, "stocks": 0.10, "tech": 0.12, "crypto": 0.10},
    },
    {
        "phase": "2/5 • LẠM PHÁT NÓNG",
        "headline": "📰 Lạm phát tăng nhanh do tín dụng và nhu cầu tiêu dùng mở rộng.",
        "hint": "Vàng thường được chú ý như tài sản trú ẩn; biên lợi nhuận của nhóm tăng trưởng có thể chịu sức ép.",
        "forecast": "Ngân hàng Trung ương có khả năng chuyển sang thắt chặt tiền tệ.",
        "prob_shift": {"bonds": -0.03, "gold": 0.13, "stocks": -0.05, "tech": -0.10, "crypto": -0.12},
    },
    {
        "phase": "3/5 • THẮT CHẶT TIỀN TỆ",
        "headline": "📰 Ngân hàng Trung ương tăng lãi suất và hút bớt thanh khoản để kiềm chế CPI.",
        "hint": "Chi phí vốn tăng gây áp lực lên cổ phiếu định giá cao, startup và crypto; trái phiếu có thể dần hấp dẫn hơn.",
        "forecast": "Tăng trưởng kinh tế có nguy cơ suy yếu, thất nghiệp và nợ xấu có thể tăng.",
        "prob_shift": {"bonds": 0.07, "gold": -0.02, "stocks": -0.12, "tech": -0.16, "crypto": -0.18},
    },
    {
        "phase": "4/5 • SUY THOÁI",
        "headline": "📰 Đơn hàng suy giảm, lợi nhuận doanh nghiệp yếu đi và thị trường bước vào suy thoái.",
        "hint": "Ưu tiên thanh khoản và tài sản phòng thủ; nhóm rủi ro có thể biến động giảm mạnh.",
        "forecast": "Khi lạm phát hạ nhiệt, chính sách hỗ trợ và phục hồi có thể xuất hiện.",
        "prob_shift": {"bonds": 0.12, "gold": 0.08, "stocks": -0.15, "tech": -0.18, "crypto": -0.20},
    },
    {
        "phase": "5/5 • PHỤC HỒI",
        "headline": "📰 Lạm phát dịu lại, niềm tin kinh doanh và nhu cầu đầu tư dần phục hồi.",
        "hint": "VN30, công nghệ và tài sản tăng trưởng có thể hồi phục; vẫn cần chọn lọc định giá và dòng tiền.",
        "forecast": "Chu kỳ có thể quay lại giai đoạn nới lỏng/bơm tiền khi điều kiện cho phép.",
        "prob_shift": {"bonds": -0.01, "gold": -0.02, "stocks": 0.12, "tech": 0.14, "crypto": 0.12},
    },
]

# --- RANDOM WORLD EVENTS: SỰ KIỆN THẾ GIỚI TÁC ĐỘNG ĐẾN CẢ TRẬN ---
WORLD_EVENTS = [
    {"id": "ai_breakthrough", "title": "🚀 Đột phá AI toàn cầu", "summary": "Một nền tảng AI mới tạo kỳ vọng tăng năng suất và thu hút dòng vốn công nghệ.", "effects": {"stocks": 0.025, "tech": 0.105, "crypto": 0.045}},
    {"id": "energy_shock", "title": "⛽ Cú sốc năng lượng", "summary": "Giá năng lượng tăng nhanh, làm gia tăng chi phí sản xuất và nhu cầu phòng hộ.", "effects": {"bonds": 0.015, "gold": 0.065, "stocks": -0.045, "tech": -0.035, "crypto": -0.025}},
    {"id": "trade_war", "title": "🌐 Căng thẳng thương mại", "summary": "Rào cản thương mại làm gián đoạn chuỗi cung ứng và khiến dòng tiền tìm nơi trú ẩn.", "effects": {"bonds": 0.025, "gold": 0.055, "stocks": -0.075, "tech": -0.085, "crypto": -0.045}},
    {"id": "cyber_attack", "title": "🕶️ Tấn công mạng diện rộng", "summary": "Một sự cố an ninh tại hạ tầng giao dịch làm niềm tin với tài sản số suy yếu.", "effects": {"gold": 0.025, "stocks": -0.025, "tech": -0.055, "crypto": -0.135}},
    {"id": "liquidity_wave", "title": "💧 Làn sóng thanh khoản mới", "summary": "Thanh khoản tăng giúp dòng vốn tìm đến các nhóm tài sản tăng trưởng.", "effects": {"bonds": -0.015, "stocks": 0.055, "tech": 0.075, "crypto": 0.065}},
    {"id": "bank_stress", "title": "🏦 Căng thẳng hệ thống ngân hàng", "summary": "Lo ngại rủi ro tín dụng lan rộng, nhà đầu tư tăng nhu cầu nắm giữ tài sản phòng thủ.", "effects": {"bonds": 0.035, "gold": 0.055, "stocks": -0.085, "tech": -0.095, "crypto": -0.075}},
]

# --- MARKET MANIPULATION: TÍN HIỆU CÓ THỂ BỊ LÀM NHIỄU ---
MARKET_MANIPULATIONS = [
    {"id": "pump_dump", "title": "🎭 Nghi vấn Pump & Dump", "description": "Một nhóm tài khoản đẩy kỳ vọng tăng giá rồi có dấu hiệu xả hàng ở vùng kháng cự.", "clue": "Khối lượng tăng đột biến nhưng giá liên tục bị từ chối tại vùng kháng cự.", "target_keys": ["stocks", "tech", "crypto"], "impact": -0.105, "signal_bias": 13},
    {"id": "spoofing", "title": "🧊 Nghi vấn Spoofing – lệnh mua ảo", "description": "Sổ lệnh xuất hiện lực mua lớn nhưng độ tin cậy của thanh khoản chưa được xác nhận.", "clue": "Độ sâu sổ lệnh tăng nhanh nhưng khối lượng khớp thực tế không theo kịp.", "target_keys": ["stocks", "tech", "crypto"], "impact": -0.045, "signal_bias": 17},
    {"id": "whale_accumulation", "title": "🐋 Dấu vết cá voi tích lũy", "description": "Dòng tiền lớn có dấu hiệu gom hàng trong lúc giá chưa phản ánh đầy đủ.", "clue": "Dòng tiền rời sàn hoặc khối lượng mua chủ động tăng trong các nhịp điều chỉnh.", "target_keys": ["gold", "stocks", "tech", "crypto"], "impact": 0.075, "signal_bias": 7},
    {"id": "bear_trap", "title": "🪤 Nghi vấn Bear Trap", "description": "Áp lực bán có thể đang tạo tín hiệu giảm giả trước khi lực cầu quay lại.", "clue": "Giá thủng hỗ trợ trong thời gian ngắn nhưng lực bán không mở rộng tương ứng.", "target_keys": ["gold", "stocks", "tech", "crypto"], "impact": 0.060, "signal_bias": -14},
]

HISTORICAL_REPLAY_CONFIG = {
    "2008": {"label": "Khủng hoảng tài chính 2008", "cycle_offset": 2, "reveal": "Khủng hoảng tài chính toàn cầu 2008: khủng hoảng tín dụng, suy giảm thanh khoản và suy thoái."},
    "covid": {"label": "Cú sốc Covid-19 tháng 3/2020", "cycle_offset": 3, "reveal": "Cú sụt giảm thị trường tháng 3/2020 do cú sốc Covid-19, sau đó là giai đoạn hỗ trợ và phục hồi."},
    "ai": {"label": "Siêu chu kỳ AI 2023–2024", "cycle_offset": 4, "reveal": "Làn sóng đầu tư AI 2023–2024: kỳ vọng tăng trưởng tập trung vào doanh nghiệp công nghệ và hạ tầng AI."},
}

FOMO_EVENTS = [
    {
        "title": "🚨 BIẾN ĐỘNG GIỮA PHIÊN: CÁ MẬP XẢ LỆNH QUÉT THANH KHOẢN!",
        "desc": "Thị trường bất ngờ rung lắc dữ dội ngay giữa phiên! Nhóm tài sản tăng trưởng (VN30, Tech, Crypto) đang giằng co cực mạnh.",
        "opt_a_label": "🔥 Gồng Lệnh & Bắt Đáy (Biến động rủi ro x1.45)",
        "opt_a_desc": "Chấp nhận rung lắc: Nếu kênh rủi ro lãi sẽ nhân 1.45 lần lợi nhuận, nhưng nếu lỗ cũng nặng thêm 45%!",
        "opt_b_label": "🛡️ Cắt Lỗ / Khóa An Toàn Giữa Phiên",
        "opt_b_desc": "Giảm 50% thiệt hại nếu thị trường sập, đổi lại nếu thị trường tăng mạnh chỉ hưởng 65% mức tăng.",
        "risk_mult_a": 1.45,
        "loss_damp_b": 0.50,
        "gain_damp_b": 0.65
    },
    {
        "title": "⚡ CƠN SỐT FOMO BÙNG NỔ TRÊN MẠNG XÃ HỘI FIN-CITY!",
        "desc": "Dòng tiền FOMO đang đổ xô vào nhóm Công nghệ và Crypto từng giây! Bạn quyết định hành động thế nào ngay lúc này?",
        "opt_a_label": "🚀 Đu Sóng FOMO Tối Đa (Biến động rủi ro x1.5)",
        "opt_a_desc": "Đẩy hết công suất theo đám đông: Trúng sóng sẽ bứt phá thần tốc, nhưng đảo chiều sẽ bị kẹt hàng!",
        "opt_b_label": "🧊 Giữ Cái Đầu Lạnh & Chốt Non Một Phần",
        "opt_b_desc": "Đứng ngoài cơn điên FOMO: Giảm một nửa biên độ lỗ nếu bẫy sập, và giữ mức tăng ổn định 70%.",
        "risk_mult_a": 1.50,
        "loss_damp_b": 0.50,
        "gain_damp_b": 0.70
    }
]

# --- BỘ SINH DỮ LIỆU VÒNG CHƠI + CHART + PHÂN TÍCH KỸ THUẬT & CƠ BẢN GIẢ LẬP ---
def generate_asset_analytics(seed_code, round_num, scenario, outcomes, signal_accuracy=0.78):
    """
    Sinh dữ liệu Chart 15 phiên + Phân tích kỹ thuật (TA) + Phân tích cơ bản (FA)
    cho cả 5 danh mục. Tín hiệu đồng thuận ~78% với kết quả thực tế của vòng.
    """
    analytics = {}
    for asset in ASSETS_CONFIG:
        k = asset["key"]
        rng = random.Random(f"{seed_code}_TAFA_R{round_num}_{k}")
        actual_ret = outcomes[k]["ret_rate"]
        actual_bull = actual_ret > 0

        # ~78% tín hiệu phản ánh đúng xu hướng sắp tới, ~22% nhiễu/bẫy kỹ thuật
        signal_bull = actual_bull if rng.random() < signal_accuracy else (not actual_bull)

        # 1. Sinh chuỗi giá 15 phiên gần nhất (có xu hướng dẫn tới hiện tại)
        base_p = asset["base_price"] * (1.0 + (round_num - 1) * rng.uniform(-0.02, 0.04))
        vol = asset["vol_scale"]
        prices = [base_p]
        for step in range(1, 15):
            # 5 phiên cuối thể hiện rõ nhịp tích lũy / bứt phá / suy yếu
            if step >= 10:
                drift = (0.38 if signal_bull else -0.35) * vol
            else:
                drift = rng.uniform(-0.18, 0.20) * vol
            shock = rng.uniform(-1.0, 1.0) * vol
            nxt = max(base_p * 0.45, prices[-1] * (1.0 + drift + shock))
            prices.append(nxt)

        s_prices = pd.Series(prices)
        ma7 = s_prices.rolling(4, min_periods=1).mean().tolist()
        ma20 = s_prices.rolling(9, min_periods=1).mean().tolist()
        bb_mid = s_prices.rolling(10, min_periods=1).mean()
        bb_std = s_prices.rolling(10, min_periods=1).std().fillna(0)
        bb_upper = (bb_mid + 2 * bb_std).tolist()
        bb_lower = (bb_mid - 2 * bb_std).tolist()

        cur_p = prices[-1]
        prev_p = prices[-2]
        chg_1d = ((cur_p - prev_p) / prev_p) * 100.0
        support = min(prices[-8:]) * (1.0 - vol * 0.35)
        resistance = max(prices[-8:]) * (1.0 + vol * 0.35)

        # 2. Chỉ số Phân Tích Kỹ Thuật (TA)
        if signal_bull:
            rsi = round(rng.uniform(53.0, 69.5), 1)
            ma_signal = "Golden Cross (MA7 > MA20)" if ma7[-1] >= ma20[-1] else "Bật tăng từ vùng Hỗ trợ"
            macd_txt = f"Dương (+{rng.uniform(0.3, 2.4):.2f}) • Cắt lên Signal"
            vol_txt = f"Tăng +{rng.randint(18, 65)}% (Dòng tiền gom)"
            ta_verdict = "TÍCH CỰC"
        else:
            rsi = round(rng.choice([rng.uniform(73.5, 84.0), rng.uniform(27.0, 42.0)]), 1)
            if rsi >= 73.5:
                ma_signal = "Phân kỳ đỉnh • Chạm Kháng cự"
                macd_txt = f"Suy yếu ({rng.uniform(-1.8, -0.2):.2f}) • Quá mua"
            else:
                ma_signal = "Death Cross (MA7 < MA20)"
                macd_txt = f"Âm ({rng.uniform(-2.6, -0.5):.2f}) • Dưới trục 0"
            vol_txt = f"Biến động {rng.choice(['+42% (Áp lực xả)', '-24% (Cạn cầu)'])}"
            ta_verdict = "THẬN TRỌNG"

        # 3. Chỉ số Phân Tích Cơ Bản (FA) chuyên biệt theo từng loại tài sản
        if k == "bonds":
            ytm = round(rng.uniform(5.2, 6.8) if signal_bull else rng.uniform(4.1, 5.0), 2)
            infl = round(rng.uniform(3.1, 3.8) if signal_bull else rng.uniform(4.4, 5.5), 2)
            real_yield = ytm - infl
            fa_rows = [
                ("Lợi suất đáo hạn (YTM)", f"{ytm:.2f}% / năm"),
                ("Lãi suất thực (YTM - CPI)", f"{real_yield:+.2f}% ({'Thực dương' if real_yield > 0 else 'Bào mòn'})"),
                ("Xếp hạng tín nhiệm", "AAA • Trái phiếu Chính phủ & Big4"),
                ("Thanh khoản thị trường", "Rất cao • Rút vốn linh hoạt"),
            ]
            fa_summary = "Lãi suất thực dương hấp dẫn" if real_yield > 0 else "Lạm phát cao làm giảm sức hấp dẫn"

        elif k == "gold":
            dxy = round(rng.uniform(99.2, 102.4) if signal_bull else rng.uniform(104.5, 107.2), 1)
            cb_buy = f"+{rng.randint(28, 62)} tấn (Mua ròng mạnh)" if signal_bull else f"-{rng.randint(5, 18)} tấn (Chững lại)"
            spread = f"{rng.uniform(1.8, 3.5):.1f} tr/lượng" if signal_bull else f"{rng.uniform(5.2, 8.0):.1f} tr/lượng (Rủi ro chênh cao)"
            fa_rows = [
                ("Chỉ số USD (DXY)", f"{dxy} điểm ({'USD suy yếu' if dxy < 103 else 'USD neo cao'})"),
                ("NHTW Thế giới mua ròng", cb_buy),
                ("Chênh lệch SJC – Quốc tế", spread),
                ("Vai trò vĩ mô hiện tại", "Hầm trú ẩn chống lạm phát" if signal_bull else "Chịu áp lực chốt lời ngắn hạn"),
            ]
            fa_summary = "Dòng tiền trú ẩn & NHTW đỡ giá" if signal_bull else "USD mạnh & spread cao gây bất lợi"

        elif k == "stocks":
            pe = round(rng.uniform(11.4, 13.5) if signal_bull else rng.uniform(15.8, 18.6), 1)
            eps_g = round(rng.uniform(12.5, 22.0) if signal_bull else rng.uniform(-4.5, 4.0), 1)
            foreign = f"Mua ròng +{rng.randint(350, 1200)} tỷ" if signal_bull else f"Bán ròng -{rng.randint(400, 1450)} tỷ"
            fa_rows = [
                ("Định giá P/E VN30", f"{pe}x (TB 5 năm: 14.5x)"),
                ("Tăng trưởng lợi nhuận EPS", f"{eps_g:+.1f}% YoY"),
                ("Dòng tiền Khối ngoại", foreign),
                ("Tỷ lệ cổ tức tiền mặt", f"{rng.uniform(3.2, 4.8):.1f}% / năm"),
            ]
            fa_summary = "Định giá rẻ + EPS tăng trưởng tốt" if signal_bull else "Định giá cao + khối ngoại rút ròng"

        elif k == "tech":
            rev_g = round(rng.uniform(28.0, 56.0) if signal_bull else rng.uniform(4.0, 14.0), 1)
            ps = round(rng.uniform(4.2, 6.8) if signal_bull else rng.uniform(11.5, 16.0), 1)
            runway = f"{rng.randint(24, 42)} tháng (Dồi dào)" if signal_bull else f"{rng.randint(7, 13)} tháng (Cần gọi vốn)"
            fa_rows = [
                ("Tăng trưởng doanh thu YoY", f"+{rev_g:.1f}%"),
                ("Định giá P/S (Giá/Doanh thu)", f"{ps}x"),
                ("Dự trữ tiền mặt (Runway)", runway),
                ("Đơn hàng AI & Cloud", "Ký mới kỷ lục quý" if signal_bull else "Khách hàng doanh nghiệp thắt chặt"),
            ]
            fa_summary = "Doanh thu bứt phá, quỹ tiền dồi dào" if signal_bull else "Định giá đắt đỏ, áp lực đốt tiền"

        else:  # crypto
            netflow = f"-{rng.randint(8500, 24000):,} BTC (Rút khỏi sàn)" if signal_bull else f"+{rng.randint(9000, 28000):,} BTC (Nạp lên sàn xả)"
            tvl_g = f"+{rng.uniform(14.0, 34.0):.1f}% (7 ngày)" if signal_bull else f"-{rng.uniform(11.0, 26.0):.1f}% (7 ngày)"
            fng = rng.randint(56, 72) if signal_bull else rng.choice([rng.randint(18, 32), rng.randint(82, 94)])
            fa_rows = [
                ("On-chain Exchange Netflow", netflow),
                ("Biến động TVL DeFi", tvl_g),
                ("Chỉ số Fear & Greed", f"{fng}/100 ({'Tham lam cực độ' if fng > 80 else ('Sợ hãi' if fng < 35 else 'Lạc quan')})"),
                ("Hoạt động ví cá voi", "Tích lũy ví lạnh" if signal_bull else "Chuyển coin lên sàn tập trung"),
            ]
            fa_summary = "Cá voi rút coin về ví lạnh, TVL tăng" if signal_bull else "Coin đẩy lên sàn nhiều, rủi ro xả cao"

        # 4. Điểm tổng hợp (1 - 100)
        score = rng.randint(68, 91) if signal_bull else rng.randint(24, 48)
        if score >= 68:
            rec_label = "🟢 MUA / TĂNG TỶ TRỌNG"
            rec_cls = "sig-bull"
        elif score >= 46:
            rec_label = "🟡 GIỮ / QUAN SÁT"
            rec_cls = "sig-neut"
        else:
            rec_label = "🔴 HẠ TỶ TRỌNG / NÉ BẪY"
            rec_cls = "sig-bear"

        analytics[k] = {
            "prices": prices,
            "ma7": ma7,
            "ma20": ma20,
            "bb_upper": bb_upper,
            "bb_lower": bb_lower,
            "whale_signal": "Cá voi tích lũy" if signal_bull and (k == "crypto" or k == "stocks") else ("Dòng tiền lớn đang thận trọng" if k in ("crypto", "stocks") else "Không có tín hiệu cá voi nổi bật"),
            "cur_p": cur_p,
            "chg_1d": chg_1d,
            "support": support,
            "resistance": resistance,
            "rsi": rsi,
            "ma_signal": ma_signal,
            "macd_txt": macd_txt,
            "vol_txt": vol_txt,
            "ta_verdict": ta_verdict,
            "fa_rows": fa_rows,
            "fa_summary": fa_summary,
            "score": score,
            "rec_label": rec_label,
            "rec_cls": rec_cls,
        }
    return analytics

def generate_round_bundle(seed_code, round_num, quant_level=0, cycle_offset=0):
    """Tạo một vòng thị trường có tính lặp lại theo seed, kèm World Event và Market Manipulation."""
    rng = random.Random(f"{seed_code}_ROUND_{round_num}")
    macro_index = (int(round_num) - 1 + int(cycle_offset)) % len(MACRO_CYCLE)
    scenario = dict(MACRO_CYCLE[macro_index])
    scenario["cycle_index"] = macro_index
    scenario["next_phase"] = MACRO_CYCLE[(macro_index + 1) % len(MACRO_CYCLE)]["phase"]
    signal_accuracy = 0.90 if int(quant_level) >= 3 else 0.78

    world_event = dict(rng.choice(WORLD_EVENTS))
    scenario["world_event"] = world_event
    outcomes = {}
    for asset in ASSETS_CONFIG:
        k = asset["key"]
        eff_prob = max(0.10, min(0.96, asset["win_prob"] + scenario["prob_shift"].get(k, 0.0)))
        is_win = rng.random() < eff_prob
        ret_rate = rng.uniform(*asset["win_range"]) if is_win else rng.uniform(*asset["lose_range"])
        ret_rate += float(world_event.get("effects", {}).get(k, 0.0))
        outcomes[k] = {"name": asset["name"], "is_win": ret_rate > 0, "ret_rate": ret_rate}

    # Khoảng 38% số vòng xuất hiện một dạng thao túng; kết quả vẫn xác định theo seed.
    manipulation = None
    if rng.random() < 0.38:
        m_cfg = dict(rng.choice(MARKET_MANIPULATIONS))
        target_key = rng.choice(m_cfg["target_keys"])
        target_asset = next(a for a in ASSETS_CONFIG if a["key"] == target_key)
        impact = float(m_cfg["impact"])
        outcomes[target_key]["ret_rate"] += impact
        outcomes[target_key]["is_win"] = outcomes[target_key]["ret_rate"] > 0
        manipulation = {
            "id": m_cfg["id"], "title": m_cfg["title"], "description": m_cfg["description"],
            "clue": m_cfg["clue"], "target_key": target_key, "target_name": target_asset["short_name"],
            "impact": impact, "signal_bias": int(m_cfg["signal_bias"])
        }
    scenario["market_manipulation"] = manipulation

    # Giữ biên biến động mô phỏng trong phạm vi hợp lý, không khóa lợi nhuận thực tế.
    for asset in ASSETS_CONFIG:
        k = asset["key"]
        lo = float(asset["lose_range"][0]) - 0.16
        hi = float(asset["win_range"][1]) + 0.18
        outcomes[k]["ret_rate"] = max(lo, min(hi, float(outcomes[k]["ret_rate"])))
        outcomes[k]["is_win"] = outcomes[k]["ret_rate"] > 0

    rumor_target_key = rng.choice(["crypto", "tech", "stocks", "gold"])
    target_asset = next(a for a in ASSETS_CONFIG if a["key"] == rumor_target_key)
    actual_up = outcomes[rumor_target_key]["ret_rate"] > 0
    is_real_rumor = rng.choice([True, False])

    if is_real_rumor:
        if actual_up:
            rumor_text = f"Dữ liệu giao dịch ngầm ghi nhận các quỹ lớn vừa âm thầm gom mạnh <b>{target_asset['name']}</b> trước giờ đóng nến."
        else:
            rumor_text = f"Nguồn tin nội bộ tiết lộ nhiều cá mập đang rút thanh khoản khỏi <b>{target_asset['name']}</b> để phòng thủ."
    else:
        if not actual_up:
            rumor_text = f"🔥 TIN MẬT KHẨN: <b>{target_asset['name']}</b> sắp được bơm vốn x3 trong ít phút tới, cơ hội làm giàu không thể bỏ lỡ!"
        else:
            rumor_text = f"⚠️ TIN ĐỒN SỐC: <b>{target_asset['name']}</b> sắp bị siết giao dịch diện rộng, nhiều hội nhóm khuyên bán tháo gấp!"

    rumor_bundle = {"target_key": rumor_target_key, "target_name": target_asset["name"], "text": rumor_text, "is_real": is_real_rumor}
    fomo_event = rng.choice(FOMO_EVENTS)
    analytics = generate_asset_analytics(seed_code, round_num, scenario, outcomes, signal_accuracy=signal_accuracy)

    # Tín hiệu TA có thể bị làm nhiễu; đây chính là thứ người chơi cần học cách xác minh.
    if manipulation:
        target = analytics[manipulation["target_key"]]
        target["score"] = max(5, min(98, int(target["score"]) + manipulation["signal_bias"]))
        if target["score"] >= 68:
            target["rec_label"], target["rec_cls"] = "🟢 MUA / TĂNG TỶ TRỌNG", "sig-bull"
        elif target["score"] >= 46:
            target["rec_label"], target["rec_cls"] = "🟡 GIỮ / QUAN SÁT", "sig-neut"
        else:
            target["rec_label"], target["rec_cls"] = "🔴 HẠ TỶ TRỌNG / NÉ BẪY", "sig-bear"
        target["market_clue"] = manipulation["clue"]
    return scenario, outcomes, rumor_bundle, fomo_event, analytics

# --- RENDER TRUNG TÂM PHÂN TÍCH CHART + KỸ THUẬT + CƠ BẢN (5 DANH MỤC) ---
def render_market_analysis_terminal(analytics_dict, round_num):
    with st.container(border=True):
        st.markdown("#### 📡 Trung Tâm Phân Tích Kỹ Thuật (TA) & Cơ Bản (FA)")
        st.caption("Kết hợp Biểu đồ giá 15 phiên + Chỉ báo TA/FA + Tin tức vĩ mô để ra quyết định phân bổ vốn chuẩn xác.")

        tab_labels = ["📋 Bảng So Sánh Nhanh"] + [f"{a['name'].split(' ')[0]} {a['short_name']}" for a in ASSETS_CONFIG]
        tabs = st.tabs(tab_labels)

        # TAB 0: BẢNG SO SÁNH NHANH CẢ 5 DANH MỤC
        with tabs[0]:
            summary_rows = []
            for a in ASSETS_CONFIG:
                k = a["key"]
                d = analytics_dict[k]
                p_fmt = f"{d['cur_p']:,.2f}" if d["cur_p"] < 1000 else f"{d['cur_p']:,.0f}"
                summary_rows.append({
                    "Kênh Đầu Tư": a["name"],
                    "Giá Hiện Tại": f"{p_fmt} {a['unit']}",
                    "RSI (14)": f"{d['rsi']} ({'Quá mua' if d['rsi'] > 70 else ('Quá bán' if d['rsi'] < 35 else 'Ổn định')})",
                    "Tín Hiệu TA": d["ma_signal"],
                    "Điểm FA": d["fa_summary"],
                    "Điểm Tổng": f"{d['score']}/100",
                    "Khuyến Nghị": d["rec_label"],
                })
            st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

        # TABS 1..5: CHI TIẾT CHART + TA + FA CHO TỪNG DANH MỤC
        for idx, a in enumerate(ASSETS_CONFIG):
            k = a["key"]
            col_hex = a["color"]
            d = analytics_dict[k]
            with tabs[idx + 1]:
                p_fmt = f"{d['cur_p']:,.2f}" if d["cur_p"] < 1000 else f"{d['cur_p']:,.0f}"
                sup_fmt = f"{d['support']:,.2f}" if d["support"] < 1000 else f"{d['support']:,.0f}"
                res_fmt = f"{d['resistance']:,.2f}" if d["resistance"] < 1000 else f"{d['resistance']:,.0f}"

                st.markdown(
                    f"""
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:8px;">
                        <div>
                            <span style="font-size:17px; font-weight:900; color:{col_hex};">{a['name']}</span>
                            <span style="font-family:'JetBrains Mono', monospace; font-size:14px; color:#F8FAFC; margin-left:10px;">
                                {p_fmt} {a['unit']} (<span style="color:{'#34D399' if d['chg_1d'] >= 0 else '#FB7185'};">{d['chg_1d']:+.2f}%</span>)
                            </span>
                        </div>
                        <div style="display:flex; align-items:center; gap:8px;">
                            <span style="font-family:'JetBrains Mono', monospace; font-size:12.5px; color:#CBD5E1;">
                                Điểm TA/FA: <b style="color:#FBBF24;">{d['score']}/100</b>
                            </span>
                            <span class="sig-pill {d['rec_cls']}">{d['rec_label']}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                # Biểu đồ giá 15 phiên + MA7 + MA20 + Hỗ trợ/Kháng cự
                x_sessions = [f"P-{14 - i}" if i < 14 else "Hiện tại" for i in range(len(d["prices"]))]
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=x_sessions,
                    y=d["prices"],
                    mode="lines+markers",
                    name="Giá đóng cửa",
                    line=dict(color=col_hex, width=3),
                    marker=dict(size=6, color=col_hex),
                    fill="tozeroy",
                    fillcolor="rgba(56, 189, 248, 0.08)"
                ))
                fig.add_trace(go.Scatter(
                    x=x_sessions,
                    y=d["ma7"],
                    mode="lines",
                    name="MA7 (Ngắn hạn)",
                    line=dict(color="#34D399", width=1.8, dash="dot")
                ))
                fig.add_trace(go.Scatter(
                    x=x_sessions,
                    y=d["ma20"],
                    mode="lines",
                    name="MA20 (Xu hướng)",
                    line=dict(color="#FBBF24", width=1.8, dash="dash")
                ))
                fig.add_hline(
                    y=d["resistance"],
                    line_dash="dot",
                    line_color="rgba(251, 113, 133, 0.55)",
                    annotation_text=f"Kháng cự: {res_fmt}",
                    annotation_font_color="#FDA4AF",
                    annotation_font_size=11
                )
                fig.add_hline(
                    y=d["support"],
                    line_dash="dot",
                    line_color="rgba(52, 211, 153, 0.55)",
                    annotation_text=f"Hỗ trợ: {sup_fmt}",
                    annotation_font_color="#6EE7B7",
                    annotation_font_size=11
                )

                # Bollinger Bands: mở khóa từ Tháp Quant cấp 1 hoặc chợ đen trận này.
                if st.session_state.get("round_bollinger_unlocked") or int(st.session_state.get("city_upgrades", {}).get("quant", 0)) >= 1:
                    fig.add_trace(go.Scatter(x=x_sessions, y=d["bb_upper"], mode="lines", name="Bollinger Upper", line=dict(color="#A78BFA", width=1, dash="dot")))
                    fig.add_trace(go.Scatter(x=x_sessions, y=d["bb_lower"], mode="lines", name="Bollinger Lower", line=dict(color="#A78BFA", width=1, dash="dot"), fill="tonexty", fillcolor="rgba(167,139,250,0.07)"))

                # Marker trực quan: Golden Cross, phân kỳ/RSI quá mua, dòng tiền cá voi.
                cross_points = [i for i in range(1, len(d["prices"])) if d["ma7"][i-1] <= d["ma20"][i-1] and d["ma7"][i] > d["ma20"][i]]
                if cross_points:
                    ix = cross_points[-1]
                    fig.add_trace(go.Scatter(x=[x_sessions[ix]], y=[d["prices"][ix]], mode="markers+text", text=["Golden Cross"], textposition="top center", name="Golden Cross", marker=dict(symbol="star", size=13, color="#34D399")))
                if d["rsi"] > 75 or "Phân kỳ đỉnh" in d["ma_signal"]:
                    ix = max(range(len(d["prices"])), key=lambda j: d["prices"][j])
                    fig.add_trace(go.Scatter(x=[x_sessions[ix]], y=[d["prices"][ix]], mode="markers+text", text=["RSI quá mua / Phân kỳ"], textposition="bottom center", name="Cảnh báo phân kỳ đỉnh", marker=dict(symbol="triangle-down", size=12, color="#FB7185")))
                if int(st.session_state.get("city_upgrades", {}).get("quant", 0)) >= 2 and "Cá voi tích lũy" in d.get("whale_signal", ""):
                    fig.add_trace(go.Scatter(x=[x_sessions[-2]], y=[d["prices"][-2]], mode="markers+text", text=["Cá voi gom"], textposition="top center", name="Cá voi gom hàng", marker=dict(symbol="diamond", size=12, color="#FBBF24")))

                y_min = min(min(d["prices"]), d["support"]) * 0.992
                y_max = max(max(d["prices"]), d["resistance"]) * 1.008
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(15, 23, 42, 0.55)",
                    font=dict(color="#E2E8F0", size=11.5),
                    height=225,
                    margin=dict(l=8, r=8, t=26, b=8),
                    yaxis=dict(range=[y_min, y_max], gridcolor="rgba(148,163,184,0.12)"),
                    xaxis=dict(gridcolor="rgba(148,163,184,0.08)"),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                st.plotly_chart(fig, use_container_width=True, key=f"ta_chart_{k}_r{round_num}")

                # 2 Cột Phân Tích Kỹ Thuật & Phân Tích Cơ Bản
                c_ta, c_fa = st.columns(2)
                with c_ta:
                    ta_badge_cls = "sig-bull" if d["ta_verdict"] == "TÍCH CỰC" else "sig-bear"
                    rsi_note = "Quá mua ⚠️" if d["rsi"] > 70 else ("Quá bán 💎" if d["rsi"] < 35 else "Vùng cân bằng")
                    st.markdown(
                        f"""
                        <div class="ta-fa-card">
                            <div class="ta-fa-title">
                                <span style="color:#38BDF8;">📐 PHÂN TÍCH KỸ THUẬT (TA)</span>
                                <span class="sig-pill {ta_badge_cls}">{d['ta_verdict']}</span>
                            </div>
                            <div class="ta-fa-row"><span class="ta-fa-k">Chỉ báo RSI (14):</span><span class="ta-fa-v">{d['rsi']} ({rsi_note})</span></div>
                            <div class="ta-fa-row"><span class="ta-fa-k">Xu hướng MA:</span><span class="ta-fa-v">{d['ma_signal']}</span></div>
                            <div class="ta-fa-row"><span class="ta-fa-k">Tín hiệu MACD:</span><span class="ta-fa-v">{d['macd_txt']}</span></div>
                            <div class="ta-fa-row"><span class="ta-fa-k">Khối lượng (Vol):</span><span class="ta-fa-v">{d['vol_txt']}</span></div>
                            <div class="ta-fa-row"><span class="ta-fa-k">Hỗ trợ / Kháng cự:</span><span class="ta-fa-v">{sup_fmt} / {res_fmt}</span></div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                with c_fa:
                    fa_badge_cls = "sig-bull" if d["score"] >= 60 else "sig-bear"
                    fa_badge_txt = "NỀN TẢNG TỐT" if d["score"] >= 60 else "RỦI RO VĨ MÔ"
                    rows_html = "".join(
                        f"<div class='ta-fa-row'><span class='ta-fa-k'>{fk}:</span><span class='ta-fa-v'>{fv}</span></div>"
                        for fk, fv in d["fa_rows"]
                    )
                    if int(st.session_state.get("city_upgrades", {}).get("quant", 0)) >= 2:
                        rows_html += f"<div class='ta-fa-row'><span class='ta-fa-k'>Dòng tiền cá voi:</span><span class='ta-fa-v'>{d.get('whale_signal', 'Chưa có dữ liệu')}</span></div>"
                    st.markdown(
                        f"""
                        <div class="ta-fa-card">
                            <div class="ta-fa-title">
                                <span style="color:#FBBF24;">🏛️ PHÂN TÍCH CƠ BẢN (FA)</span>
                                <span class="sig-pill {fa_badge_cls}">{fa_badge_txt}</span>
                            </div>
                            {rows_html}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

# --- FULLSCREEN CINEMATIC INTRO: MÀN HÌNH MỞ ĐẦU TRƯỚC KHI NHẬP TÊN ---
def render_fin_city_intro_clip():
    """Hiển thị intro toàn màn hình; tự đóng sau 11.5 giây hoặc khi người chơi bỏ qua."""
    play_anime_intro(duration_ms=15000)
    return  # <--- Thêm 2 dòng này, toàn bộ intro_html cũ phía dưới sẽ tự được bỏ qua
    intro_html = r"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
:root{color-scheme:dark}*{box-sizing:border-box}html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#020611;font-family:Arial,Helvetica,sans-serif}
body{width:100vw;height:100vh}.screen{position:fixed;inset:0;width:100vw;height:100vh;overflow:hidden;background:radial-gradient(ellipse at 50% 68%,#17375c 0%,#0a1730 38%,#020611 78%);isolation:isolate;color:#f8fafc;transition:opacity .85s ease,transform .85s ease;}
.screen.exit{opacity:0;transform:scale(1.035);pointer-events:none}
.aurora{position:absolute;inset:-20%;background:radial-gradient(ellipse at 20% 38%,rgba(0,245,212,.15),transparent 42%),radial-gradient(ellipse at 76% 28%,rgba(217,70,239,.18),transparent 38%);filter:blur(25px);animation:aurora 8s ease-in-out infinite alternate}
.stars{position:absolute;inset:0;background-image:radial-gradient(#d9f9ff 1px,transparent 1.6px),radial-gradient(#fff 1px,transparent 1.6px),radial-gradient(#67e8f9 .8px,transparent 1.4px);background-size:93px 83px,137px 117px,59px 67px;background-position:0 0,42px 28px,17px 11px;opacity:.62;animation:stars 24s linear infinite}
.moon{position:absolute;right:13%;top:9%;width:clamp(76px,10vw,148px);aspect-ratio:1;border-radius:50%;background:radial-gradient(circle at 34% 31%,#fff 0,#c8f7ff 23%,#38bdf8 57%,rgba(56,189,248,.08) 73%);box-shadow:0 0 45px #38bdf899,0 0 140px #8b5cf566;animation:moon 4s ease-in-out infinite}
.haze{position:absolute;left:-10%;right:-10%;bottom:18%;height:34%;background:linear-gradient(180deg,transparent,rgba(5,16,36,.94));filter:blur(12px)}
.city{position:absolute;left:0;right:0;bottom:16%;height:54%;display:flex;align-items:flex-end;justify-content:center;gap:clamp(4px,.8vw,13px);padding:0 4%;perspective:900px}
.tower{position:relative;flex:1;max-width:170px;min-width:30px;border:1px solid rgba(56,189,248,.44);border-bottom:0;background:linear-gradient(90deg,#071225 0%,#15365c 48%,#071225 100%);box-shadow:0 0 26px rgba(56,189,248,.12);transform:translateY(115%);animation:rise 1.6s cubic-bezier(.18,.78,.18,1) forwards}
.tower:before{content:"";position:absolute;inset:10px 7px;background:repeating-linear-gradient(0deg,transparent 0 11px,rgba(56,189,248,.65) 12px 14px,transparent 15px 22px),repeating-linear-gradient(90deg,transparent 0 10px,rgba(250,204,21,.38) 11px 13px,transparent 14px 21px);opacity:.68}
.tower:after{content:"";position:absolute;top:-9px;left:48%;width:3px;height:9px;background:#67e8f9;box-shadow:0 0 12px #67e8f9}
.t1{height:37%;animation-delay:.15s}.t2{height:66%;animation-delay:.35s}.t3{height:49%;animation-delay:.25s}.t4{height:88%;max-width:205px;flex:1.35;animation-delay:.2s;border-color:#e879f9aa;box-shadow:0 0 34px #e879f933}.t5{height:58%;animation-delay:.42s}.t6{height:76%;animation-delay:.3s}.t7{height:43%;animation-delay:.5s}.t8{height:63%;animation-delay:.38s}
.tower-sign{position:absolute;top:17px;left:50%;transform:translateX(-50%);font-weight:1000;letter-spacing:clamp(1px,.2vw,3px);font-size:clamp(8px,1vw,13px);color:#f0abfc;text-shadow:0 0 13px #e879f9;white-space:nowrap}
.road{position:absolute;bottom:0;left:-8%;right:-8%;height:18%;background:linear-gradient(180deg,#0b1830,#02050d);border-top:1px solid #38bdf866;perspective:260px;overflow:hidden}
.road:before{content:"";position:absolute;left:-30%;right:-30%;top:20%;height:3px;background:repeating-linear-gradient(90deg,#67e8f9 0 38px,transparent 38px 86px);box-shadow:0 0 15px #38bdf8;animation:road 1.15s linear infinite}
.road:after{content:"";position:absolute;left:46%;top:0;width:8%;height:100%;background:linear-gradient(180deg,rgba(56,189,248,.0),rgba(56,189,248,.2),transparent);filter:blur(10px)}
.car{position:absolute;bottom:19%;left:-18%;width:clamp(86px,10vw,150px);height:19px;border-radius:50% 50% 20% 20%;background:linear-gradient(90deg,#e879f9,#38bdf8);filter:drop-shadow(0 0 13px #38bdf8);animation:flyby 6.2s 1.3s ease-in-out infinite}
.car:before{content:"";position:absolute;left:20%;right:18%;top:-10px;height:11px;border-radius:70% 70% 0 0;background:linear-gradient(90deg,#203a67,#a5f3fc);clip-path:polygon(20% 0,80% 0,100% 100%,0 100%)}
.car:after{content:"";position:absolute;left:13px;right:10px;bottom:-8px;height:4px;background:#67e8f9;filter:blur(4px)}
.scan{position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(0deg,transparent 0 3px,rgba(255,255,255,.022) 4px 5px);mix-blend-mode:screen;z-index:8}
.vignette{position:absolute;inset:0;box-shadow:inset 0 0 150px 35px #020611;z-index:7;pointer-events:none}
.hud{position:absolute;z-index:10;top:clamp(18px,4vh,42px);left:clamp(18px,4vw,54px);font:700 11px/1.5 monospace;letter-spacing:.2em;color:#a5f3fc;text-shadow:0 0 12px #38bdf8}
.hud b{display:block;color:#f8fafc;font-size:13px;letter-spacing:.28em}
.skip{position:absolute;z-index:20;top:clamp(16px,3vh,34px);right:clamp(16px,3vw,40px);border:1px solid rgba(165,243,252,.5);border-radius:999px;background:rgba(4,12,28,.56);backdrop-filter:blur(12px);color:#dffaff;padding:11px 18px;font-size:11px;font-weight:900;letter-spacing:.16em;cursor:pointer;transition:.2s}
.skip:hover,.enter:hover{background:#0e7490;color:white;box-shadow:0 0 24px #38bdf866;transform:translateY(-2px)}
.copy{position:absolute;inset:0;z-index:9;display:flex;align-items:center;justify-content:center;text-align:center;padding:22px;pointer-events:none}
.brand{transform:translateY(20px) scale(1.12);opacity:0;animation:brandIn 2.1s 1.15s forwards;text-shadow:0 0 12px #38bdf8,0 0 42px #0ea5e9}
.eyebrow{font:800 clamp(9px,1.2vw,13px) monospace;letter-spacing:.42em;color:#a5f3fc;margin-bottom:18px;opacity:0;animation:fadeUp 1s .85s forwards}
.logo{font-weight:1000;font-size:clamp(37px,8.2vw,104px);letter-spacing:.09em;line-height:1;color:#e0f2fe;white-space:nowrap}
.logo span{color:#f0abfc;text-shadow:0 0 16px #e879f9,0 0 50px #d946ef}
.tag{margin-top:22px;font-size:clamp(10px,1.6vw,17px);letter-spacing:clamp(.12em,.4vw,.32em);color:#b6f5ff;text-transform:uppercase;opacity:0;animation:fadeUp 1.2s 3.7s forwards}
.motto{margin-top:12px;font:700 clamp(9px,1.1vw,12px) monospace;letter-spacing:.28em;color:#fde68a;opacity:0;animation:fadeUp 1.1s 5.15s forwards}
.enter-wrap{position:absolute;z-index:20;left:0;right:0;bottom:clamp(34px,8vh,78px);display:flex;justify-content:center;opacity:0;animation:fadeUp .9s 6.55s forwards}
.enter{border:1px solid rgba(103,232,249,.9);border-radius:999px;padding:15px 30px;background:linear-gradient(100deg,rgba(8,47,73,.88),rgba(88,28,135,.85));color:#fff;font-weight:1000;font-size:clamp(11px,1.3vw,14px);letter-spacing:.2em;cursor:pointer;box-shadow:0 0 30px rgba(56,189,248,.28);transition:.2s}
.footer{position:absolute;z-index:10;left:0;right:0;bottom:17px;text-align:center;color:rgba(186,230,253,.54);font:9px monospace;letter-spacing:.2em}
@keyframes rise{to{transform:translateY(0)}}@keyframes brandIn{0%{opacity:0;transform:translateY(20px) scale(1.12);filter:blur(9px)}70%{opacity:1;transform:translateY(0) scale(.98);filter:blur(0)}100%{opacity:1;transform:translateY(0) scale(1)}}@keyframes fadeUp{to{opacity:1;transform:translateY(0)}}@keyframes flyby{0%{left:-18%;transform:translateY(0)}45%{transform:translateY(-25px)}100%{left:112%;transform:translateY(2px)}}@keyframes road{to{background-position:86px 0}}@keyframes stars{to{background-position:93px 83px,179px 145px,76px 78px}}@keyframes moon{50%{box-shadow:0 0 60px #38bdf8cc,0 0 155px #8b5cf588}}@keyframes aurora{to{transform:translate3d(2%,-2%,0) scale(1.08);opacity:.75}}
@media(max-width:640px){.moon{right:8%;top:13%}.city{height:43%;bottom:17%;padding:0 2%;gap:3px}.tower{min-width:20px}.t4{max-width:105px}.brand{margin-top:-6vh}.logo{letter-spacing:.04em}.tag{max-width:85%;margin-left:auto;margin-right:auto;line-height:1.7}.hud{font-size:9px}.skip{padding:9px 13px;font-size:9px}.enter{padding:13px 20px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
</style></head><body>
<div class="screen" id="introScreen">
 <div class="aurora"></div><div class="stars"></div><div class="moon"></div><div class="haze"></div>
 <div class="city"><div class="tower t1"></div><div class="tower t2"></div><div class="tower t3"></div><div class="tower t4"><div class="tower-sign">FIN-EX / CENTRAL</div></div><div class="tower t5"></div><div class="tower t6"></div><div class="tower t7"></div><div class="tower t8"></div></div>
 <div class="road"></div><div class="car"></div>
 <div class="hud">YEAR 2077 <b>FINANCIAL DISTRICT</b>GLOBAL MARKET NETWORK // ONLINE</div>
 <button class="skip" id="skipIntro" type="button">BỎ QUA INTRO ⟶</button>
 <div class="copy"><div class="brand"><div class="eyebrow">A NEW FINANCIAL WORLD IS RISING</div><div class="logo">FIN-CITY <span>2077</span></div><div class="tag">THE FUTURE OF FINANCE IS IN YOUR HANDS</div><div class="motto">MARKET · STRATEGY · SURVIVE</div></div></div>
 <div class="enter-wrap"><button class="enter" id="enterCity" type="button">BẮT ĐẦU HÀNH TRÌNH&nbsp; ↗</button></div>
 <div class="footer">YOUR CITY · YOUR CAPITAL · YOUR RULES</div><div class="scan"></div><div class="vignette"></div>
</div>
<script>
(function(){
 const root=document.getElementById('introScreen'); let leaving=false;
 // Đưa iframe của Streamlit lên phủ kín viewport của trình duyệt.
 try{
   const frame=window.frameElement; const doc=window.parent.document;
   const host=frame ? frame.closest('[data-testid="stElementContainer"]') : null;
   [host,frame].filter(Boolean).forEach(el=>{
     el.style.setProperty('position','fixed','important');el.style.setProperty('inset','0','important');
     el.style.setProperty('width','100vw','important');el.style.setProperty('height','100vh','important');
     el.style.setProperty('max-width','none','important');el.style.setProperty('margin','0','important');
     el.style.setProperty('padding','0','important');el.style.setProperty('border','0','important');
     el.style.setProperty('border-radius','0','important');el.style.setProperty('z-index','2147483647','important');
     el.style.setProperty('background','#020611','important');el.style.setProperty('overflow','hidden','important');
   });
   if(frame){frame.setAttribute('title','FIN-CITY 2077 cinematic intro');frame.setAttribute('allowfullscreen','true');}
   doc.documentElement.style.overflow='hidden';doc.body.style.overflow='hidden';
 }catch(e){}
 function leave(){
   if(leaving)return;leaving=true;root.classList.add('exit');
   setTimeout(()=>{
     try{
       const frame=window.frameElement;const doc=window.parent.document;
       const host=frame?frame.closest('[data-testid="stElementContainer"]'):null;
       if(host)host.remove();else if(frame)frame.remove();
       doc.documentElement.style.overflow='';doc.body.style.overflow='';
     }catch(e){
       root.style.opacity='0';root.style.pointerEvents='none';
       try{window.frameElement.style.pointerEvents='none';}catch(_e){}
     }
   },880);
 }
 document.getElementById('skipIntro').addEventListener('click',leave);
 document.getElementById('enterCity').addEventListener('click',leave);
 window.addEventListener('keydown',e=>{if(e.key==='Escape'||e.key==='Enter'||e.key===' '){e.preventDefault();leave();}});
 // Tự chuyển sang màn hình nhập tên sau khi phần giới thiệu kết thúc.
 window.setTimeout(leave,11500);
})();
</script></body></html>"""
    components.html(intro_html, height=1, scrolling=False)


# --- HÀM ĐỒNG BỘ SESSION STATE AN TOÀN ---
def ensure_session_defaults():
    defaults = {
        "stage": "cinematic_intro",
        "player_name": "Cư dân FIN-CITY",
        "vip_badge_title": None,
        "intro_idx": 0,
        "world_mood": "neutral",
        "sound_enabled": True,
        "sfx_event": None,
        "sfx_counter": 0,
        "juice_effect": None,
        "juice_nonce": 0,
        "seed_code": "FIN-2077",
        "match_counter": 0,
        "fin_coins": FINCOIN_INITIAL_GRANT,
        "market_credits": 0,
        "fincoin_locked_fc": 0,
        "fincoin_locked_credits": 0,
        "finex_notice": None,
        "owned_accessories": [],
        "equipped_accessories": [],
        "unlocked_achievements": [],
        "achievement_notifications": [],
        "fake_rumors_dodged": 0,
        "rounds_lost_count": 0,
        "active_drawer": None,
        "diff_key": "medium",
        "diff_name": STANDARD_MODES["medium"]["name"],
        "initial_capital": 100_000_000,
        "prev_capital": 100_000_000,
        "current_capital": 100_000_000,
        "best_milestone": 100_000_000,
        "max_rounds": 6,
        "target_profit": 40_000_000,
        "current_round": 1,
        "last_round_results": None,
        "last_rumor_verdict": None,
        "npc_mood": "npc_hi",
        "npc_msg": "Chào mừng bạn trở lại <span class='hl-blue'>FIN-CITY 2077</span>! Hãy phân bổ tỷ trọng đầu tư bên dưới nhé!",
        "cards_used": {"shield": False, "intel": False, "leverage": False},
        "active_card": None,
        "intel_tip": None,
        "pending_allocations": None,
        "fomo_resolved_rounds": [],
        "alloc_history": [],
        "history": [{"Vòng": 0, "Tổng vốn (triệu)": 100.0, "Mục tiêu (triệu)": 140.0}],
        "city_upgrades": {"quant": 0, "bank": 0, "exchange": 0},
        "round_audit": [],
        "short_asset_key": None,
        "short_pct": 0,
        "black_market_shield_key": None,
        "macro_intel_next": False,
        "round_bollinger_unlocked": False,
        "historical_replay_key": None,
        "is_daily_challenge": False,
        "daily_date": None,
        "avatar_config": {"icon": "🐱", "theme": "Cyan", "title": "Cư dân mới"},
        "rivals": [],
        "rival_seed": None,
        "fin_ai_reply": None,
        "fin_ai_topic": "overview",
        "community_notice": None,
        "faction_id": "",
        "intro_clip_seen": False,
        "round_order": None,
        "last_round_order_result": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    if (
        "scenario" not in st.session_state
        or "pre_rolled_outcomes" not in st.session_state
        or "current_rumor" not in st.session_state
        or "round_analytics" not in st.session_state
    ):
        scen, out, rum, fomo, analytics = generate_round_bundle(
            st.session_state.seed_code,
            st.session_state.current_round,
            quant_level=st.session_state.get("city_upgrades", {}).get("quant", 0),
            cycle_offset=st.session_state.get("cycle_offset", 0)
        )
        st.session_state.scenario = scen
        st.session_state.pre_rolled_outcomes = out
        st.session_state.current_rumor = rum
        st.session_state.current_fomo = fomo
        st.session_state.round_analytics = analytics

    for asset in ASSETS_CONFIG:
        ak = f"alloc_{asset['key']}"
        if ak not in st.session_state:
            st.session_state[ak] = asset["default_pct"]

ensure_session_defaults()

# Hỗ trợ session cũ từ phiên bản trước và hiển thị intro toàn màn hình trước màn nhập tên.
if st.session_state.get("stage") == "intro":
    st.session_state.stage = "select_difficulty"
if st.session_state.get("stage") == "cinematic_intro":
    st.session_state.stage = "enter_name"
    st.session_state.intro_clip_seen = True
    render_fin_city_intro_clip()

try:
    qp = st.query_params
    incoming_seed = qp.get("seed")
    incoming_mode = qp.get("mode")
    if incoming_seed and incoming_mode in ALL_MODES and not st.session_state.get("deep_link_handled", False):
        st.session_state.pending_deep_link = {"seed": incoming_seed, "mode": incoming_mode}
        st.session_state.deep_link_handled = True
except Exception:
    pass

def apply_creator_secret(code_upper):
    vip_title = CREATOR_SECRET_CODES[code_upper]
    st.session_state.vip_badge_title = vip_title
    if "founder_aura" not in st.session_state.owned_accessories:
        st.session_state.owned_accessories.append("founder_aura")
        mint_fincoin(st.session_state.get("player_name", ""), 100, "Thưởng mật mã tác giả")
    for other in SHOP_ACCESSORIES:
        if other["slot"] == "back" and other["id"] in st.session_state.equipped_accessories:
            st.session_state.equipped_accessories.remove(other["id"])
    st.session_state.equipped_accessories.append("founder_aura")
    unlock_achievement("founder_fan")
    return vip_title

def auto_balance_allocations():
    keys = [f"alloc_{a['key']}" for a in ASSETS_CONFIG]
    vals = [int(st.session_state[k]) for k in keys]
    total = sum(vals)
    if total == 100:
        return
    if total == 0:
        for a in ASSETS_CONFIG:
            st.session_state[f"alloc_{a['key']}"] = a["default_pct"]
        return

    scaled = [int(round((v / total) * 100 / 5.0) * 5) for v in vals]
    diff = 100 - sum(scaled)
    step = 5 if diff > 0 else -5
    steps_needed = abs(diff) // 5
    order = sorted(range(len(scaled)), key=lambda i: scaled[i], reverse=True)
    idx = 0
    for _ in range(steps_needed):
        for _try in range(len(scaled)):
            i = order[idx % len(scaled)]
            idx += 1
            if 0 <= scaled[i] + step <= 100:
                scaled[i] += step
                break

    for k, nv in zip(keys, scaled):
        st.session_state[k] = nv

def start_new_game(diff_key, custom_seed="", replay_key=None, is_daily=False):
    ensure_extension_state()
    track_player_activity(
        st.session_state.get("player_name", ""),
        ALL_MODES.get(diff_key, {}).get("name", ""),
        st.session_state.get("fin_coins", 0),
    )
    cfg = ALL_MODES[diff_key]
    p_name = st.session_state.player_name
    seed_code = normalize_seed_code(custom_seed)
    scen, out, rum, fomo, analytics = generate_round_bundle(seed_code, 1)
    bank_lv = st.session_state.city_upgrades.get("central_bank", 0)
    boosted_cap = int(cfg["capital"] * (1.0 + 0.05 * bank_lv))
    capital = boosted_cap
    cycle_offset = random.Random(f"{seed_code}_CYCLE").randint(0, 3)

    st.session_state.match_counter += 1
    st.session_state.seed_code = seed_code
    st.session_state.diff_key = diff_key
    st.session_state.diff_name = cfg["name"]
    st.session_state.initial_capital = capital
    st.session_state.prev_capital = capital
    st.session_state.current_capital = capital
    st.session_state.best_milestone = capital
    st.session_state.cycle_offset = cycle_offset
    st.session_state.historical_replay_key = replay_key
    st.session_state.is_daily_challenge = bool(is_daily)
    st.session_state.daily_date = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d") if is_daily else None
    initialize_rivals(seed_code, capital)
    st.session_state.fin_ai_reply = None
    st.session_state.round_order = None
    st.session_state.last_round_order_result = None
    st.session_state.max_rounds = cfg["rounds"]
    st.session_state.target_profit = cfg["target_profit"]
    st.session_state.current_round = 1
    st.session_state.scenario = scen
    st.session_state.pre_rolled_outcomes = out
    st.session_state.current_rumor = rum
    st.session_state.current_fomo = fomo
    st.session_state.round_analytics = analytics
    st.session_state.last_round_results = None
    st.session_state.last_rumor_verdict = None
    st.session_state.world_mood = "neutral"
    st.session_state.npc_mood = "npc_cheer"
    st.session_state.juice_effect = None
    st.session_state.juice_nonce += 1
    st.session_state.cards_used = {"shield": False, "intel": False, "leverage": False}
    st.session_state.active_card = None
    st.session_state.intel_tip = None
    st.session_state.pending_allocations = None
    st.session_state.fomo_resolved_rounds = []
    st.session_state.alloc_history = []
    st.session_state.round_audit = []
    st.session_state.short_asset_key = None
    st.session_state.short_pct = 0
    st.session_state.black_market_shield_key = None
    st.session_state.macro_intel_next = False
    st.session_state.round_bollinger_unlocked = int(st.session_state.get("city_upgrades", {}).get("quant", 0)) >= 1
    st.session_state.fake_rumors_dodged = 0
    st.session_state.rounds_lost_count = 0
    st.session_state.active_drawer = None
    st.session_state.npc_msg = (
        f"Tiến lên nào <span class='hl-orange'>{p_name}</span>! Mã trận đấu của bạn là <span class='hl-blue'>{seed_code}</span>. "
        f"Nhớ soi kỹ <span class='hl-blue'>Biểu đồ + Phân tích TA/FA</span> của 5 kênh để chinh phục mục tiêu lãi <span class='hl-green'>+{fmt_tr(cfg['target_profit'])}</span> nhé!"
    )
    st.session_state.history = [{
        "Vòng": 0,
        "Tổng vốn (triệu)": round(capital / 1_000_000, 2),
        "Mục tiêu (triệu)": round((capital + cfg["target_profit"]) / 1_000_000, 2)
    }]
    for asset in ASSETS_CONFIG:
        st.session_state[f"alloc_{asset['key']}"] = asset["default_pct"]
    trigger_sfx("confirm")
    st.session_state.stage = "playing"

# Kích hoạt mã thách đấu sau khi hàm khởi tạo trận đã sẵn sàng.
if st.session_state.get("pending_deep_link") and st.session_state.stage not in ("cinematic_intro", "enter_name"):
    _link = st.session_state.pop("pending_deep_link")
    start_new_game(_link["mode"], _link["seed"])


def resolve_trading_order_return(ret_rate, order_type, trigger_pct=10):
    """Áp dụng lệnh giao dịch mô phỏng cho một mức sinh lời của vòng hiện tại."""
    rate = float(ret_rate)
    trigger = max(0.01, min(0.40, float(trigger_pct) / 100.0))
    if order_type == "Limit Buy":
        if rate <= -trigger:
            filled_return = ((1.0 + rate) / max(0.01, (1.0 - trigger))) - 1.0
            return filled_return, "Đã khớp Limit Buy", f"🎯 Limit Buy khớp tại -{trigger*100:.0f}%"
        return 0.0, "Không khớp • giữ tiền mặt", "⏳ Limit Buy chưa khớp • giữ tiền mặt"
    if order_type == "Stop Loss":
        if rate <= -trigger:
            return -trigger, "Đã kích hoạt Stop Loss", f"🛑 Stop Loss tại -{trigger*100:.0f}%"
        return rate, "Chưa chạm Stop Loss", ""
    if order_type == "Take Profit":
        if rate >= trigger:
            return trigger, "Đã kích hoạt Take Profit", f"💰 Take Profit tại +{trigger*100:.0f}%"
        return rate, "Chưa chạm Take Profit", ""
    return rate, "Đã khớp Market Order", "⚡ Market Order"


def execute_round_settlement(allocations, fomo_choice=None):
    track_round_allocation(allocations)
    p_name = st.session_state.player_name
    cur_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    target_profit = st.session_state.target_profit
    eq = st.session_state.equipped_accessories

    st.session_state.alloc_history.append(dict(allocations))

    top_asset_key = max(allocations.keys(), key=lambda x: allocations[x])
    active_card = st.session_state.active_card
    outcomes = st.session_state.pre_rolled_outcomes
    fomo_cfg = st.session_state.current_fomo
    rumor = st.session_state.current_rumor
    active_order = st.session_state.get("round_order") or None
    order_result = {"status": "Không đặt lệnh", "asset_key": None, "type": None}
    faction_id = st.session_state.get("faction_id", "")
    faction_effect = FACTION_CONFIG.get(faction_id, {}).get("effect")
    market_manipulation = st.session_state.get("scenario", {}).get("market_manipulation") or None

    # Các Rival quyết toán trên cùng bảng biến động của vòng, không hưởng nội tại của người chơi.
    update_rivals_for_round()

    round_results = []
    new_capital = 0.0
    risky_keys = {"stocks", "tech", "crypto"}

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

        ret_rate = float(outcomes[k]["ret_rate"])
        tags = []

        # Lợi thế phe phái: nhỏ, có giới hạn và có phong cách/đánh đổi riêng.
        if faction_effect == "quant_shield" and market_manipulation and market_manipulation.get("target_key") == k:
            manipulation_impact = float(market_manipulation.get("impact", 0.0))
            ret_rate -= manipulation_impact * 0.25
            tags.append("🧠 Quant Shield")
        elif faction_effect == "safe_loss_damp" and k in ("bonds", "gold") and ret_rate < 0:
            ret_rate *= 0.90
            tags.append("🥇 Safe Shield")
        elif faction_effect == "risk_amplifier" and k in ("tech", "crypto"):
            ret_rate *= 1.07
            tags.append("🪙 Rebel Volatility")
        elif faction_effect == "portfolio_loss_damp" and ret_rate < 0:
            ret_rate *= 0.95
            tags.append("🏦 Stability Buffer")

        # Đặc quyền chợ đen: một tài sản được bảo vệ khỏi lợi suất âm ở vòng kế tiếp.
        if st.session_state.get("black_market_shield_key") == k and ret_rate < 0:
            ret_rate = 0.0
            tags.append("🔒Khóa giảm giá")

        if "tophat" in eq and k == "bonds":
            ret_rate += 0.015
            tags.append("🎩+1.5%")

        if "crown" in eq and k == top_asset_key and ret_rate > 0:
            ret_rate += 0.03
            tags.append("👑+3%")

        if "founder_aura" in eq and k in risky_keys:
            ret_rate += 0.02
            tags.append("🌟+2%")

        if active_card == "leverage" and k == top_asset_key:
            ret_rate = ret_rate * 1.5
            tags.append("⚡x1.5")

        if fomo_choice == "A" and k in risky_keys:
            ret_rate = ret_rate * fomo_cfg["risk_mult_a"]
            tags.append("🔥Gồng FOMO")
        elif fomo_choice == "B" and k in risky_keys:
            if ret_rate < 0:
                ret_rate = ret_rate * fomo_cfg["loss_damp_b"]
            else:
                ret_rate = ret_rate * fomo_cfg["gain_damp_b"]
            tags.append("🧊Cắt/Chốt")

        # TRADING ORDER SYSTEM: thực hiện sau khi đã áp dụng cú sốc, nội tại và FOMO.
        if active_order and active_order.get("asset_key") == k and int(active_order.get("round", -1)) == int(st.session_state.current_round):
            order_type = active_order.get("type", "Market Order")
            ret_rate, order_status, order_tag = resolve_trading_order_return(
                ret_rate, order_type, active_order.get("trigger_pct", 10)
            )
            order_result.update({"asset_key": k, "type": order_type, "status": order_status})
            if order_tag:
                tags.append(order_tag)

        end_val = max(0.0, invested * (1 + ret_rate))
        pnl = end_val - invested
        new_capital += end_val

        tag_suffix = f" ({' • '.join(tags)})" if tags else ""
        round_results.append({
            "Danh mục": asset["name"] + tag_suffix,
            "Tỷ trọng": f"{pct}%",
            "Vốn đặt": invested,
            "Biến động": ret_rate * 100,
            "Lời / Lỗ": pnl
        })

    if active_order:
        if order_result.get("asset_key") is None:
            order_result = {"status": "Không có tỷ trọng để thực hiện lệnh", "asset_key": active_order.get("asset_key"), "type": active_order.get("type")}
        order_result["round"] = int(st.session_state.current_round)
        order_result["asset_name"] = next((a["short_name"] for a in ASSETS_CONFIG if a["key"] == order_result.get("asset_key")), "")
        st.session_state.last_round_order_result = dict(order_result)
        round_results.append({
            "Danh mục": f"📑 Trading Order • {order_result.get('type', 'Lệnh')}",
            "Tỷ trọng": order_result.get("status", ""),
            "Vốn đặt": 0,
            "Biến động": 0.0,
            "Lời / Lỗ": 0
        })
        st.session_state.round_order = None

    if "jetpack" in eq and new_capital < cur_cap:
        jetpack_saved = (cur_cap - new_capital) * 0.20
        new_capital += jetpack_saved
        round_results.append({
            "Danh mục": "🚀 Nội Tại Tên Lửa Phản Lực",
            "Tỷ trọng": "Giảm chấn 20%",
            "Vốn đặt": cur_cap,
            "Biến động": 0.0,
            "Lời / Lỗ": jetpack_saved
        })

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

    # Bán khống chỉ mở ở chế độ Khó và mỗi vòng tối đa một tài sản.
    short_key = st.session_state.get("short_asset_key") if st.session_state.diff_key == "hard" else None
    short_pct = max(0, min(20, int(st.session_state.get("short_pct", 0)))) if short_key else 0
    short_pnl = 0.0
    if short_key in outcomes and short_pct > 0:
        short_notional = cur_cap * short_pct / 100.0
        short_pnl = max(-short_notional, short_notional * (-outcomes[short_key]["ret_rate"]))
        new_capital += short_pnl
        short_asset = next(a for a in ASSETS_CONFIG if a["key"] == short_key)
        round_results.append({
            "Danh mục": f"📉 Bán khống {short_asset['short_name']}",
            "Tỷ trọng": f"{short_pct}% vốn danh nghĩa",
            "Vốn đặt": short_notional,
            "Biến động": -outcomes[short_key]["ret_rate"] * 100,
            "Lời / Lỗ": short_pnl
        })

    # Phòng hộ chéo: hai nhóm nghịch biến cùng có tỷ trọng trong phiên biến động mạnh.
    hedge_pairs = [("gold", "stocks"), ("bonds", "crypto")]
    hedge_pair = next((pair for pair in hedge_pairs if allocations.get(pair[0], 0) >= 10 and allocations.get(pair[1], 0) >= 10), None)
    max_volatility = max(abs(v["ret_rate"]) for v in outcomes.values())
    hedge_saved = 0.0
    hedge_triggered = bool(hedge_pair and max_volatility >= 0.15 and new_capital < cur_cap)
    if hedge_triggered:
        hedge_saved = (cur_cap - new_capital) * 0.25
        new_capital += hedge_saved
        mint_fincoin(st.session_state.player_name, 3, "Thưởng kích hoạt Danh Mục Phòng Hộ")
        round_results.append({
            "Danh mục": "🧩 Danh Mục Phòng Hộ (giảm 25% lỗ)",
            "Tỷ trọng": f"{hedge_pair[0]} + {hedge_pair[1]}",
            "Vốn đặt": cur_cap,
            "Biến động": 0.0,
            "Lời / Lỗ": hedge_saved
        })
        save_player_profile()

    # Xóa hiệu lực bảo vệ một vòng sau khi đã quyết toán.
    st.session_state.black_market_shield_key = None
    round_pnl = new_capital - cur_cap
    if round_pnl < 0:
        st.session_state.rounds_lost_count += 1

    audit_alloc_score = sum(
        allocations.get(a["key"], 0) * (st.session_state.round_analytics[a["key"]]["score"] - 50) / 50
        for a in ASSETS_CONFIG
    ) / 100.0
    st.session_state.round_audit.append({
        "round": st.session_state.current_round,
        "pnl": round_pnl,
        "allocations": dict(allocations),
        "outcomes": {k: v["ret_rate"] for k, v in outcomes.items()},
        "analytics": {k: {"score": st.session_state.round_analytics[k]["score"], "rsi": st.session_state.round_analytics[k]["rsi"], "ma_signal": st.session_state.round_analytics[k]["ma_signal"]} for k in outcomes},
        "fomo_choice": fomo_choice,
        "rumor_fake": not rumor["is_real"],
        "rumor_target": rumor["target_key"],
        "short_key": short_key,
        "short_pct": short_pct,
        "hedge_triggered": hedge_triggered,
        "alignment": audit_alloc_score,
        "scenario": st.session_state.scenario.get("phase", ""),
        "world_event": (st.session_state.scenario.get("world_event") or {}).get("id"),
        "market_manipulation": (st.session_state.scenario.get("market_manipulation") or {}).get("id"),
        "trade_order": dict(order_result) if order_result else None,
        "faction_id": faction_id,
    })
    st.session_state.short_asset_key = None
    st.session_state.short_pct = 0

    if not rumor["is_real"]:
        tk = rumor["target_key"]
        actual_up = outcomes[tk]["ret_rate"] > 0
        if (not actual_up and allocations[tk] <= 15) or (actual_up and allocations[tk] >= 25):
            st.session_state.fake_rumors_dodged += 1
            if st.session_state.fake_rumors_dodged >= 3:
                unlock_achievement("sharp_eye")

    if fomo_choice == "A" and (round_pnl / max(1, cur_cap)) >= 0.25:
        unlock_achievement("steel_heart")

    rumor_actual_rate = outcomes[rumor["target_key"]]["ret_rate"] * 100
    verdict_badge = "✅ TIN THẬT (ALPHA)" if rumor["is_real"] else "🚨 BẪY ÚP BÔ (FAKE NEWS)"
    st.session_state.last_rumor_verdict = (
        f"📡 Tin đồn về <b>{rumor['target_name']}</b>: <b>{verdict_badge}</b> "
        f"(Thực tế biến động: <b>{rumor_actual_rate:+.1f}%</b>)"
    )

    # CẬP NHẬT GAME JUICE (CUỘN SỐ DƯ, PHÁO GIẤY NEON HOẶC RUNG MÀN HÌNH 200MS)
    st.session_state.prev_capital = cur_cap
    st.session_state.current_capital = new_capital
    st.session_state.juice_nonce += 1
    if round_pnl < 0:
        st.session_state.juice_effect = "shake"
    elif new_capital > st.session_state.best_milestone:
        st.session_state.best_milestone = new_capital
        st.session_state.juice_effect = "confetti"
    else:
        st.session_state.juice_effect = None

    new_profit = new_capital - init_cap
    st.session_state.last_round_results = round_results
    st.session_state.active_card = None
    st.session_state.intel_tip = None
    st.session_state.pending_allocations = None
    st.session_state.history.append({
        "Vòng": st.session_state.current_round,
        "Tổng vốn (triệu)": round(new_capital / 1_000_000, 2),
        "Mục tiêu (triệu)": round((init_cap + target_profit) / 1_000_000, 2)
    })

    if st.session_state.current_round >= st.session_state.max_rounds or new_capital <= init_cap * 0.05:
        is_win_end = new_profit >= target_profit
        if is_win_end:
            st.session_state.juice_effect = "confetti"
        trigger_sfx("victory" if is_win_end else "gameover")
        st.session_state.stage = "gameover"
        if shield_saved > 0:
            trigger_sfx("win")
            queue_fx("shield", label=f"+{fmt_vnd(shield_saved)}", sublabel="KHIÊN VỐN KÍCH HOẠT")
            st.session_state.world_mood = "neutral"
            st.session_state.npc_mood = "npc_cheer"
            st.session_state.npc_msg = (
            f"Hú hồn chưa <span class='hl-orange'>{p_name}</span>! ..."
            )
        elif round_pnl >= 0:
            trigger_sfx("win")
            st.session_state.world_mood = "bull"
            if new_profit >= target_profit:
                queue_fx("jackpot", label=f"+{fmt_vnd(round_pnl)}", sublabel="VƯỢT CHỈ TIÊU LÃI!")
                st.session_state.npc_mood = "npc_rich"
                st.session_state.npc_msg = (
                    f"Đỉnh quá <span class='hl-orange'>{p_name}</span> ơi! ..."
            )
            else:
                queue_fx("win", label=f"+{fmt_vnd(round_pnl)}", sublabel="LÃI VÒNG VỪA RỒI")
                st.session_state.npc_mood = "npc_cheer"
                st.session_state.npc_msg = (
                    f"Cố lên <span class='hl-orange'>{p_name}</span>! ..."
            )
        else:
            trigger_sfx("lose")
            queue_fx("lose", label=f"{fmt_vnd(round_pnl)}", sublabel="THỊ TRƯỜNG QUAY XE")
            st.session_state.world_mood = "bear"
            st.session_state.npc_mood = "npc_sad"
            st.session_state.npc_msg = (
                f"Huhu <span class='hl-orange'>{p_name}</span> ơi... ..."
            )
        st.rerun()
    else:
        st.session_state.current_round += 1
        next_scen, next_out, next_rum, next_fomo, next_analytics = generate_round_bundle(
            st.session_state.seed_code,
            st.session_state.current_round,
            quant_level=st.session_state.get("city_upgrades", {}).get("quant", 0),
            cycle_offset=st.session_state.get("cycle_offset", 0)
        )
        st.session_state.scenario = next_scen
        st.session_state.pre_rolled_outcomes = next_out
        st.session_state.current_rumor = next_rum
        st.session_state.current_fomo = next_fomo
        st.session_state.round_analytics = next_analytics
        st.session_state.stage = "black_market" if st.session_state.current_round == 4 else "playing"

        if shield_saved > 0:
            trigger_sfx("win")
            queue_sfx("win")
            st.session_state.world_mood = "neutral"
            st.session_state.npc_mood = "npc_cheer"
            st.session_state.npc_msg = (
                f"Hú hồn chưa <span class='hl-orange'>{p_name}</span>! <span class='hl-blue'>Thẻ Bảo Hiểm Vốn</span> vừa cứu bạn khỏi cú sập nặng và hoàn lại "
                f"<span class='hl-green'>+{fmt_vnd(shield_saved)}</span>! Sẵn sàng cho vòng {st.session_state.current_round} nào!"
            )
        elif round_pnl >= 0:
            trigger_sfx("win")
            queue_sfx("win")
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
            trigger_sfx("lose")
            queue_sfx("lose")
            st.session_state.world_mood = "bear"
            st.session_state.npc_mood = "npc_sad"
            st.session_state.npc_msg = (
                f"Huhu <span class='hl-orange'>{p_name}</span> ơi... Thị trường vừa quay xe khiến bạn lỗ <span class='hl-red'>{fmt_vnd(round_pnl)}</span> ở vòng trước. "
                f"Đừng nản lòng nha, điều chỉnh lại tỷ trọng để lội ngược dòng ở vòng {st.session_state.current_round} nào!"
            )
        st.rerun()

# --- XÁC ĐỊNH KHẨU VỊ RỦI RO ĐỂ ĐÔ THỊ 3D BIẾN HÌNH THEO DANH MỤC ---
safe_alloc = st.session_state.get("alloc_bonds", 30) + st.session_state.get("alloc_gold", 25)
risky_alloc = st.session_state.get("alloc_tech", 10) + st.session_state.get("alloc_crypto", 10)
if st.session_state.stage in ("playing", "fomo_event", "black_market"):
    if risky_alloc >= 50:
        current_risk_appetite = "risky"
    elif safe_alloc >= 60:
        current_risk_appetite = "safe"
    else:
        current_risk_appetite = "balanced"
else:
    current_risk_appetite = "balanced"

# --- LUÔN RENDER NỀN ĐÔ THỊ CYBERPUNK 3D, ÂM THANH & HIỆU ỨNG SCREEN JUICE ---
growth_ratio = st.session_state.current_capital / max(1, st.session_state.initial_capital)
render_fullscreen_cyberpunk_city(
    mood_state=st.session_state.world_mood,
    growth_ratio=growth_ratio,
    risk_appetite=current_risk_appetite
)
render_cyber_sound_engine(
    sound_enabled=st.session_state.sound_enabled,
    sfx_event=st.session_state.sfx_event
)
trigger_screen_juice(
    effect=st.session_state.juice_effect,
    trigger_id=f"screen_juice_{st.session_state.match_counter}_{st.session_state.juice_nonce}"
)

# --- DẢI TICKER TIN TỨC TRÊN CÙNG THEO TRẠNG THÁI GAME ---
if st.session_state.stage in ("playing", "fomo_event", "black_market"):
    scen_now = st.session_state.scenario
    sh = scen_now["prob_shift"]
    ticker_items = [
        {"label": f"VÒNG {st.session_state.current_round}/{st.session_state.max_rounds}", "value": scen_now["headline"].replace("📰 ", ""), "trend": "news"},
        {"label": "WORLD EVENT", "value": (scen_now.get("world_event") or {}).get("title", "Không có sự kiện đặc biệt"), "trend": "news"},
        {"label": "TRÁI PHIẾU", "value": f"{sh.get('bonds', 0)*100:+.0f}%", "trend": "up" if sh.get("bonds", 0) >= 0 else "down"},
        {"label": "VÀNG SJC", "value": f"{sh.get('gold', 0)*100:+.0f}%", "trend": "up" if sh.get("gold", 0) >= 0 else "down"},
        {"label": "VN30", "value": f"{sh.get('stocks', 0)*100:+.0f}%", "trend": "up" if sh.get("stocks", 0) >= 0 else "down"},
        {"label": "TECH/AI", "value": f"{sh.get('tech', 0)*100:+.0f}%", "trend": "up" if sh.get("tech", 0) >= 0 else "down"},
        {"label": "CRYPTO", "value": f"{sh.get('crypto', 0)*100:+.0f}%", "trend": "up" if sh.get("crypto", 0) >= 0 else "down"},
    ]
elif st.session_state.stage == "gameover":
    end_roi = ((st.session_state.current_capital - st.session_state.initial_capital) / max(1, st.session_state.initial_capital)) * 100
    ticker_items = [
        {"label": "FIN-CITY 2077", "value": f"TỔNG KẾT TRẬN {st.session_state.seed_code}", "trend": "news"},
        {"label": "TỔNG VỐN", "value": fmt_tr(st.session_state.current_capital), "trend": "up" if end_roi >= 0 else "down"},
        {"label": "ROI", "value": f"{end_roi:+.1f}%", "trend": "up" if end_roi >= 0 else "down"},
        {"label": "THƯỞNG", "value": f"+{st.session_state.get('last_earned_fc', 10)} FC", "trend": "up"},
    ]
else:
    ticker_items = [
        {"label": "FIN-CITY 2077", "value": "ĐÔ THỊ TÀI CHÍNH 3D ĐÃ MỞ CỔNG GIAO DỊCH", "trend": "news"},
        {"label": "TRÁI PHIẾU", "value": "+4.5%", "trend": "up"},
        {"label": "VÀNG SJC", "value": "+6.2%", "trend": "up"},
        {"label": "VN30", "value": "+8.4%", "trend": "up"},
        {"label": "TECH/AI", "value": "+14.0%", "trend": "up"},
        {"label": "CRYPTO", "value": "-11.5%", "trend": "down"},
    ]
render_market_ticker(ticker_items)
inject_cyber_design_system()
render_server_announcement()
render_ai_chatbot()
# ==============================================================================
# THANH TIỆN ÍCH TRÊN CÙNG (ÂM THANH + CỬA HÀNG + THÀNH TỰU + BXH)
# ==============================================================================
sound_btn_label = "🔊 Tiếng: Bật" if st.session_state.sound_enabled else "🔇 Tiếng: Tắt"

if st.session_state.stage == "enter_name":
    _, snd_col = st.columns([3.2, 1.1])
    with snd_col:
        if st.button(sound_btn_label, key="btn_snd_welcome", use_container_width=True):
            st.session_state.sound_enabled = not st.session_state.sound_enabled
            if st.session_state.sound_enabled:
                trigger_sfx("click")
            st.rerun()
else:
    eq_items = [a for a in SHOP_ACCESSORIES if a["id"] in st.session_state.equipped_accessories]
    vip_html = (
        f" <span class='vip-tag'>🌟 {st.session_state.vip_badge_title}</span>"
        if st.session_state.get("vip_badge_title") else ""
    )
    seed_html = (
        f" &nbsp;•&nbsp; <span class='seed-badge'>⚔️ {st.session_state.seed_code}</span>"
        if st.session_state.stage in ("playing", "fomo_event", "gameover") else ""
    )
    refresh_fincoin_wallet_session()
    wallet_top = get_fincoin_wallet(st.session_state.player_name)
    avatar_cfg_top = st.session_state.get("avatar_config", {"icon": "🐱", "theme": "Cyan", "title": "Cư dân mới"})
    avatar_icon_top = avatar_cfg_top.get("icon", "🐱")
    avatar_color_top = AVATAR_THEMES.get(avatar_cfg_top.get("theme", "Cyan"), AVATAR_THEMES["Cyan"])
    avatar_title_top = avatar_cfg_top.get("title", "Cư dân mới")
    faction_top = FACTION_CONFIG.get(st.session_state.get("faction_id", ""), {})
    faction_html_top = f" &nbsp;•&nbsp; <span style='color:#FBBF24;font-size:11px;font-weight:800'>{html.escape(faction_top.get('name',''))}</span>" if faction_top else ""
    safe_player_name_top = html.escape(str(st.session_state.player_name))
    safe_avatar_title_top = html.escape(str(avatar_title_top))
    st.markdown(
        f"<div class='top-status-bar'>"
        f"<div><span style='font-size:20px'>{avatar_icon_top}</span> <b>{safe_player_name_top}</b> <span style='color:{avatar_color_top};font-size:11px;font-weight:800'>• {safe_avatar_title_top}</span>{faction_html_top}{vip_html}{seed_html}</div>"
        f"<div class='coin-pill'>🪙 Ví: {int(wallet_top.get('balance_fc', 0)):,} FC &nbsp;·&nbsp; {int(wallet_top.get('balance_credits', 0)):,} CR</div>"
        f"</div>",
        unsafe_allow_html=True
    )

    if eq_items:
        passive_texts = " &nbsp;|&nbsp; ".join(f"<b>{it['passive_short']}</b>" for it in eq_items)
        st.markdown(
            f"<div class='passive-bar'>⚡ <b>Nội tại Mèo Fin đang kích hoạt:</b> {passive_texts}</div>",
            unsafe_allow_html=True
        )

    nav1, nav2, nav3, nav4, nav5, nav6, nav7, nav8 = st.columns(8)
    with nav1:
        if st.button(sound_btn_label, key="btn_snd_top", use_container_width=True):
            st.session_state.sound_enabled = not st.session_state.sound_enabled
            if st.session_state.sound_enabled:
                trigger_sfx("click")
            st.rerun()
    with nav2:
        shop_label = "✖️ Đóng Shop" if st.session_state.active_drawer == "shop" else "🛍️ Shop"
        if st.button(shop_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "shop" else "shop"
            st.rerun()
    with nav3:
        ach_count = len(st.session_state.unlocked_achievements)
        ach_total = len(ACHIEVEMENTS_CONFIG)
        ach_label = "✖️ Đóng" if st.session_state.active_drawer == "achievements" else f"🏅 Thành tựu ({ach_count}/{ach_total})"
        if st.button(ach_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "achievements" else "achievements"
            st.rerun()
    with nav4:
        lb_label = "✖️ Đóng BXH" if st.session_state.active_drawer == "leaderboard" else "🏆 BXH"
        if st.button(lb_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "leaderboard" else "leaderboard"
            st.rerun()
    with nav5:
        city_label = "✖️ Đóng Thành phố" if st.session_state.active_drawer == "city" else "🏙️ FIN-CITY"
        if st.button(city_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "city" else "city"
            st.rerun()
    with nav6:
        avatar_label = "✖️ Đóng Nhân vật" if st.session_state.active_drawer == "character" else "🧑 Nhân vật"
        if st.button(avatar_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "character" else "character"
            st.rerun()
    with nav7:
        community_label = "✖️ Đóng Cộng đồng" if st.session_state.active_drawer == "community" else "🌐 Cộng đồng"
        if st.button(community_label, use_container_width=True):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "community" else "community"
            st.rerun()
    with nav8:
        finex_label = "✖️ Đóng FIN-EX" if st.session_state.active_drawer == "finex" else "📈 FIN-EX"
        if st.button(finex_label, use_container_width=True, type="primary" if st.session_state.active_drawer == "finex" else "secondary"):
            st.session_state.active_drawer = None if st.session_state.active_drawer == "finex" else "finex"
            st.rerun()

# --- THÔNG BÁO MỞ KHÓA THÀNH TỰU MỚI (NẾU CÓ) ---
if st.session_state.achievement_notifications:
    for note in st.session_state.achievement_notifications:
        st.markdown(f"<div class='ach-toast'>🎉 {note}</div>", unsafe_allow_html=True)
    st.session_state.achievement_notifications = []

# --- NGĂN KÉO CỬA HÀNG PHỤ KIỆN CÓ NỘI TẠI CHO MÈO FIN ---
if st.session_state.active_drawer == "shop":
    with st.container(border=True):
        st.subheader(f"🛍️ Cửa Hàng Trang Bị Mèo Fin ({st.session_state.fin_coins} 🪙 FC)")
        st.caption("Mỗi trang bị đều mang Nội Tại (Passive Skill) hỗ trợ trực tiếp trong trận đấu!")
        visible_items = [
            it for it in SHOP_ACCESSORIES
            if not it.get("exclusive") or it["id"] in st.session_state.owned_accessories
        ]
        s_cols = st.columns(3)
        for idx, item in enumerate(visible_items):
            with s_cols[idx % 3]:
                with st.container(border=True):
                    st.markdown(f"**{item['name']}**")
                    st.markdown(f"<span style='color:#38BDF8; font-size:12.5px; font-weight:800;'>{item['passive_short']}</span>", unsafe_allow_html=True)
                    st.caption(item["desc"])
                    owned = item["id"] in st.session_state.owned_accessories
                    equipped = item["id"] in st.session_state.equipped_accessories

                    if not owned:
                        shop_discount = max(0.70, 1.0 - 0.10 * int(st.session_state.get("city_upgrades", {}).get("exchange", 0)))
                        effective_price = int(round(item["price"] * shop_discount))
                        can_buy = st.session_state.fin_coins >= effective_price
                        if st.button(
                            f"Mua • {effective_price} 🪙",
                            key=f"buy_{item['id']}",
                            type="primary" if can_buy else "secondary",
                            disabled=not can_buy,
                            use_container_width=True
                        ):
                            if not spend_fincoin(st.session_state.player_name, effective_price, f"Mua phụ kiện: {item['name']}"):
                                st.error("Không thể trừ FC từ ví. Vui lòng thử lại.")
                                st.stop()
                            st.session_state.owned_accessories.append(item["id"])
                            for other in SHOP_ACCESSORIES:
                                if other["slot"] == item["slot"] and other["id"] in st.session_state.equipped_accessories:
                                    st.session_state.equipped_accessories.remove(other["id"])
                            st.session_state.equipped_accessories.append(item["id"])
                            if len(st.session_state.owned_accessories) >= 3:
                                unlock_achievement("collector")
                            save_player_profile()
                            trigger_sfx("coin")
                            st.rerun()
                    else:
                        if equipped:
                            if st.button("✅ Đang trang bị (Tháo)", key=f"unequip_{item['id']}", use_container_width=True):
                                st.session_state.equipped_accessories.remove(item["id"])
                                save_player_profile()
                                st.rerun()
                        else:
                            if st.button("👕 Trang bị ngay", key=f"equip_{item['id']}", type="primary", use_container_width=True):
                                for other in SHOP_ACCESSORIES:
                                    if other["slot"] == item["slot"] and other["id"] in st.session_state.equipped_accessories:
                                        st.session_state.equipped_accessories.remove(other["id"])
                                st.session_state.equipped_accessories.append(item["id"])
                                save_player_profile()
                                trigger_sfx("coin")
                                st.rerun()

# --- TÙY CHỈNH NHÂN VẬT: AVATAR, MÀU CHỦ ĐỀ, DANH HIỆU ---
if st.session_state.active_drawer == "character":
    with st.container(border=True):
        st.subheader("🧑 CHARACTER CUSTOMIZATION • HỒ SƠ CƯ DÂN")
        avatar_cfg = st.session_state.get("avatar_config", {"icon": "🐱", "theme": "Cyan", "title": "Cư dân mới"})
        av_col, options_col = st.columns([1, 2])
        with av_col:
            chosen_icon = avatar_cfg.get("icon", "🐱")
            chosen_theme = avatar_cfg.get("theme", "Cyan")
            chosen_title = avatar_cfg.get("title", "Cư dân mới")
            chosen_color = AVATAR_THEMES.get(chosen_theme, AVATAR_THEMES["Cyan"])
            safe_preview_name = html.escape(str(st.session_state.player_name))
            safe_preview_title = html.escape(str(chosen_title))
            st.markdown(
                f"<div style='text-align:center;padding:22px 10px;border:2px solid {chosen_color};border-radius:18px;background:linear-gradient(145deg,rgba(15,23,42,.95),rgba(30,41,59,.72));'>"
                f"<div style='font-size:64px'>{chosen_icon}</div><div style='font-size:18px;font-weight:900;color:{chosen_color}'>{safe_preview_name}</div>"
                f"<div style='color:#CBD5E1;font-size:12px'>{safe_preview_title}</div><div style='color:#94A3B8;font-size:11px;margin-top:5px'>FIN-CITY RESIDENT CARD</div></div>",
                unsafe_allow_html=True
            )
        with options_col:
            icon_options = list(AVATAR_OPTIONS.keys())
            icon_labels = {icon: f"{icon}  {label}" for icon, label in AVATAR_OPTIONS.items()}
            current_icon = avatar_cfg.get("icon", "🐱") if avatar_cfg.get("icon", "🐱") in icon_options else "🐱"
            new_icon = st.selectbox("Avatar", icon_options, index=icon_options.index(current_icon), format_func=lambda x: icon_labels[x], key="custom_avatar_icon")
            theme_names = list(AVATAR_THEMES.keys())
            current_theme = avatar_cfg.get("theme", "Cyan") if avatar_cfg.get("theme", "Cyan") in theme_names else "Cyan"
            new_theme = st.selectbox("Màu nhận diện", theme_names, index=theme_names.index(current_theme), key="custom_avatar_theme")
            title_names = PLAYER_TITLE_OPTIONS
            current_title = avatar_cfg.get("title", "Cư dân mới") if avatar_cfg.get("title", "Cư dân mới") in title_names else "Cư dân mới"
            new_title = st.selectbox("Danh hiệu hiển thị", title_names, index=title_names.index(current_title), key="custom_avatar_title")
            if st.button("💾 LƯU NGOẠI HÌNH NHÂN VẬT", type="primary", use_container_width=True):
                st.session_state.avatar_config = {"icon": new_icon, "theme": new_theme, "title": new_title}
                save_player_profile()
                st.success("Đã lưu ngoại hình nhân vật vào hồ sơ cư dân.")
                st.rerun()
        st.caption("Avatar, màu chủ đề và danh hiệu chỉ mang tính thẩm mỹ; không làm tăng lợi suất hoặc tạo lợi thế trong gameplay. Trang bị trong Shop vẫn giữ nội tại riêng như hiện tại.")

# --- CỘNG ĐỒNG CƯ DÂN: BẢNG TIN, CÂU LẠC BỘ, THẢO LUẬN ---
if st.session_state.active_drawer == "community":
    with st.container(border=True):
        st.subheader("🌐 FIN-CITY COMMUNITY • QUẢNG TRƯỜNG CƯ DÂN")
        st.caption("Chia sẻ chiến thuật, thảo luận thị trường mô phỏng và lập câu lạc bộ cùng người chơi khác.")
        if st.session_state.get("community_notice"):
            st.info(st.session_state.pop("community_notice"))
        community_tabs = st.tabs(["📣 Bảng tin chung", "🏴 Câu lạc bộ", "✍️ Đăng bài"])
        with community_tabs[0]:
            st.markdown("#### Thảo luận công khai")
            posts = community_list_posts(None, 25)
            if not posts:
                st.info("Chưa có bài viết nào. Hãy đăng bài đầu tiên tại tab Đăng bài!")
            for post in posts:
                with st.container(border=True):
                    st.markdown(f"**{post['player_name']}**  ·  `{post['created_at']}`")
                    st.write(post["body"])
                    like_col, comment_col = st.columns([1, 3])
                    with like_col:
                        if st.button(f"❤️ {post['likes']} Thích", key=f"community_like_{post['id']}"):
                            community_like_post(post["id"], st.session_state.player_name)
                            st.rerun()
                    with comment_col:
                        with st.expander("💬 Bình luận"):
                            comments = community_get_comments(post["id"], 8)
                            for comment in comments:
                                st.caption(f"{comment['player_name']}: {comment['body']}")
                            with st.form(f"community_comment_form_{post['id']}"):
                                comment_text = st.text_input("Viết bình luận", max_chars=250, key=f"community_comment_text_{post['id']}")
                                if st.form_submit_button("Gửi bình luận"):
                                    ok, msg = community_add_comment(post["id"], st.session_state.player_name, comment_text)
                                    st.session_state.community_notice = msg
                                    st.rerun()
        with community_tabs[1]:
            st.markdown("#### Khám phá và tham gia câu lạc bộ")
            clubs = community_list_clubs(st.session_state.player_name)
            with st.form("community_create_club_form"):
                new_club_name = st.text_input("Tên câu lạc bộ", max_chars=32, placeholder="Ví dụ: Quant Traders Saigon")
                new_club_desc = st.text_input("Mô tả", max_chars=180, placeholder="Chia sẻ chiến thuật, học phân tích...")
                create_club_submit = st.form_submit_button("➕ Tạo câu lạc bộ")
            if create_club_submit:
                ok, msg = community_create_club(new_club_name, new_club_desc, st.session_state.player_name)
                st.session_state.community_notice = msg
                st.rerun()
            clubs = community_list_clubs(st.session_state.player_name)
            if clubs:
                club_labels = {int(c["id"]): f"{c['name']} • {c['members']} thành viên" for c in clubs}
                selected_club_id = st.selectbox("Chọn câu lạc bộ", list(club_labels.keys()), format_func=lambda x: club_labels[x], key="community_selected_club")
                selected_club = next(c for c in clubs if int(c["id"]) == int(selected_club_id))
                st.write(selected_club.get("description") or "Chưa có mô tả.")
                st.caption(f"Người sáng lập: {selected_club['created_by']} • {selected_club['members']} thành viên")
                if selected_club["is_member"]:
                    st.success("Bạn đã là thành viên của câu lạc bộ này.")
                    if st.button("🚪 Rời câu lạc bộ", key=f"leave_club_{selected_club_id}"):
                        ok, msg = community_leave_club(selected_club_id, st.session_state.player_name)
                        st.session_state.community_notice = msg
                        st.rerun()
                    st.markdown("##### Bài viết trong câu lạc bộ")
                    club_posts = community_list_posts(selected_club_id, 15)
                    if not club_posts:
                        st.caption("Chưa có bài đăng. Thành viên có thể đăng ở tab Đăng bài.")
                    for post in club_posts:
                        with st.container(border=True):
                            st.markdown(f"**{post['player_name']}** · `{post['created_at']}`")
                            st.write(post["body"])
                            if st.button(f"❤️ {post['likes']} Thích", key=f"community_club_like_{post['id']}"):
                                community_like_post(post["id"], st.session_state.player_name)
                                st.rerun()
                else:
                    if st.button("🤝 Tham gia câu lạc bộ", type="primary", key=f"join_club_{selected_club_id}"):
                        ok = community_join_club(selected_club_id, st.session_state.player_name)
                        st.session_state.community_notice = "Đã tham gia câu lạc bộ!" if ok else "Không thể tham gia lúc này."
                        st.rerun()
            else:
                st.info("Chưa có câu lạc bộ. Bạn có thể tạo câu lạc bộ đầu tiên.")
        with community_tabs[2]:
            st.markdown("#### Chia sẻ cùng cộng đồng")
            clubs = community_list_clubs(st.session_state.player_name)
            my_clubs = [c for c in clubs if c["is_member"]]
            post_targets = {"Bảng tin công khai": None}
            post_targets.update({f"CLB • {c['name']}": int(c["id"]) for c in my_clubs})
            with st.form("community_new_post_form"):
                post_target_label = st.selectbox("Đăng tại", list(post_targets.keys()))
                post_body = st.text_area("Nội dung (tối đa 500 ký tự)", max_chars=500, height=100, placeholder="Chia sẻ góc nhìn, chiến thuật hoặc bài học sau trận...")
                submit_post = st.form_submit_button("🚀 Đăng bài")
            if submit_post:
                ok, msg = community_create_post(post_body, st.session_state.player_name, post_targets[post_target_label])
                st.session_state.community_notice = msg
                st.rerun()
        st.caption("Lưu ý: tên cư dân hiện là biệt danh do người chơi tự nhập, chưa có xác thực tài khoản. Không chia sẻ mật khẩu, số điện thoại hoặc thông tin cá nhân. Cộng đồng hiện dùng SQLite của máy chủ; để hoạt động xuyên nhiều máy chủ cần dùng DB cloud như Supabase.")

# --- FIN-EX: SÀN GIAO DỊCH FINCOIN NỘI BỘ ---
if st.session_state.active_drawer == "finex":
    with st.container(border=True):
        st.subheader("📈 FIN-EX • FINCOIN INTERNAL EXCHANGE")
        st.caption("Thị trường FC/CR nội bộ FIN-CITY. Lệnh giới hạn khớp tự động theo ưu tiên giá–thời gian; không có nạp/rút tiền thật.")
        st.warning("Bản thử nghiệm: ví hiện gắn với biệt danh cư dân, chưa có xác thực tài khoản. Không dùng FC cho giao dịch có giá trị thật và chưa nên mở công khai trước khi bổ sung đăng nhập bảo mật.")
        if st.session_state.get("finex_notice"):
            notice = st.session_state.pop("finex_notice")
            (st.success if notice.get("ok") else st.warning)(notice.get("text", ""))
        refresh_fincoin_wallet_session()
        wallet = get_fincoin_wallet(st.session_state.player_name)
        economy = get_fincoin_economy()
        current_price = int(economy.get("last_price", FINCOIN_INITIAL_MARKET_PRICE))
        circulating = int(economy.get("circulating_supply", 0))
        hard_cap = int(economy.get("hard_cap", FINCOIN_HARD_CAP))
        minted = int(economy.get("minted_total", 0))
        burned = int(economy.get("burned_total", 0))

        stat_cols = st.columns(4)
        stat_cols[0].metric("Giá khớp gần nhất", f"{current_price:,} CR / FC")
        stat_cols[1].metric("Ví khả dụng", f"{int(wallet.get('balance_fc', 0)):,} FC")
        stat_cols[2].metric("Sức mua", f"{int(wallet.get('balance_credits', 0)):,} CR")
        stat_cols[3].metric("Giá trị giao dịch 24h", f"{int(economy.get('volume_24h', 0)):,} CR")

        ex_tabs = st.tabs(["📊 Thị trường", "🛒 Đặt lệnh", "📚 Sổ lệnh", "📋 Lệnh của tôi", "🧾 Lịch sử"])
        with ex_tabs[0]:
            supply_ratio = min(1.0, minted / max(1, hard_cap))
            st.markdown("#### 🪙 Tokenomics • Dynamic Economy + Hard Cap")
            st.progress(supply_ratio, text=f"Đã phát hành {minted:,} / {hard_cap:,} FC ({supply_ratio*100:.2f}%)")
            sup_cols = st.columns(3)
            sup_cols[0].metric("Nguồn cung lưu hành", f"{circulating:,} FC")
            sup_cols[1].metric("Đã tiêu hao / burn", f"{burned:,} FC")
            sup_cols[2].metric("CR phí giao dịch", f"{int(economy.get('treasury_credits', 0)):,} CR")
            trades = get_fincoin_trades(100)
            if trades:
                chart_rows = list(reversed(trades))
                df_fc = pd.DataFrame(chart_rows)
                df_fc["Phiên"] = range(1, len(df_fc) + 1)
                fig_fc = go.Figure()
                fig_fc.add_trace(go.Scatter(x=df_fc["Phiên"], y=df_fc["price"], mode="lines+markers", name="FC/CR", line=dict(color="#38BDF8", width=2.8), marker=dict(size=6)))
                fig_fc.update_layout(title="Lịch sử giá khớp FC/CR", xaxis_title="Giao dịch", yaxis_title="CR / FC", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.45)", font=dict(color="#F8FAFC"), height=300, margin=dict(l=12,r=12,t=45,b=12))
                st.plotly_chart(fig_fc, use_container_width=True, key="finex_price_history_chart")
            else:
                fig_fc = go.Figure()
                fig_fc.add_trace(go.Scatter(x=[1], y=[current_price], mode="markers+text", text=["Giá tham chiếu khởi tạo"], textposition="top center", name="Giá khởi tạo", marker=dict(size=12, color="#38BDF8")))
                fig_fc.update_layout(title="FC/CR • Chưa có giao dịch khớp", xaxis_title="Phiên", yaxis_title="CR / FC", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.45)", font=dict(color="#F8FAFC"), height=260, margin=dict(l=12,r=12,t=45,b=12))
                st.plotly_chart(fig_fc, use_container_width=True, key="finex_price_history_empty_chart")
            st.info("Giá tham chiếu 100 CR/FC chỉ dùng để điền sẵn biểu mẫu ban đầu. Giá thị trường thực tế được cập nhật theo giao dịch đã khớp; nếu chưa có lệnh đối ứng thì lệnh của bạn sẽ nằm chờ trong sổ lệnh.")
            st.caption("Hard Cap áp dụng cho tổng FC từng được phát hành. FC chuyển giữa người chơi không làm tăng nguồn cung; FC dùng ở Shop, Chợ Đen và nâng cấp công trình được ghi nhận là burn. FIN Credits (CR) chỉ là đơn vị định giá nội bộ, không phải tiền thật.")

        with ex_tabs[1]:
            st.markdown("#### Đặt lệnh giới hạn (Limit Order)")
            st.write(f"Số dư khả dụng: **{int(wallet.get('balance_fc', 0)):,} FC** · **{int(wallet.get('balance_credits', 0)):,} CR**")
            with st.form("finex_limit_order_form"):
                order_side_label = st.radio("Bạn muốn", ["Mua FC", "Bán FC"], horizontal=True)
                order_price = st.number_input("Giá đặt (CR cho 1 FC)", min_value=1, max_value=FINEX_MAX_ORDER_PRICE, value=max(1, min(FINEX_MAX_ORDER_PRICE, current_price)), step=1)
                order_qty = st.number_input("Khối lượng (FC)", min_value=1, max_value=FINEX_MAX_ORDER_QTY, value=10, step=1)
                preview_value = int(order_price) * int(order_qty)
                st.caption(f"Giá trị lệnh dự kiến: **{preview_value:,} CR**. Bên bán chịu phí 0,50% bằng CR trên giá trị khớp (tối thiểu 1 CR mỗi lần khớp).")
                submitted_order = st.form_submit_button("🚀 GỬI LỆNH LÊN FIN-EX", type="primary", use_container_width=True)
            if submitted_order:
                side_key = "buy" if order_side_label == "Mua FC" else "sell"
                ok, msg, details = place_fincoin_limit_order(st.session_state.player_name, side_key, int(order_price), int(order_qty))
                st.session_state.finex_notice = {"ok": bool(ok), "text": msg}
                st.rerun()
            st.warning("Lệnh mua sẽ khóa CR; lệnh bán sẽ khóa FC. Bạn có thể hủy phần còn treo để hoàn lại tài sản. Lệnh tự khớp với lệnh của chính bạn bị chặn.")

        with ex_tabs[2]:
            st.markdown("#### Order Book • Sổ lệnh FC/CR")
            book = get_fincoin_order_book(15)
            bid_col, ask_col = st.columns(2)
            with bid_col:
                st.markdown("**🟢 Bên mua (Bid)**")
                if book["bids"]:
                    st.dataframe(pd.DataFrame(book["bids"]).rename(columns={"price":"Giá (CR)","quantity":"Khối lượng (FC)","orders":"Số lệnh"}), use_container_width=True, hide_index=True)
                else:
                    st.info("Chưa có lệnh mua đang chờ.")
            with ask_col:
                st.markdown("**🔴 Bên bán (Ask)**")
                if book["asks"]:
                    st.dataframe(pd.DataFrame(book["asks"]).rename(columns={"price":"Giá (CR)","quantity":"Khối lượng (FC)","orders":"Số lệnh"}), use_container_width=True, hide_index=True)
                else:
                    st.info("Chưa có lệnh bán đang chờ.")
            st.caption("Ưu tiên khớp giá tốt nhất, sau đó ưu tiên lệnh được gửi trước (price-time priority). Giá khớp là giá của lệnh đang nằm chờ trên sổ.")

        with ex_tabs[3]:
            st.markdown("#### Lệnh đang chờ của bạn")
            my_orders = get_fincoin_open_orders(st.session_state.player_name, 50)
            if not my_orders:
                st.info("Bạn chưa có lệnh nào đang chờ khớp.")
            for order in my_orders:
                side_text = "MUA" if order["side"] == "buy" else "BÁN"
                with st.container(border=True):
                    order_col, cancel_col = st.columns([3, 1])
                    with order_col:
                        st.markdown(f"**#{order['id']} · {side_text} {int(order['remaining']):,}/{int(order['quantity']):,} FC @ {int(order['price']):,} CR**")
                        st.caption(f"Tạo lúc: {order['created_at']} · FC khóa: {int(order['locked_fc']):,} · CR khóa: {int(order['locked_credits']):,}")
                    with cancel_col:
                        if st.button("Hủy lệnh", key=f"finex_cancel_{order['id']}", use_container_width=True):
                            ok, msg = cancel_fincoin_order(order["id"], st.session_state.player_name)
                            st.session_state.finex_notice = {"ok": bool(ok), "text": msg}
                            st.rerun()

        with ex_tabs[4]:
            st.markdown("#### Giao dịch gần đây")
            trades = get_fincoin_trades(40)
            if trades:
                trade_df = pd.DataFrame(trades).rename(columns={"buyer":"Người mua", "seller":"Người bán", "price":"Giá (CR/FC)", "quantity":"Khối lượng (FC)", "fee_credits":"Phí (CR)", "created_at":"Thời gian"})
                st.dataframe(trade_df, use_container_width=True, hide_index=True)
            else:
                st.info("Chưa có giao dịch nào được khớp.")
            st.markdown("#### Sổ cái ví của bạn")
            ledger = get_fincoin_ledger(st.session_state.player_name, 40)
            if ledger:
                ledger_df = pd.DataFrame(ledger).rename(columns={"entry_type":"Loại", "delta_fc":"Biến động FC", "delta_credits":"Biến động CR", "reference":"Mã tham chiếu", "note":"Nội dung", "created_at":"Thời gian"})
                st.dataframe(ledger_df, use_container_width=True, hide_index=True)
            else:
                st.caption("Chưa có bản ghi giao dịch trong ví.")

# --- NGĂN KÉO HUY HIỆU THÀNH TỰU ẨN ---
if st.session_state.active_drawer == "achievements":
    with st.container(border=True):
        unlocked_set = set(st.session_state.unlocked_achievements)
        st.subheader(f"🏅 Bộ Sưu Tập Huy Hiệu Thành Tựu ({len(unlocked_set)} / {len(ACHIEVEMENTS_CONFIG)})")
        st.caption("Mỗi huy hiệu có thể thưởng +15 🪙 FinCoin nếu tổng phát hành chưa chạm Hard Cap.")
        a_cols = st.columns(2)
        for idx, ach in enumerate(ACHIEVEMENTS_CONFIG):
            is_unlocked = ach["id"] in unlocked_set
            with a_cols[idx % 2]:
                with st.container(border=True):
                    status_badge = "✅ ĐÃ MỞ KHÓA" if is_unlocked else f"🔒 Thưởng +{ach['reward']} 🪙"
                    title_color = "#FBBF24" if is_unlocked else "#94A3B8"
                    st.markdown(
                        f"<div style='display:flex; justify-content:space-between; align-items:center;'>"
                        f"<span style='font-size:15.5px; font-weight:900; color:{title_color};'>{ach['icon']} {ach['name']}</span>"
                        f"<span style='font-size:12px; font-weight:800; color:#38BDF8;'>{status_badge}</span>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                    st.caption(ach["desc"])

# --- TRUNG TÂM NÂNG CẤP ĐÔ THỊ & HỘ CHIẾU CƯ DÂN ---
if st.session_state.active_drawer == "city":
    with st.container(border=True):
        st.subheader("🏙️ FIN-CITY 2077 • NÂNG CẤP CÔNG TRÌNH")
        st.caption("Dùng FinCoin tích lũy qua các trận để mở khóa lợi thế vĩnh viễn cho những trận sau.")
        city_cols = st.columns(3)
        tower_data = [
            ("quant", "🧠 Tháp Dữ Liệu Quant", ["Mở Bollinger Bands", "Mở chỉ báo dòng tiền cá voi", "Nâng độ chính xác TA/FA từ 78% lên 90%"]),
            ("bank", "🏦 Ngân Hàng Trung Ương Fin", ["+5% vốn khởi điểm", "+10% vốn khởi điểm", "+15% vốn khởi điểm"]),
            ("exchange", "🌃 Sàn Giao Dịch Ngầm", ["Giảm 10% giá đặc quyền", "Giảm 20% giá đặc quyền", "Giảm 30% giá đặc quyền"]),
        ]
        for col, (tower_key, title, benefits) in zip(city_cols, tower_data):
            with col:
                level = int(st.session_state.city_upgrades.get(tower_key, 0))
                st.markdown(f"**{title}**")
                st.progress(level / 3)
                st.caption(f"Cấp {level}/3")
                for idx, benefit in enumerate(benefits, 1):
                    st.markdown(("✅ " if idx <= level else "▫️ ") + benefit)
                costs = {"quant": [20, 45, 80], "bank": [25, 50, 85], "exchange": [20, 40, 70]}
                if level < 3:
                    cost = costs[tower_key][level]
                    if st.button(f"Nâng cấp • {cost} FC", key=f"upgrade_{tower_key}", disabled=st.session_state.fin_coins < cost, use_container_width=True):
                        ok, msg = upgrade_city_tower(tower_key)
                        (st.success if ok else st.warning)(msg)
                        st.rerun()
                else:
                    st.success("Đã tối đa hóa")
        st.divider()
        st.markdown("#### 🏴 FACTION SYSTEM • CHỌN PHE PHÁI")
        current_faction = st.session_state.get("faction_id", "")
        current_cfg = FACTION_CONFIG.get(current_faction)
        if current_cfg:
            st.success(f"Bạn đang thuộc **{current_cfg['icon']} {current_cfg['name']}** — {current_cfg['tagline']}")
            st.caption(f"Nội tại: {current_cfg['perk']}")
        else:
            st.info("Bạn chưa gia nhập phe phái. Hãy chọn một tổ chức để mở khóa nội tại riêng trong các trận đấu.")
        faction_cols = st.columns(2)
        for idx, (fid, fcfg) in enumerate(FACTION_CONFIG.items()):
            with faction_cols[idx % 2]:
                with st.container(border=True):
                    st.markdown(f"**{fcfg['icon']} {fcfg['name']}**")
                    st.caption(fcfg['tagline'])
                    st.write(fcfg['description'])
                    st.caption(f"**Nội tại:** {fcfg['perk']}")
                    if current_faction == fid:
                        st.button("✅ Phe hiện tại", key=f"faction_current_{fid}", disabled=True, use_container_width=True)
                    elif st.button("Gia nhập phe này", key=f"faction_join_{fid}", type="primary", use_container_width=True):
                        st.session_state.faction_id = fid
                        save_player_profile()
                        st.success(f"Bạn đã gia nhập {fcfg['name']}!")
                        st.rerun()
        st.caption("Có thể đổi phe bất cứ lúc nào tại bản thử nghiệm. Lợi thế phe phái chỉ có hiệu lực trong gameplay mô phỏng.")
        st.divider()
        st.markdown("#### 🪪 Mã Hộ Chiếu Cư Dân")
        st.caption("Mã hộ chiếu sao lưu ngoại hình, phụ kiện, huy hiệu, cấp công trình và phe phái. Số dư FC/CR được lưu riêng trong ví trên máy chủ, không đưa vào mã để tránh sao chép số dư và vượt Hard Cap.")
        passport = build_passport_code()
        st.text_area("Mã khôi phục của bạn", value=passport, height=85, key="passport_export_box")
        st.download_button("⬇️ Tải mã hộ chiếu .txt", data=passport, file_name="fin_city_passport.txt", mime="text/plain", use_container_width=True)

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
                "Chế Độ": entry["diff"],
                "Tiền Lãi": f"{entry['profit']:+,.0f} đ",
                "ROI (%)": f"{entry['roi']:+.1f}%"
            })
        st.dataframe(pd.DataFrame(rows_display), use_container_width=True, hide_index=True)

# ==============================================================================
# GIAI ĐOẠN 0: MÀN HÌNH NHẬP TÊN SAU CINEMATIC INTRO
# ==============================================================================
if st.session_state.stage == "enter_name":
    replay_col, _ = st.columns([1, 3])
    with replay_col:
        if st.button("🎬 XEM LẠI INTRO TOÀN MÀN HÌNH", key="replay_fin_city_intro_fullscreen", use_container_width=True):
            st.session_state.stage = "cinematic_intro"
            st.rerun()

    render_interactive_meo_fin(
        "npc_hi",
        "Cư dân mới",
        "Xin chào lữ khách! Chào mừng đến với đô thị tài chính <span class='hl-blue'>FIN-CITY 2077</span>. Hãy đăng ký <span class='hl-orange'>tên cư dân</span> để bước vào sảnh và chọn chế độ chơi của bạn nhé!",
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id="name_prompt"
    )

    _, mid_col, _ = st.columns([0.8, 2.2, 0.8])
    with mid_col:
        with st.container(border=True):
            st.markdown("<h3 style='text-align:center; margin-bottom:4px;'>🪪 ĐĂNG KÝ DANH TÍNH CƯ DÂN</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#94A3B8; font-size:13.5px; margin-bottom:10px;'>Mèo Fin sẽ đồng hành, cổ vũ và gọi tên bạn xuyên suốt thử thách</p>", unsafe_allow_html=True)

            default_input = "" if st.session_state.player_name == "Cư dân FIN-CITY" else st.session_state.player_name
            name_val = st.text_input(
                "Tên của bạn:",
                value=default_input,
                placeholder="Nhập tên của bạn (ví dụ: Minh Khôi, Cá Mập...)",
                label_visibility="collapsed"
            )

            secret_val = st.text_input(
                "Mật mã tác giả (nếu có):",
                value="",
                placeholder="🔑 Mật mã bí mật từ tác giả (không bắt buộc)",
                label_visibility="collapsed"
            )
            passport_input = st.text_input(
                "Mã Hộ Chiếu Cư Dân (nếu khôi phục):",
                value="",
                placeholder="FINPASS-... (không bắt buộc)",
                label_visibility="collapsed"
            )
            if passport_input.strip() and st.button("🪪 KHÔI PHỤC HỒ SƠ TỪ MÃ HỘ CHIẾU", use_container_width=True):
                ok, msg = restore_passport_code(passport_input)
                (st.success if ok else st.error)(msg)
                if ok:
                    pending_link = st.session_state.pop("pending_deep_link", None)
                    if pending_link:
                        start_new_game(pending_link["mode"], pending_link["seed"])
                    else:
                        st.session_state.stage = "select_difficulty"
                    st.rerun()

            if st.button("🚀 XÁC NHẬN TÊN & VÀO SẢNH CHỌN CHẾ ĐỘ", type="primary", use_container_width=True):
                clean_name = name_val.strip()[:40]
                clean_secret = secret_val.strip().upper()
                name_as_code = clean_name.upper()

                if len(clean_name) == 0 and clean_secret not in CREATOR_SECRET_CODES:
                    st.warning("⚠️ Bạn hãy nhập tên trước khi tiếp tục nhé!")
                else:
                    matched_code = None
                    if clean_secret in CREATOR_SECRET_CODES:
                        matched_code = clean_secret
                    elif name_as_code in CREATOR_SECRET_CODES:
                        matched_code = name_as_code

                    if matched_code:
                        vip_title = CREATOR_SECRET_CODES[matched_code]
                        st.session_state.player_name = clean_name if name_as_code != matched_code else vip_title
                        trigger_sfx("coin")
                    else:
                        st.session_state.player_name = clean_name
                        trigger_sfx("confirm")

                    ensure_fincoin_wallet(st.session_state.player_name)
                    refresh_fincoin_wallet_session()
                    saved_profile = load_player_profile(st.session_state.player_name)
                    if saved_profile:
                        st.session_state.fin_coins = saved_profile["fin_coins"]
                        st.session_state.market_credits = saved_profile.get("market_credits", FINCREDITS_INITIAL_GRANT)
                        st.session_state.owned_accessories = saved_profile["owned_accessories"]
                        st.session_state.equipped_accessories = saved_profile["equipped_accessories"]
                        st.session_state.unlocked_achievements = saved_profile["unlocked_achievements"]
                        st.session_state.city_upgrades = saved_profile["city_upgrades"]
                        st.session_state.avatar_config = saved_profile.get("avatar_config", {"icon":"🐱", "theme":"Cyan", "title":"Cư dân mới"})
                        st.session_state.faction_id = saved_profile.get("faction_id", "")
                    if matched_code:
                        apply_creator_secret(matched_code)
                    save_player_profile()
                    st.session_state.intro_idx = 0
                    pending_link = st.session_state.pop("pending_deep_link", None)
                    if pending_link:
                        start_new_game(pending_link["mode"], pending_link["seed"])
                    else:
                        st.session_state.stage = "select_difficulty"
                    st.rerun()

# ==============================================================================
# GIAI ĐOẠN TƯƠNG THÍCH CŨ: HƯỚNG DẪN NPC (SESSION CŨ)
# ==============================================================================
elif st.session_state.stage == "intro":
    p_name = st.session_state.player_name
    vip_greeting = (
        f"Á đù, <span class='hl-orange'>{st.session_state.vip_badge_title}</span> xuất hiện!! Mèo Fin xin kính chào <span class='hl-orange'>{p_name}</span> và tặng ngay <span class='hl-green'>+100 🪙 FinCoin</span> cùng <span class='hl-blue'>Hào Quang Nhà Sáng Lập</span> độc quyền!"
        if st.session_state.get("vip_badge_title")
        else f"Rất vui được gặp <span class='hl-orange'>{p_name}</span>! Mình là <span class='hl-blue'>Mèo Fin</span>. Vào <span class='hl-blue'>Shop</span> sắm trang bị sẽ kích hoạt thêm <span class='hl-green'>Nội Tại (Passive Skill)</span> giúp mình hỗ trợ bạn kiếm tiền!"
    )

    intro_dialogues = [
        ("npc_rich" if st.session_state.get("vip_badge_title") else "npc_hi", vip_greeting),
        (
            "npc_cheer",
            f"Luật chơi dành cho <span class='hl-orange'>{p_name}</span>: Chia tỷ trọng vào 5 kênh đầu tư qua từng vòng. Ngoài Tin Tức, bạn còn có <span class='hl-blue'>Biểu đồ giá 15 phiên + Phân tích Kỹ thuật (TA) & Cơ bản (FA)</span> để soi kèo chuẩn xác!"
        ),
        (
            "npc_rich",
            f"Cảnh giác với <span class='hl-red'>Tin Đồn Giả (Bẫy Úp Bô)</span>, phản xạ nhanh trước <span class='hl-orange'>Cơn Sốt FOMO</span>, và bạn còn có thể giao dịch FC trong sàn <span class='hl-blue'>FIN-EX</span> nhé <span class='hl-orange'>{p_name}</span>!"
        )
    ]

    mood, text = intro_dialogues[st.session_state.intro_idx]
    render_interactive_meo_fin(
        mood,
        p_name,
        text,
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id=f"intro_{st.session_state.intro_idx}"
    )

    _, c_btn1, c_btn2, _ = st.columns([0.8, 1.5, 1.5, 0.8])
    if st.session_state.intro_idx < len(intro_dialogues) - 1:
        if c_btn1.button("Tiếp theo ➡️", type="primary", use_container_width=True):
            st.session_state.intro_idx += 1
            st.rerun()
        if c_btn2.button("Bỏ qua luật chơi ⏭️", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()
    else:
        if c_btn1.button(f"🎯 Chọn Chế Độ Ngay, {p_name}!", type="primary", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()
        if c_btn2.button("✏️ Đổi lại tên", use_container_width=True):
            st.session_state.stage = "enter_name"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 2: CHỌN CHẾ ĐỘ (3 MỨC CHUẨN + 2 KỊCH BẢN ĐỜI THỰC + MÃ TRẬN ĐẤU)
# ==============================================================================
elif st.session_state.stage == "select_difficulty":
    chosen_faction_cfg = FACTION_CONFIG.get(st.session_state.get("faction_id", ""))
    if chosen_faction_cfg:
        st.info(f"🏴 Phe phái của bạn: **{chosen_faction_cfg['icon']} {chosen_faction_cfg['name']}** · Nội tại: {chosen_faction_cfg['perk']}")
    else:
        st.info("🏴 Bạn chưa chọn phe phái. Có thể mở mục FIN-CITY → FACTION SYSTEM để gia nhập một tổ chức và nhận nội tại gameplay.")
    p_name = st.session_state.player_name
    st.session_state.world_mood = "neutral"
    render_interactive_meo_fin(
        "npc_cheer",
        p_name,
        f"Nào <span class='hl-orange'>{p_name}</span>, hãy chọn <span class='hl-blue'>Mức Độ Chuẩn</span> hoặc thử sức với <span class='hl-green'>Kịch Bản Đời Thực</span> bên dưới! Nếu muốn so kèo với bạn bè, hãy nhập chung <span class='hl-orange'>Mã Trận Đấu</span> nhé!",
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id="select_diff"
    )

    with st.container(border=True):
        sc1, sc2 = st.columns([1.4, 1.6])
        with sc1:
            st.markdown("#### ⚔️ Mã Trận Đấu Thách Đấu (Seed Code)")
            st.caption("Để trống để tạo mã ngẫu nhiên, hoặc nhập mã của bạn bè (ví dụ: FIN-7749) để chơi cùng 1 thị trường y hệt nhau.")
        with sc2:
            custom_seed_input = st.text_input(
                "Mã trận đấu:",
                value="",
                placeholder="Nhập mã trận đấu (bỏ trống = tạo mã mới tự động)",
                label_visibility="collapsed"
            )

    dcol1, dcol2 = st.columns([1.1, 1.9])
    with dcol1:
        with st.container(border=True):
            today_key = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%d")
            st.markdown("#### 📅 DAILY CHALLENGE")
            st.caption(f"Mọi cư dân hôm nay chơi cùng mã {_daily_seed()} • Chế độ Khó")
            if st.button("⚔️ VÀO THỬ THÁCH HÔM NAY", type="primary", use_container_width=True):
                start_new_game("hard", _daily_seed(), is_daily=True)
                st.rerun()
            daily_rows = get_daily_leaderboard(today_key, 5)
            if daily_rows:
                st.dataframe(pd.DataFrame([{"Hạng": i + 1, "Cư dân": r["name"], "ROI": f"{float(r['roi']):+.1f}%"} for i, r in enumerate(daily_rows)]), use_container_width=True, hide_index=True)
            else:
                st.caption("Bảng xếp hạng ngày sẽ xuất hiện sau khi có lượt hoàn thành đầu tiên.")
    with dcol2:
        with st.container(border=True):
            st.markdown("#### 🕰️ TÁI HIỆN LỊCH SỬ • HỒ SƠ ẨN")
            st.caption("Chọn một mô phỏng lịch sử đã được ẩn danh. Sự kiện thật chỉ được tiết lộ sau khi kết thúc trận.")
            replay_options = {"Không chọn": None, "Hồ sơ ẩn Alpha": "2008", "Hồ sơ ẩn Beta": "covid", "Hồ sơ ẩn Gamma": "ai"}
            replay_label = st.selectbox("Hồ sơ mô phỏng", list(replay_options.keys()), key="historical_replay_select")
            if st.button("🧭 BẮT ĐẦU TÁI HIỆN HỒ SƠ ẨN", use_container_width=True, disabled=(replay_options[replay_label] is None)):
                start_new_game("medium", custom_seed_input, replay_key=replay_options[replay_label])
                st.rerun()

    st.subheader("🏆 Chế Độ Tiêu Chuẩn (Vốn 100 Triệu)")
    cols = st.columns(3)
    for idx, (key, cfg) in enumerate(STANDARD_MODES.items()):
        with cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {cfg['name']}")
                st.markdown(f"- 💰 **Vốn ban đầu:** `{fmt_vnd(cfg['capital'])}`")
                st.markdown(f"- 🔄 **Thời gian:** `{cfg['rounds']} vòng đầu tư`")
                st.markdown(f"- 🏆 **Tiền lãi yêu cầu:** `+{fmt_vnd(cfg['target_profit'])}`")
                st.caption(cfg["desc"])
                if st.button(f"Chơi {cfg['name'].split('•')[0].strip()}", key=f"btn_{key}", type="primary", use_container_width=True):
                    start_new_game(key, custom_seed_input)
                    st.rerun()

    st.subheader("🎭 Kịch Bản Nhập Vai Đời Thực")
    r_cols = st.columns(2)
    for idx, (key, cfg) in enumerate(ROLEPLAY_MODES.items()):
        with r_cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {cfg['name']}")
                st.markdown(f"- 💰 **Vốn khởi điểm:** `{fmt_vnd(cfg['capital'])}` &nbsp;•&nbsp; 🔄 `{cfg['rounds']} vòng`")
                st.markdown(f"- 🎯 **Mục tiêu lãi:** `+{fmt_vnd(cfg['target_profit'])}`")
                st.caption(cfg["desc"])
                if st.button(f"Nhập Vai: {cfg['name']}", key=f"btn_{key}", type="primary", use_container_width=True):
                    start_new_game(key, custom_seed_input)
                    st.rerun()

# ==============================================================================
# CHỢ ĐEN GIỮA TRẬN — MỞ SAU KHI HOÀN THÀNH VÒNG 3
# ==============================================================================
elif st.session_state.stage == "black_market":
    p_name = st.session_state.player_name
    st.markdown("## 🌃 CHỢ ĐEN FIN-CITY • GIAO DỊCH GIỮA TRẬN")
    st.caption("Bạn có thể thanh toán bằng phần lãi đang có hoặc FinCoin. Giao dịch có hiệu lực từ vòng kế tiếp.")
    st.metric("Lãi hiện có", fmt_vnd(max(0, st.session_state.current_capital - st.session_state.initial_capital)))
    shield_target = st.selectbox("Chọn kênh muốn khóa giảm giá ở vòng tới", [a["key"] for a in ASSETS_CONFIG], format_func=lambda k: next(a["name"] for a in ASSETS_CONFIG if a["key"] == k), key="black_market_target")
    bm_cols = st.columns(3)
    bm_items = [
        ("shield", "🔒 Khóa giảm giá", "Một kênh được chọn không thể có lợi suất âm ở vòng kế tiếp.", 3_000_000, 12),
        ("intel", "🛰️ Tin vĩ mô trả phí", "Mở dự báo vĩ mô nâng cao của vòng kế tiếp.", 2_000_000, 8),
        ("bollinger", "📊 Bollinger Bands", "Mở hai dải biến động trên biểu đồ 15 phiên trong trận này.", 4_000_000, 15),
    ]
    for col, (item, title, desc, vnd_cost, fc_cost) in zip(bm_cols, bm_items):
        with col:
            with st.container(border=True):
                st.markdown(f"#### {title}")
                st.caption(desc)
                st.caption(f"Giá: {fmt_vnd(vnd_cost)} lãi hoặc {fc_cost} FC (có thể giảm giá theo Sàn Giao Dịch Ngầm).")
                if st.button("Mua bằng tiền lãi", key=f"bm_{item}_profit", use_container_width=True, disabled=(st.session_state.current_capital - st.session_state.initial_capital < vnd_cost)):
                    ok, msg = apply_black_market_purchase(item, "profit", shield_target)
                    (st.success if ok else st.warning)(msg)
                    if ok: st.rerun()
                coin_cost = int(round(fc_cost * max(0.70, 1.0 - 0.10 * st.session_state.city_upgrades.get("exchange", 0))))
                if st.button(f"Mua bằng {coin_cost} FC", key=f"bm_{item}_coin", use_container_width=True, disabled=(st.session_state.fin_coins < coin_cost)):
                    ok, msg = apply_black_market_purchase(item, "coins", shield_target)
                    (st.success if ok else st.warning)(msg)
                    if ok: st.rerun()
    if st.session_state.get("black_market_shield_key"):
        st.success(f"Đã đặt khóa giảm giá cho {st.session_state.black_market_shield_key} ở vòng kế tiếp.")
    if st.button("➡️ BỎ QUA & TIẾP TỤC VÒNG 4", type="primary", use_container_width=True):
        st.session_state.stage = "playing"
        st.rerun()

# ==============================================================================
# GIAI ĐOẠN 3A: SỰ KIỆN TÂM LÝ FOMO / CẮT LỖ KHẨN CẤP GIỮA PHIÊN
# ==============================================================================
elif st.session_state.stage == "fomo_event":
    p_name = st.session_state.player_name
    fomo = st.session_state.current_fomo
    pending_alloc = st.session_state.pending_allocations or {a["key"]: a["default_pct"] for a in ASSETS_CONFIG}

    render_interactive_meo_fin(
        "npc_sad",
        p_name,
        f"BÁO ĐỘNG ĐỎ <span class='hl-orange'>{p_name.upper()}</span> ƠI!! Thị trường vừa xuất hiện <span class='hl-red'>biến động bất ngờ ngay giữa phiên</span>! Quyết định của bạn lúc này sẽ xoay chuyển kết quả vòng {st.session_state.current_round}!",
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id=f"fomo_{st.session_state.current_round}"
    )

    st.markdown(
        f"""
        <div class="fomo-card">
            <div style="font-size:12.5px; letter-spacing:1.4px; color:#FDA4AF; font-weight:900;">⚡ TÌNH HUỐNG TÂM LÝ THỊ TRƯỜNG • VÒNG {st.session_state.current_round}</div>
            <div style="font-size:21px; font-weight:900; color:#FFFFFF; margin:6px 0;">{fomo['title']}</div>
            <div style="font-size:15px; color:#FFE4E6; line-height:1.5;">{fomo['desc']}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    fc1, fc2 = st.columns(2)
    with fc1:
        with st.container(border=True):
            st.markdown(f"#### {fomo['opt_a_label']}")
            st.caption(fomo["opt_a_desc"])
            if st.button("🔥 CHỌN GỒNG LỆNH / BẮT ĐÁY", key="btn_fomo_a", type="primary", use_container_width=True):
                st.session_state.fomo_resolved_rounds.append(st.session_state.current_round)
                execute_round_settlement(pending_alloc, fomo_choice="A")

    with fc2:
        with st.container(border=True):
            st.markdown(f"#### {fomo['opt_b_label']}")
            st.caption(fomo["opt_b_desc"])
            if st.button("🛡️ CHỌN CẮT LỖ / KHÓA AN TOÀN", key="btn_fomo_b", use_container_width=True):
                st.session_state.fomo_resolved_rounds.append(st.session_state.current_round)
                execute_round_settlement(pending_alloc, fomo_choice="B")

# ==============================================================================
# GIAI ĐOẠN 3B: ĐANG CHƠI — CHART + TA/FA + PHÂN BỔ VỐN 5 MÀU + THẺ QUYỀN NĂNG
# ==============================================================================
elif st.session_state.stage == "playing":
    p_name = st.session_state.player_name
    render_interactive_meo_fin(
        st.session_state.npc_mood,
        p_name,
        st.session_state.npc_msg,
        equipped_items=st.session_state.equipped_accessories,
        sound_enabled=st.session_state.sound_enabled,
        dialogue_id=f"round_{st.session_state.current_round}",
        lottie_sources={
            "npc_hi": "assets/cat_hi.json",
        },
     )
   
    
    cur_cap = st.session_state.current_capital
    prev_cap = st.session_state.prev_capital
    init_cap = st.session_state.initial_capital
    cur_profit = cur_cap - init_cap
    target_profit = st.session_state.target_profit

    m1, m2 = st.columns(2)
    with m1:
        st.metric("🔄 Vòng Hiện Tại", f"Vòng {st.session_state.current_round} / {st.session_state.max_rounds}")
    with m2:
        render_animated_balance_card(
            prev_cap=prev_cap,
            cur_cap=cur_cap,
            label_text=f"💰 Vốn Của {p_name}",
            trigger_id=f"bal_{st.session_state.match_counter}_{st.session_state.juice_nonce}"
        )

    m3, m4 = st.columns(2)
    m3.metric(
        "📈 Tiền Lãi Tích Lũy",
        f"{cur_profit / 1_000_000:+,.2f} triệu",
        delta=f"Mục tiêu: +{target_profit / 1_000_000:,.1f} triệu"
    )
    progress_val = max(0.0, min(1.0, cur_profit / target_profit)) if target_profit > 0 else 1.0
    m4.metric("🎯 Hoàn Thành Chỉ Tiêu", f"{int(progress_val * 100)}%")

    # --- FIN AI COMPANION: PHÂN TÍCH NGỮ CẢNH VÀ HỎI ĐÁP THEO VÒNG ---
    with st.container(border=True):
        st.markdown("#### 🤖 FIN AI COMPANION • TRỢ LÝ CHIẾN THUẬT")
        st.caption("Fin đọc dữ liệu TA/FA, chu kỳ vĩ mô, tin đồn và tỷ trọng hiện tại để đưa ra gợi ý mô phỏng.")
        ai_topics = {
            "Tổng quan vòng này": "overview",
            "Kiểm tra danh mục & RSI": "portfolio",
            "Giải thích chu kỳ vĩ mô": "macro",
            "Kiểm tra tin đồn": "rumor",
            "So sánh với NPC Rival": "rivals",
            "Sự kiện thế giới": "world",
            "Phát hiện thao túng thị trường": "manipulation",
            "Giữ bình tĩnh trước FOMO": "fomo",
        }
        ai_col1, ai_col2 = st.columns([2, 1])
        with ai_col1:
            chosen_ai_label = st.selectbox("Bạn muốn hỏi Fin điều gì?", list(ai_topics.keys()), key=f"fin_ai_select_r{st.session_state.current_round}")
        with ai_col2:
            st.write("")
            ask_ai = st.button("💬 HỎI FIN AI", key=f"fin_ai_ask_r{st.session_state.current_round}", use_container_width=True)
        if ask_ai:
            st.session_state.fin_ai_reply = fin_ai_companion_reply(ai_topics[chosen_ai_label])
            st.session_state.fin_ai_reply_round = st.session_state.current_round
        if not st.session_state.get("fin_ai_reply") or st.session_state.get("fin_ai_reply_round") != st.session_state.current_round:
            st.session_state.fin_ai_reply = fin_ai_companion_reply("overview")
            st.session_state.fin_ai_reply_round = st.session_state.current_round
        st.info(f"🐱 Fin: {st.session_state.fin_ai_reply}")
        st.caption("Fin AI hiện là trợ lý phân tích theo quy tắc và dữ liệu mô phỏng có sẵn trong game, chưa kết nối mô hình ngôn ngữ bên ngoài.")

    # --- NPC RIVAL: ĐỐI THỦ CẠNH TRANH THEO CÙNG BIẾN ĐỘNG THỊ TRƯỜNG ---
    with st.container(border=True):
        st.markdown("#### ⚔️ NPC RIVAL • ĐỐI THỦ ĐANG CẠNH TRANH")
        rivals_now = st.session_state.get("rivals", [])
        rival_rows = [{"Đối thủ": f"{r['avatar']} {r['name']}", "Phong cách": r['style'], "Vốn hiện tại": fmt_vnd(r['capital']), "ROI": f"{((r['capital'] / max(1, st.session_state.initial_capital))-1)*100:+.1f}%", "Vòng gần nhất": f"{r.get('last_pnl', 0):+,.0f} đ"} for r in rivals_now]
        player_row = {"Đối thủ": f"{st.session_state.avatar_config.get('icon', '🐱')} {p_name} (Bạn)", "Phong cách": "Người chơi", "Vốn hiện tại": fmt_vnd(st.session_state.current_capital), "ROI": f"{((st.session_state.current_capital / max(1, st.session_state.initial_capital))-1)*100:+.1f}%", "Vòng gần nhất": "—"}
        rival_rows.append(player_row)
        rival_rows.sort(key=lambda row: float(row["ROI"].replace("%", "").replace("+", "")), reverse=True)
        st.dataframe(pd.DataFrame(rival_rows), use_container_width=True, hide_index=True)
        with st.expander("🔍 Xem chiến thuật của từng Rival"):
            for rival in rivals_now:
                last_alloc = rival.get("last_allocations") or {}
                allocation_summary = ", ".join(f"{next((a['short_name'] for a in ASSETS_CONFIG if a['key']==k), k)} {v}%" for k, v in last_alloc.items() if v > 0)
                st.markdown(f"**{rival['avatar']} {rival['name']} — {rival['style']}**")
                st.caption(f"{rival['tagline']} • Rủi ro: {rival['risk']} • Danh mục vòng gần nhất: {allocation_summary or 'Chưa giao dịch vòng này'}")

    # --- BẢN TIN VĨ MÔ & TIN ĐỒN HÀNH LANG + NỘI TẠI KÍNH CYBER-VR ---
    scen = st.session_state.scenario
    rumor = st.session_state.current_rumor
    vr_warning_html = ""
    if (
        "vr_visor" in st.session_state.equipped_accessories
        and st.session_state.current_round == 1
        and not rumor["is_real"]
    ):
        vr_warning_html = (
            "<br><span style='color:#FCA5A5; font-weight:900;'>"
            "🥽 [NỘI TẠI KÍNH CYBER-VR]: Cảnh báo! Hệ thống quét phát hiện tin đồn này là BẪY ÚP BÔ (FAKE NEWS)!"
            "</span>"
        )

    st.markdown(
        f"<div class='news-banner'><b>🧭 CHU KỲ VĨ MÔ {scen.get('phase', '')}</b><br><b>{scen['headline']}</b><br>"
        f"<span style='color:#CBD5E1;'>💡 Gợi ý: {scen['hint']}</span><br>"
        f"<span style='color:#67E8F9;'>🔮 Dự báo mắt xích kế tiếp ({scen.get('next_phase', 'N/A')}): {scen.get('forecast', '')}</span></div>",
        unsafe_allow_html=True
    )
    world_event_now = scen.get("world_event") or {}
    if world_event_now:
        effect_summary = " • ".join(
            f"{next((a['short_name'] for a in ASSETS_CONFIG if a['key'] == key), key)} {value*100:+.1f}%"
            for key, value in world_event_now.get("effects", {}).items()
        )
        st.markdown(
            f"<div class='news-banner' style='border-color:#FBBF24;box-shadow:0 0 18px rgba(251,191,36,.12);'>"
            f"<b>🌍 RANDOM WORLD EVENT</b><br><b>{world_event_now.get('title','Sự kiện thế giới')}</b><br>"
            f"<span style='color:#CBD5E1;'>{world_event_now.get('summary','')}</span><br>"
            f"<span style='color:#FDE68A;font-size:12px;'>Tác động mô phỏng: {effect_summary}</span></div>",
            unsafe_allow_html=True
        )

    manip_now = scen.get("market_manipulation") or None
    if manip_now:
        manip_clue = manip_now.get("clue", "Có tín hiệu dòng lệnh bất thường.")
        if st.session_state.get("faction_id") == "quant":
            manip_clue += " • Quant Scanner: độ lệch giữa tín hiệu và thanh khoản được đánh dấu ưu tiên kiểm tra."
        st.markdown(
            f"<div class='intel-banner' style='border-color:#F97316;background:rgba(67,25,20,.90);'>"
            f"<b>🕵️ MARKET MANIPULATION ALERT</b><br><b>{manip_now.get('title','Nghi vấn thao túng')}</b><br>"
            f"<span>{manip_now.get('description','')}</span><br>"
            f"<span style='color:#FED7AA;font-size:12.5px;'>Dấu hiệu cần kiểm tra: {manip_clue}</span><br>"
            f"<span style='color:#FDBA74;font-size:11.5px;'>Mã mục tiêu: {html.escape(str(manip_now.get('target_name','Tài sản')))}. Đây là tình huống mô phỏng trong game.</span></div>",
            unsafe_allow_html=True
        )
    else:
        st.caption("🕵️ FIN-SURVEILLANCE: Chưa ghi nhận tín hiệu thao túng nổi bật ở vòng này. Hãy tiếp tục kiểm tra sổ lệnh và dòng tiền.")

    st.markdown(
        f"<div class='rumor-banner'><b>📡 TIN ĐỒN HÀNH LANG (FIN-LEAK):</b> {rumor['text']}<br>"
        f"<span style='font-size:12.5px; color:#D8B4FE;'>⚠️ Lưu ý: Tin đồn có thể là Alpha thật hoặc Bẫy Úp Bô — hãy đối chiếu với tin vĩ mô & TA/FA!</span>"
        f"{vr_warning_html}</div>",
        unsafe_allow_html=True
    )

    if st.session_state.get("intel_tip"):
        st.markdown(f"<div class='intel-banner'>{st.session_state.intel_tip}</div>", unsafe_allow_html=True)
    if st.session_state.get("macro_intel_next"):
        impact = " • ".join(f"{k.upper()} {v*100:+.0f}%" for k, v in scen.get("prob_shift", {}).items())
        st.info(f"🛰️ TIN VĨ MÔ ĐỘC QUYỀN VÒNG {st.session_state.current_round}: **{scen.get('phase', 'Giai đoạn hiện tại')}**. Tác động xác suất mô phỏng: {impact}. {scen.get('hint', '')}")
        st.session_state.macro_intel_next = False

    # --- TRUNG TÂM PHÂN TÍCH CHART + KỸ THUẬT + CƠ BẢN (5 DANH MỤC) ---
    render_market_analysis_terminal(
        st.session_state.round_analytics,
        st.session_state.current_round
    )

    # --- THANH BỘ 3 THẺ QUYỀN NĂNG CHIẾN THUẬT ---
    with st.container(border=True):
        st.markdown("#### 🃏 Bộ Thẻ Quyền Năng (Mỗi thẻ dùng 1 lần/trận)")
        tc1, tc2, tc3 = st.columns(3)

        with tc1:
            used_shield = st.session_state.cards_used.get("shield", False)
            is_active_shield = (st.session_state.active_card == "shield")
            st.markdown("**🛡️ Bảo Hiểm Vốn**")
            st.caption("Chặn mức lỗ tối đa cả danh mục vòng này không vượt quá -5%.")
            if is_active_shield:
                st.success("✨ ĐANG KÍCH HOẠT")
            elif used_shield:
                st.button("Đã sử dụng", key="btn_card_shield_used", disabled=True, use_container_width=True)
            else:
                if st.button("Dùng Bảo Hiểm 🛡️", key="btn_card_shield", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["shield"] = True
                    st.session_state.active_card = "shield"
                    trigger_sfx("card")
                    st.rerun()

        with tc2:
            used_intel = st.session_state.cards_used.get("intel", False)
            st.markdown("**🕵️ Tin Tình Báo**")
            st.caption("Bóc trần Tin Đồn thật/giả & tiết lộ kênh biến động mạnh nhất vòng này.")
            if used_intel:
                st.button("Đã sử dụng", key="btn_card_intel_used", disabled=True, use_container_width=True)
            else:
                if st.button("Dùng Tình Báo 🕵️", key="btn_card_intel", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["intel"] = True
                    outcomes = st.session_state.pre_rolled_outcomes
                    best_k = max(outcomes.keys(), key=lambda x: abs(outcomes[x]["ret_rate"]))
                    info = outcomes[best_k]
                    direction = "TĂNG MẠNH 📈" if info["ret_rate"] >= 0 else "GIẢM SÂU 📉"
                    rumor_status = "✅ TIN THẬT 100%" if rumor["is_real"] else "🚨 BẪY ÚP BÔ (FAKE NEWS) — ĐỪNG MẮC LỪA!"
                    st.session_state.intel_tip = (
                        f"🕵️ <b>MẬT BÁO ĐỘC QUYỀN TỪ MÈO FIN:</b><br>"
                        f"• Tin đồn vòng này là: <b>{rumor_status}</b><br>"
                        f"• Kênh biến động mạnh nhất: <b>{info['name']}</b> chắc chắn sẽ <b>{direction} ({info['ret_rate'] * 100:+.1f}%)</b>!"
                    )
                    trigger_sfx("card")
                    st.rerun()

        with tc3:
            used_lev = st.session_state.cards_used.get("leverage", False)
            is_active_lev = (st.session_state.active_card == "leverage")
            st.markdown("**⚡ Đòn Bẩy x1.5**")
            st.caption("Nhân 1.5 lần biến động (cả lời lẫn lỗ) của kênh tỷ trọng cao nhất.")
            if is_active_lev:
                st.success("⚡ ĐANG KÍCH HOẠT")
            elif used_lev:
                st.button("Đã sử dụng", key="btn_card_lev_used", disabled=True, use_container_width=True)
            else:
                if st.button("Dùng Đòn Bẩy ⚡", key="btn_card_lev", disabled=(st.session_state.active_card is not None), use_container_width=True):
                    st.session_state.cards_used["leverage"] = True
                    st.session_state.active_card = "leverage"
                    trigger_sfx("card")
                    st.rerun()
    inject_cyber_design_system()
    render_animated_capital_hud(
        st.session_state.get("current_capital", 100_000_000),
        st.session_state.get("prev_capital", 100_000_000),
        st.session_state.get("initial_capital", 100_000_000),
        st.session_state.get("target_profit", 40_000_000),
        st.session_state.get("current_round", 1),
        st.session_state.get("max_rounds", 6),
    )
    col_left, col_right = st.columns([1.45, 1])

    with col_left:
        with st.container(border=True):
            risk_label_map = {
                "safe": "🛡️ Đô thị 3D: Pháo Đài Vàng Kim",
                "balanced": "⚖️ Đô thị 3D: Cân Bằng",
                "risky": "🔥 Đô thị 3D: Cao Tốc Rủi Ro Cao"
            }
            st.subheader(f"⚖️ Phân Bổ Vốn Vòng {st.session_state.current_round} (Tổng = 100%)")
            st.caption(f"🏙️ {risk_label_map[current_risk_appetite]} • Mã trận: {st.session_state.seed_code}")

            # 4 NÚT CHIA NHANH + TỰ CÂN BẰNG 100%
            q1, q2, q3, q4 = st.columns(4)
            if q1.button("🛡️ An Toàn", use_container_width=True):
                st.session_state["alloc_bonds"] = 60
                st.session_state["alloc_gold"] = 40
                st.session_state["alloc_stocks"] = 0
                st.session_state["alloc_tech"] = 0
                st.session_state["alloc_crypto"] = 0
                st.rerun()
            if q2.button("⚖️ Cân Bằng", use_container_width=True):
                for a in ASSETS_CONFIG:
                    st.session_state[f"alloc_{a['key']}"] = 20
                st.rerun()
            if q3.button("🔥 Mạo Hiểm", use_container_width=True):
                st.session_state["alloc_bonds"] = 0
                st.session_state["alloc_gold"] = 0
                st.session_state["alloc_stocks"] = 20
                st.session_state["alloc_tech"] = 40
                st.session_state["alloc_crypto"] = 40
                st.rerun()
            if q4.button("🎯 Tự Cân 100%", use_container_width=True):
                auto_balance_allocations()
                st.rerun()

            # CSS MÀU RIÊNG CHO TỪNG SLIDER KÊNH ĐẦU TƯ
            slider_css_rules = []
            for asset in ASSETS_CONFIG:
                ak = asset["key"]
                col_hex = asset["color"]
                slider_css_rules.append(f"""
                .st-key-chan_box_{ak} {{
                    background: rgba(15, 23, 42, 0.62);
                    border: 1px solid rgba(148, 163, 184, 0.16);
                    border-left: 4px solid {col_hex};
                    border-radius: 12px;
                    padding: 8px 12px 10px 12px;
                    margin-bottom: 8px;
                }}
                .st-key-chan_box_{ak} [data-testid="stSlider"] [role="slider"] {{
                    background-color: {col_hex} !important;
                    border: 2px solid #FFFFFF !important;
                    box-shadow: 0 0 12px {col_hex} !important;
                }}
                .st-key-chan_box_{ak} [data-testid="stSliderThumbValue"] {{
                    color: {col_hex} !important;
                    font-family: 'JetBrains Mono', monospace !important;
                    font-weight: 800 !important;
                }}
                """)
            st.markdown(f"<style>{''.join(slider_css_rules)}</style>", unsafe_allow_html=True)

            # THANH TỶ LỆ TỔNG 100% CHIA MÀU TRỰC QUAN NGAY PHÍA TRÊN
            cur_vals = {a["key"]: int(st.session_state[f"alloc_{a['key']}"]) for a in ASSETS_CONFIG}
            preview_total = sum(cur_vals.values())
            if preview_total == 100:
                badge_html = '<span class="alloc-badge alloc-badge-ok">✓ ĐỦ 100% VỐN</span>'
            elif preview_total < 100:
                badge_html = f'<span class="alloc-badge alloc-badge-warn">CÒN THIẾU {100 - preview_total}%</span>'
            else:
                badge_html = f'<span class="alloc-badge alloc-badge-over">VƯỢT QUÁ +{preview_total - 100}%</span>'

            denom = max(preview_total, 100)
            segs_html = []
            legends_html = []
            for a in ASSETS_CONFIG:
                v = cur_vals[a["key"]]
                if v > 0:
                    segs_html.append(
                        f'<div class="stacked-seg" style="width:{(v/denom)*100:.2f}%; background:{a["color"]}; box-shadow:0 0 8px {a["color"]}88;"></div>'
                    )
                legends_html.append(
                    f'<span><i class="legend-dot" style="background:{a["color"]};"></i>{a["short_name"]}: <b>{v}%</b></span>'
                )

            st.markdown(f"""
            <div class="alloc-header-row">
                <span style="font-size:13px; font-weight:800; color:#E2E8F0;">📊 Tỷ lệ danh mục hiện tại</span>
                {badge_html}
            </div>
            <div class="stacked-bar-wrap">{"".join(segs_html)}</div>
            <div class="alloc-legend-row">{"".join(legends_html)}</div>
            """, unsafe_allow_html=True)

            # 5 SLIDER THIẾT KẾ RIÊNG THEO MÀU TỪNG KÊNH
            total_pct = 0
            allocations = {}
            for asset in ASSETS_CONFIG:
                k = asset["key"]
                col_hex = asset["color"]
                ana = st.session_state.round_analytics[k]
                with st.container(key=f"chan_box_{k}"):
                    render_asset_header(k, st.session_state.get(f"alloc_{k}", 0))
                    st.caption(f"TA/FA: {ana['score']}đ • {asset['desc']}")
                    pct = st.slider(
                        f"Tỷ trọng {asset['name']} (%)",
                        min_value=0,
                        max_value=100,
                        step=5,
                        key=f"alloc_{k}",
                        label_visibility="collapsed"
                    )
                    alloc_money = cur_cap * (pct / 100.0)
                    st.markdown(
                        f"<div style='display:flex; justify-content:space-between; font-size:13px;'>"
                        f"<span>Tỷ trọng: <b style='color:{col_hex};'>{pct}%</b></span>"
                        f"<span>Số tiền: <b>{fmt_vnd(alloc_money)}</b></span>"
                        f"</div>"
                        f"<div class='mini-channel-meter'>"
                        f"<div class='mini-channel-fill' style='width:{pct}%; background:{col_hex}; box-shadow:0 0 8px {col_hex};'></div>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                total_pct += pct
                allocations[k] = pct

            # --- TRADING ORDER SYSTEM: LỆNH THỊ TRƯỜNG / GIỚI HẠN / STOP / TAKE PROFIT ---
            with st.expander("📑 TRADING ORDER SYSTEM • Đặt lệnh cho vòng hiện tại", expanded=bool(st.session_state.get("round_order"))):
                st.caption("Lệnh áp dụng cho tỷ trọng của tài sản đã chọn ở vòng này. Đây là mô hình khớp lệnh đơn giản hóa, không phải kết nối sàn chứng khoán thật.")
                asset_labels = {a["key"]: a["name"] for a in ASSETS_CONFIG}
                existing_order = st.session_state.get("round_order") or {}
                order_asset_default = existing_order.get("asset_key", next((a["key"] for a in ASSETS_CONFIG if allocations.get(a["key"], 0) > 0), ASSETS_CONFIG[0]["key"]))
                order_type_options = ["Market Order", "Limit Buy", "Stop Loss", "Take Profit"]
                order_type_default = existing_order.get("type", "Market Order")
                order_cols = st.columns([1.25, 1.1, 1])
                with order_cols[0]:
                    order_asset_choice = st.selectbox("Tài sản", list(asset_labels.keys()), index=list(asset_labels.keys()).index(order_asset_default) if order_asset_default in asset_labels else 0, format_func=lambda key: asset_labels[key], key=f"trade_order_asset_r{st.session_state.current_round}")
                with order_cols[1]:
                    order_type_choice = st.selectbox("Loại lệnh", order_type_options, index=order_type_options.index(order_type_default) if order_type_default in order_type_options else 0, key=f"trade_order_type_r{st.session_state.current_round}")
                with order_cols[2]:
                    order_trigger_pct = st.slider("Ngưỡng (%)", 2, 40, int(existing_order.get("trigger_pct", 10)), 1, key=f"trade_order_trigger_r{st.session_state.current_round}", disabled=(order_type_choice == "Market Order"))
                order_help = {
                    "Market Order": "Khớp ngay theo biến động mô phỏng của vòng.",
                    "Limit Buy": "Chỉ khớp khi tài sản giảm đến ngưỡng đặt mua; nếu chưa chạm, phần vốn này giữ tiền mặt.",
                    "Stop Loss": "Giới hạn mức lỗ của tài sản ở ngưỡng đã chọn khi giá giảm xuyên ngưỡng.",
                    "Take Profit": "Chốt lợi nhuận tại ngưỡng đã chọn khi giá tăng chạm mục tiêu."
                }
                st.caption(order_help[order_type_choice])
                if existing_order and int(existing_order.get("round", -1)) == int(st.session_state.current_round):
                    st.info(f"Lệnh đang đặt: **{existing_order.get('type')}** · {asset_labels.get(existing_order.get('asset_key'), existing_order.get('asset_key'))} · Ngưỡng {existing_order.get('trigger_pct', 0)}%")
                order_btn_cols = st.columns([1, 1])
                with order_btn_cols[0]:
                    if st.button("📥 ĐẶT / CẬP NHẬT LỆNH", key=f"save_trade_order_r{st.session_state.current_round}", type="primary", use_container_width=True, disabled=(allocations.get(order_asset_choice, 0) <= 0)):
                        st.session_state.round_order = {"asset_key": order_asset_choice, "type": order_type_choice, "trigger_pct": int(order_trigger_pct), "round": int(st.session_state.current_round)}
                        st.rerun()
                with order_btn_cols[1]:
                    if st.button("✖️ HỦY LỆNH VÒNG NÀY", key=f"clear_trade_order_r{st.session_state.current_round}", use_container_width=True, disabled=not bool(existing_order)):
                        st.session_state.round_order = None
                        st.rerun()
                if allocations.get(order_asset_choice, 0) <= 0:
                    st.warning("Hãy phân bổ tỷ trọng lớn hơn 0% cho tài sản đã chọn trước khi đặt lệnh.")

            short_key_selected = None
            short_pct_selected = 0
            if st.session_state.diff_key == "hard":
                short_candidates = []
                for a in ASSETS_CONFIG:
                    ana = st.session_state.round_analytics[a["key"]]
                    if ana["rsi"] > 75 or "Phân kỳ đỉnh" in ana["ma_signal"]:
                        short_candidates.append(a["key"])
                rumor_now = st.session_state.current_rumor
                intel_exposed_fake = (not rumor_now["is_real"]) and bool(st.session_state.get("intel_tip")) and ("FAKE NEWS" in st.session_state.intel_tip or "BẪY ÚP BÔ" in st.session_state.intel_tip)
                if intel_exposed_fake and rumor_now["target_key"] not in short_candidates:
                    short_candidates.append(rumor_now["target_key"])
                with st.container(border=True):
                    st.markdown("#### 📉 BÁN KHỐNG • CHỈ DÀNH CHO CHẾ ĐỘ KHÓ")
                    st.caption("Chỉ mở tối đa 1 kênh khi RSI > 75, có tín hiệu phân kỳ đỉnh hoặc Tin Tình Báo đã xác nhận tin đồn giả. Quy mô vị thế tối đa 20% vốn; lỗ bán khống bị giới hạn ở số vốn danh nghĩa.")
                    if short_candidates:
                        short_key_selected = st.selectbox(
                            "Chọn một tài sản để bán khống",
                            [None] + short_candidates,
                            format_func=lambda k: "Không bán khống" if k is None else next(a["name"] for a in ASSETS_CONFIG if a["key"] == k),
                            key=f"short_asset_r{st.session_state.current_round}"
                        )
                        if short_key_selected:
                            short_pct_selected = st.slider("Quy mô vị thế bán khống (% vốn)", 0, 20, 10, 5, key=f"short_pct_r{st.session_state.current_round}")
                            st.info(f"Tín hiệu đủ điều kiện: RSI {st.session_state.round_analytics[short_key_selected]['rsi']} / {st.session_state.round_analytics[short_key_selected]['ma_signal']}")
                    else:
                        st.info("Vòng này chưa có tín hiệu đủ điều kiện để mở vị thế bán khống.")
            else:
                st.caption("📉 Bán khống chỉ khả dụng ở chế độ Khó.")

            hedge_preview = any(allocations.get(a, 0) >= 10 and allocations.get(b, 0) >= 10 for a, b in [("gold", "stocks"), ("bonds", "crypto")])
            if hedge_preview:
                st.caption("🧩 Bạn đang có cặp tài sản phòng hộ. Nếu phiên biến động mạnh và danh mục lỗ, cơ chế có thể giảm 25% phần lỗ và thưởng +3 FC.")

            if st.button(
                f"🎲 CHỐT DANH MỤC VÒNG {st.session_state.current_round}",
                type="primary",
                use_container_width=True,
                disabled=(total_pct != 100)
            ):
                st.session_state.short_asset_key = short_key_selected
                st.session_state.short_pct = short_pct_selected if short_key_selected else 0
                cur_r = st.session_state.current_round
                if cur_r in (2, 4) and cur_r not in st.session_state.fomo_resolved_rounds:
                    st.session_state.pending_allocations = dict(allocations)
                    trigger_sfx("siren")
                    st.session_state.stage = "fomo_event"
                    st.rerun()
                else:
                    execute_round_settlement(allocations, fomo_choice=None)

    with col_right:
        if st.session_state.last_round_results is not None:
            with st.container(border=True):
                st.subheader(f"🧾 Kết Quả Vòng {st.session_state.current_round - 1}")
                if st.session_state.get("last_rumor_verdict"):
                    st.markdown(f"<div style='font-size:13.5px; margin-bottom:8px; color:#E9D5FF;'>{st.session_state.last_rumor_verdict}</div>", unsafe_allow_html=True)
                last_order = st.session_state.get("last_round_order_result")
                if last_order and last_order.get("round") == st.session_state.current_round - 1:
                    st.info(f"📑 Trading Order: {last_order.get('type')} · {last_order.get('asset_name','')} — **{last_order.get('status','')}**")
                for r in st.session_state.last_round_results:
                    if r["Vốn đặt"] > 0:
                        color = "#34D399" if r["Lời / Lỗ"] >= 0 else "#F87171"
                        pct_txt = f"{r['Biến động']:+.1f}% " if r["Biến động"] != 0 else ""
                        st.markdown(
                            f"**{r['Danh mục']}** ({r['Tỷ trọng']}): "
                            f"<span style='color:{color}; font-weight:800;'>{pct_txt}({r['Lời / Lỗ']:+,.0f} đ)</span>",
                            unsafe_allow_html=True
                        )

        with st.container(border=True):
            st.subheader("📊 Hành Trình Vốn & Mục Tiêu")
            df_hist = pd.DataFrame(st.session_state.history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Tổng vốn (triệu)"],
                mode="lines+markers",
                name=f"Vốn của {p_name}",
                fill="tozeroy",
                fillcolor="rgba(56, 189, 248, 0.14)",
                line=dict(color="#38BDF8", width=3.5),
                marker=dict(size=8, color="#00F5D4", line=dict(width=1.5, color="#050811"))
            ))
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Mục tiêu (triệu)"],
                mode="lines",
                name="Mốc thắng",
                line=dict(color="#FBBF24", dash="dash", width=2.5)
            ))
            ghost = get_ghost_history(st.session_state.seed_code, p_name)
            if ghost and ghost.get("history"):
                ghost_df = pd.DataFrame(ghost["history"])
                if "Vòng" in ghost_df and "Tổng vốn (triệu)" in ghost_df:
                    fig.add_trace(go.Scatter(x=ghost_df["Vòng"], y=ghost_df["Tổng vốn (triệu)"], mode="lines", name=f"👻 Ghost: {ghost['name']}", line=dict(color="rgba(203,213,225,0.55)", width=2, dash="dot")))
            rival_colors = {"shark":"#FB7185", "professor":"#34D399", "ghost":"#A78BFA", "whale":"#FBBF24"}
            for rival in st.session_state.get("rivals", []):
                rival_df = pd.DataFrame(rival.get("history", []))
                if not rival_df.empty:
                    fig.add_trace(go.Scatter(x=rival_df["Vòng"], y=rival_df["Tổng vốn (triệu)"], mode="lines", name=f"{rival['avatar']} {rival['name']}", line=dict(color=rival_colors.get(rival['id'], "#94A3B8"), width=1.8, dash="dot")))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15,23,42,0.45)",
                font=dict(color="#F8FAFC"),
                height=230,
                margin=dict(l=8, r=8, t=8, b=8),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig, use_container_width=True, key="chart_playing_journey")

        if st.button("🔄 Đổi chế độ / Nhập mã trận đấu khác", use_container_width=True):
            st.session_state.stage = "select_difficulty"
            st.rerun()

# ==============================================================================
# GIAI ĐOẠN 4: TỔNG KẾT — THẺ THÀNH TÍCH 3D ÁNH KIM + HỒ SƠ + BXH CÁ MẬP
# ==============================================================================
elif st.session_state.stage == "gameover":
    p_name = st.session_state.player_name
    final_cap = st.session_state.current_capital
    init_cap = st.session_state.initial_capital
    final_profit = final_cap - init_cap
    roi_pct = (final_profit / max(1, init_cap)) * 100.0
    target_profit = st.session_state.target_profit
    diff_cfg = ALL_MODES[st.session_state.diff_key]
    is_victory = final_profit >= target_profit
    eq = st.session_state.equipped_accessories

    archetype = analyze_investment_archetype(st.session_state.alloc_history)
    if st.session_state.get("historical_replay_key"):
        replay_cfg = HISTORICAL_REPLAY_CONFIG.get(st.session_state.historical_replay_key, {})
        st.success(f"🕰️ SỰ KIỆN LỊCH SỬ ĐƯỢC TIẾT LỘ: **{replay_cfg.get('label', 'Mô phỏng lịch sử')}**. {replay_cfg.get('reveal', '')}")
    if st.session_state.get("is_daily_challenge"):
        st.info(f"📅 Bạn đã hoàn thành DAILY CHALLENGE ngày {st.session_state.get('daily_date')}. Mã dùng chung: {st.session_state.seed_code}.")
    match_token = f"{st.session_state.match_counter}_{st.session_state.seed_code}"
    if st.session_state.get("reward_granted_token") != match_token:
        if is_victory and st.session_state.diff_key == "student":
            unlock_achievement("rags_to_riches")
        if is_victory and st.session_state.diff_key == "debt":
            unlock_achievement("debt_slayer")
        if st.session_state.rounds_lost_count == 0 and len(st.session_state.alloc_history) >= st.session_state.max_rounds:
            unlock_achievement("diamond_fortress")
        if roi_pct >= 100.0:
            unlock_achievement("whale_roi")

        base_fc = max(5, int(max(0, roi_pct) * 0.75) + (25 if is_victory else 5))
        fc_mult = 1.0
        if "briefcase" in eq:
            fc_mult += 0.15
        if "founder_aura" in eq:
            fc_mult += 0.20

        requested_fc = int(round(base_fc * fc_mult))
        earned_fc = mint_fincoin(p_name, requested_fc, f"Thưởng hoàn thành trận {st.session_state.seed_code}")
        st.session_state.last_earned_fc = earned_fc
        st.session_state.reward_granted_token = match_token
        save_player_profile()
        record_to_leaderboard(p_name, archetype["title"], diff_cfg["name"], final_profit, roi_pct)
        st.rerun()

    earned_fc = st.session_state.get("last_earned_fc", 10)
    earned_title = (
        ("💎 ĐẾ VƯƠNG ĐẦU TƯ PHỐ FIN-CITY" if final_profit >= target_profit * 1.6 else diff_cfg["win_title"])
        if is_victory else "🔥 CHIẾN BINH VƯỢT BÃO FIN-CITY"
    )

    if is_victory:
        st.session_state.world_mood = "win"
        st.balloons()
        render_interactive_meo_fin(
            "npc_rich",
            p_name,
            f"CHÚC MỪNG <span class='hl-orange'>{p_name.upper()}</span>! Bạn lãi <span class='hl-green'>+{fmt_tr(final_profit)}</span> ({roi_pct:+.1f}%), "
            f"nhận thưởng <span class='hl-orange'>+{earned_fc} 🪙 FinCoin</span>! Nghiêng tấm <span class='hl-blue'>Thẻ Thành Tích 3D</span> bên dưới và gửi mã <span class='hl-blue'>{st.session_state.seed_code}</span> cho bạn bè nhé!",
            equipped_items=st.session_state.equipped_accessories,
            sound_enabled=st.session_state.sound_enabled,
            dialogue_id="win_dlg"
        )
    else:
        st.session_state.world_mood = "lose"
        shortfall = target_profit - final_profit
        render_interactive_meo_fin(
            "npc_sad",
            p_name,
            f"Tiếc quá <span class='hl-orange'>{p_name}</span> ơi... Bạn còn thiếu <span class='hl-red'>{fmt_tr(shortfall)}</span> so với mục tiêu, "
            f"nhưng mình vẫn tặng bạn <span class='hl-orange'>+{earned_fc} 🪙 FinCoin</span> khích lệ! Bạn có thể bấm <span class='hl-blue'>Đấu Lại Đúng Mã Này</span> để phục thù nhé!",
            equipped_items=st.session_state.equipped_accessories,
            sound_enabled=st.session_state.sound_enabled,
            dialogue_id="lose_dlg"
        )

    col_card3d, col_arch, col_lb = st.columns([1.05, 1.05, 1.15])

    with col_card3d:
        render_holo_3d_card(
            player_name=p_name,
            vip_title=st.session_state.get("vip_badge_title"),
            earned_title=earned_title,
            archetype_title=archetype["title"],
            diff_name=diff_cfg["name"],
            seed_code=st.session_state.seed_code,
            final_cap=final_cap,
            roi_pct=roi_pct,
            earned_fc=earned_fc,
            is_victory=is_victory,
            npc_mood="npc_rich" if is_victory else "npc_sad",
            equipped_items=st.session_state.equipped_accessories
        )

    with col_arch:
        st.markdown(
            f"""
            <div class="archetype-box">
                <div style="font-size:12px; letter-spacing:1.2px; color:#D8B4FE; font-weight:800;">🧬 HỒ SƠ TÍNH CÁCH TÀI CHÍNH</div>
                <div style="font-size:20px; font-weight:900; color:#FBBF24; margin:5px 0;">{archetype['title']}</div>
                <div style="font-size:13.5px; color:#E2E8F0; font-style:italic; margin-bottom:8px;">"{archetype['tagline']}"</div>
                <div style="font-size:13px; color:#CBD5E1; line-height:1.48;">
                    ✅ <b>Điểm mạnh:</b> {archetype['strength']}<br>
                    💡 <b>Lời khuyên từ Mèo Fin:</b> {archetype['advice']}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Post-mortem từ lịch sử quyết định thực tế của trận đấu.
        audits = st.session_state.get("round_audit", [])
        if audits:
            best_round = max(audits, key=lambda a: (a.get("pnl", 0) / max(1, init_cap)) + 0.08 * a.get("alignment", 0))
            risky_lessons = [
                a for a in audits
                if a.get("fomo_choice") == "A"
                or (a.get("rumor_fake") and a.get("allocations", {}).get(a.get("rumor_target"), 0) >= 20)
                or any(
                    a.get("allocations", {}).get(k, 0) >= 20
                    and a.get("analytics", {}).get(k, {}).get("rsi", 50) > 75
                    and a.get("outcomes", {}).get(k, 0) < 0
                    for k in a.get("allocations", {})
                )
            ]
            worst_round = min(risky_lessons or audits, key=lambda a: a.get("pnl", 0))
            best_asset_key = max(best_round.get("allocations", {}), key=lambda k: best_round.get("allocations", {}).get(k, 0) * best_round.get("analytics", {}).get(k, {}).get("score", 0))
            best_asset_name = next((a["name"] for a in ASSETS_CONFIG if a["key"] == best_asset_key), best_asset_key)
            worst_target = worst_round.get("rumor_target")
            worst_target_name = next((a["name"] for a in ASSETS_CONFIG if a["key"] == worst_target), worst_target)
            st.markdown("#### 🐱 Mèo Fin • Post-Mortem Review")
            with st.container(border=True):
                st.markdown(f"**🏆 Nước đi xuất sắc nhất — Vòng {best_round['round']}**")
                st.write(f"Lãi/lỗ vòng: {best_round['pnl']:+,.0f} đ. Kênh được phân bổ nổi bật: {best_asset_name}; độ khớp TA/FA danh mục: {best_round.get('alignment', 0):+.2f}.")
                st.markdown(f"**🧠 Bài học đắt giá nhất — Vòng {worst_round['round']}**")
                st.write(f"Lãi/lỗ vòng: {worst_round['pnl']:+,.0f} đ. Tình huống liên quan đến {('FOMO' if worst_round.get('fomo_choice') == 'A' else 'tin đồn giả / phân bổ rủi ro' if worst_round.get('rumor_fake') else 'biến động thị trường')}; kênh tin đồn: {worst_target_name}.")
                st.caption("Đây là đánh giá mô phỏng dựa trên dữ liệu và quyết định của trận; không phải khuyến nghị đầu tư thực tế.")

        with st.container(border=True):
            st.subheader(f"📈 Biểu Đồ Vốn Của {p_name}")
            df_hist = pd.DataFrame(st.session_state.history)
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Tổng vốn (triệu)"],
                mode="lines+markers",
                name=f"Vốn của {p_name}",
                fill="tozeroy",
                fillcolor="rgba(52, 211, 153, 0.14)" if is_victory else "rgba(248, 113, 113, 0.14)",
                line=dict(color="#34D399" if is_victory else "#F87171", width=3.5)
            ))
            fig.add_trace(go.Scatter(
                x=df_hist["Vòng"],
                y=df_hist["Mục tiêu (triệu)"],
                mode="lines",
                name="Mục tiêu yêu cầu",
                line=dict(color="#FBBF24", dash="dash", width=2.5)
            ))
            ghost = get_ghost_history(st.session_state.seed_code, p_name)
            if ghost and ghost.get("history"):
                ghost_df = pd.DataFrame(ghost["history"])
                if "Vòng" in ghost_df and "Tổng vốn (triệu)" in ghost_df:
                    fig.add_trace(go.Scatter(x=ghost_df["Vòng"], y=ghost_df["Tổng vốn (triệu)"], mode="lines", name=f"👻 Ghost: {ghost['name']}", line=dict(color="rgba(203,213,225,0.55)", width=2, dash="dot")))
            rival_colors = {"shark":"#FB7185", "professor":"#34D399", "ghost":"#A78BFA", "whale":"#FBBF24"}
            for rival in st.session_state.get("rivals", []):
                rival_df = pd.DataFrame(rival.get("history", []))
                if not rival_df.empty:
                    fig.add_trace(go.Scatter(x=rival_df["Vòng"], y=rival_df["Tổng vốn (triệu)"], mode="lines", name=f"{rival['avatar']} {rival['name']}", line=dict(color=rival_colors.get(rival['id'], "#94A3B8"), width=1.8, dash="dot")))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15,23,42,0.45)",
                font=dict(color="#F8FAFC"),
                height=195,
                margin=dict(l=8, r=8, t=8, b=8)
            )
            st.plotly_chart(fig, use_container_width=True, key="chart_gameover_journey")

    with col_lb:
        with st.container(border=True):
            st.subheader("⚔️ KẾT QUẢ ĐỐI ĐẦU VỚI NPC RIVAL")
            rival_final_rows = [{"Đối thủ": f"{r['avatar']} {r['name']}", "Vốn cuối": fmt_vnd(r['capital']), "ROI": f"{((r['capital'] / max(1, init_cap))-1)*100:+.1f}%"} for r in st.session_state.get("rivals", [])]
            rival_final_rows.append({"Đối thủ": f"{st.session_state.avatar_config.get('icon', '🐱')} {p_name} (Bạn)", "Vốn cuối": fmt_vnd(final_cap), "ROI": f"{roi_pct:+.1f}%"})
            rival_final_rows.sort(key=lambda row: float(row["ROI"].replace("%", "").replace("+", "")), reverse=True)
            st.dataframe(pd.DataFrame(rival_final_rows), use_container_width=True, hide_index=True, height=190)
            user_rank = next((i + 1 for i, row in enumerate(rival_final_rows) if "(Bạn)" in row["Đối thủ"]), len(rival_final_rows))
            st.info(f"Bạn xếp hạng **#{user_rank}/{len(rival_final_rows)}** trong cuộc đua với các NPC Rival của trận này.")
        with st.container(border=True):
            st.subheader("🏆 Bảng Xếp Hạng Cá Mập (Top ROI %)")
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
                    "Chế Độ": entry["diff"],
                    "ROI": f"{entry['roi']:+.1f}%"
                })
            st.dataframe(pd.DataFrame(lb_rows), use_container_width=True, hide_index=True, height=345)
            if st.session_state.get("is_daily_challenge"):
                st.markdown("#### 📅 BXH DAILY CHALLENGE HÔM NAY")
                daily_rows = get_daily_leaderboard(st.session_state.get("daily_date"), 10)
                if daily_rows:
                    st.dataframe(pd.DataFrame([{"Hạng": i + 1, "Cư dân": r["name"], "ROI": f"{float(r['roi']):+.1f}%"} for i, r in enumerate(daily_rows)]), use_container_width=True, hide_index=True, height=220)
                else:
                    st.caption("Chưa có kết quả Daily Challenge được lưu.")

    st.markdown("#### 🔗 GỬI LINK THÁCH ĐẤU CHO BẠN BÈ")
    challenge_payload = json.dumps({"seed": st.session_state.seed_code, "mode": st.session_state.diff_key})
    challenge_html = f"""
    <div style="display:flex;gap:10px;align-items:center;background:rgba(15,23,42,.82);border:1px solid rgba(56,189,248,.45);border-radius:12px;padding:10px;color:#e2e8f0;font-family:Arial,sans-serif;">
      <span style="flex:1;font-size:12px;overflow-wrap:anywhere;">Mã trận: <b>{st.session_state.seed_code}</b> • Chế độ: <b>{st.session_state.diff_key}</b></span>
      <button id="copyChallenge" style="background:#06b6d4;color:#03111b;border:0;border-radius:8px;padding:9px 13px;font-weight:800;cursor:pointer;">📋 Copy Link</button>
      <span id="copyStatus" style="font-size:11px;color:#86efac;"></span>
    </div>
    <script>
      const payload = {challenge_payload};
      document.getElementById('copyChallenge').addEventListener('click', async () => {{
        const u = new URL(window.parent.location.href);
        u.search = '';
        u.searchParams.set('seed', payload.seed);
        u.searchParams.set('mode', payload.mode);
        try {{ await navigator.clipboard.writeText(u.toString()); document.getElementById('copyStatus').textContent = 'Đã copy!'; }}
        catch (e) {{ document.getElementById('copyStatus').textContent = u.toString(); }}
      }});
    </script>
    """
    components.html(challenge_html, height=65)

    b1, b2, b3 = st.columns([1.3, 1.3, 1.1])
    if b1.button("🔁 CHƠI TRẬN MỚI (MÃ MỚI)", type="primary", use_container_width=True):
        start_new_game(st.session_state.diff_key, "")
        st.rerun()
    if b2.button(f"⚔️ ĐẤU LẠI MÃ {st.session_state.seed_code}", use_container_width=True):
        start_new_game(st.session_state.diff_key, st.session_state.seed_code)
        st.rerun()
    if b3.button("🎯 ĐỔI CHẾ ĐỘ / NHẬP MÃ", use_container_width=True):
        st.session_state.stage = "select_difficulty"
        st.rerun()
        
render_fx_layer()
