import base64
import json
import os
import time
import streamlit as st
import streamlit.components.v1 as components

VALID_SFX = {"click", "buy", "coin", "win", "lose", "levelup", "alert"}


@st.cache_data(show_spinner=False)
def _load_mp3_b64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def queue_sfx(name: str):
    """Đưa 1 hiệu ứng âm thanh vào hàng đợi để phát ở lượt render kế tiếp."""
    if name not in VALID_SFX:
        return
    q = st.session_state.setdefault("_fin_sfx_queue", [])
    q.append(name)


_AUDIO_HTML = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;background:transparent;">
<script>
(function () {
    const CFG = __CONFIG__;

    // Ẩn iframe điều khiển âm thanh (0px, không chiếm chỗ giao diện)
    try {
        if (window.frameElement) {
            window.frameElement.style.cssText =
                "display:none;width:0;height:0;border:none;pointer-events:none;position:fixed;";
        }
    } catch (e) {}

    let parentWin = window;
    let parentDoc = document;
    try {
        if (window.parent && window.parent.document) {
            parentWin = window.parent;
            parentDoc = window.parent.document;
        }
    } catch (e) {}

    const E = parentWin.__FIN_AUDIO__ = parentWin.__FIN_AUDIO__ || {
        ctx: null,
        master: null,
        sfxGain: null,
        noiseBuf: null,
        seqTimer: null,
        step: 0,
        bpm: 114,
        mood: "neutral",
        enabled: true,
        volume: 0.42,
        mp3El: null,
        mp3Active: false,
        bound: false,
        lastNonce: 0,
        unlocked: false
    };

    const MOODS = {
        neutral: {
            bpm: 114,
            bass: [110.0, 87.31, 130.81, 98.0],          // Am - F - C - G
            arp: [0, 7, 12, 15, 12, 7, 10, 7],
            cutoff: 1700,
            wave: "triangle"
        },
        bull: {
            bpm: 128,
            bass: [130.81, 98.0, 110.0, 87.31],          // C - G - Am - F
            arp: [0, 4, 7, 12, 16, 12, 7, 4],
            cutoff: 2400,
            wave: "sawtooth"
        },
        bear: {
            bpm: 96,
            bass: [82.41, 87.31, 73.42, 82.41],          // Em - F - Dm - Em
            arp: [0, 1, 7, 12, 7, 1, 3, 0],
            cutoff: 1050,
            wave: "triangle"
        }
    };

    function showHint(show) {
        try {
            let el = parentDoc.getElementById("fin-audio-hint");
            if (!show) {
                if (el) el.remove();
                return;
            }
            if (el) return;
            el = parentDoc.createElement("div");
            el.id = "fin-audio-hint";
            el.textContent = "🎧 Chạm màn hình để bật nhạc nền";
            el.style.cssText = [
                "position:fixed",
                "left:16px",
                "bottom:16px",
                "z-index:99999",
                "padding:8px 14px",
                "border-radius:999px",
                "background:rgba(9,14,42,0.88)",
                "border:1px solid rgba(34,211,238,0.75)",
                "color:#cffafe",
                "font:700 12px/1.2 system-ui,sans-serif",
                "letter-spacing:0.3px",
                "box-shadow:0 0 18px rgba(34,211,238,0.38)",
                "cursor:pointer",
                "user-select:none"
            ].join(";");
            parentDoc.body.appendChild(el);
        } catch (e) {}
    }

    function ensureCtx() {
        if (!E.ctx) {
            const AC = parentWin.AudioContext || parentWin.webkitAudioContext;
            if (!AC) return null;
            E.ctx = new AC();
            E.master = E.ctx.createGain();
            E.sfxGain = E.ctx.createGain();
            E.master.gain.value = E.enabled ? E.volume : 0;
            E.sfxGain.gain.value = E.enabled ? 0.55 : 0;
            E.master.connect(E.ctx.destination);
            E.sfxGain.connect(E.ctx.destination);

            // Tạo noise buffer dùng chung cho hi-hat / snare
            const len = E.ctx.sampleRate;
            const buf = E.ctx.createBuffer(1, len, E.ctx.sampleRate);
            const data = buf.getChannelData(0);
            for (let i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
            E.noiseBuf = buf;
        }
        return E.ctx;
    }

    function playKick(t) {
        const osc = E.ctx.createOscillator();
        const g = E.ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(145, t);
        osc.frequency.exponentialRampToValueAtTime(42, t + 0.13);
        g.gain.setValueAtTime(0.32, t);
        g.gain.exponentialRampToValueAtTime(0.001, t + 0.15);
        osc.connect(g); g.connect(E.master);
        osc.start(t); osc.stop(t + 0.16);
    }

    function playNoise(t, dur, freq, filterType, vol) {
        if (!E.noiseBuf) return;
        const src = E.ctx.createBufferSource();
        src.buffer = E.noiseBuf;
        const flt = E.ctx.createBiquadFilter();
        flt.type = filterType;
        flt.frequency.value = freq;
        const g = E.ctx.createGain();
        g.gain.setValueAtTime(vol, t);
        g.gain.exponentialRampToValueAtTime(0.001, t + dur);
        src.connect(flt); flt.connect(g); g.connect(E.master);
        src.start(t); src.stop(t + dur + 0.01);
    }

    function playBass(t, freq, dur) {
        const osc = E.ctx.createOscillator();
        const flt = E.ctx.createBiquadFilter();
        const g = E.ctx.createGain();
        osc.type = "sawtooth";
        osc.frequency.setValueAtTime(freq, t);
        flt.type = "lowpass";
        flt.frequency.setValueAtTime(520, t);
        flt.frequency.exponentialRampToValueAtTime(190, t + dur);
        g.gain.setValueAtTime(0.14, t);
        g.gain.exponentialRampToValueAtTime(0.001, t + dur);
        osc.connect(flt); flt.connect(g); g.connect(E.master);
        osc.start(t); osc.stop(t + dur + 0.02);
    }

    function playArp(t, freq, dur, wave, cutoff) {
        const osc = E.ctx.createOscillator();
        const flt = E.ctx.createBiquadFilter();
        const g = E.ctx.createGain();
        osc.type = wave;
        osc.frequency.setValueAtTime(freq, t);
        flt.type = "lowpass";
        flt.frequency.value = cutoff;
        g.gain.setValueAtTime(0.055, t);
        g.gain.exponentialRampToValueAtTime(0.001, t + dur);
        osc.connect(flt); flt.connect(g); g.connect(E.master);
        osc.start(t); osc.stop(t + dur + 0.02);
    }

    function stopSeq() {
        if (E.seqTimer) {
            clearInterval(E.seqTimer);
            E.seqTimer = null;
        }
    }

    function startSeq() {
        stopSeq();
        if (!E.enabled || E.mp3Active) return;
        const m = MOODS[E.mood] || MOODS.neutral;
        E.bpm = m.bpm;
        const stepMs = 60000 / m.bpm / 4;
        E.seqTimer = setInterval(() => {
            if (!E.enabled || E.mp3Active || !E.ctx || E.ctx.state !== "running") return;
            const now = E.ctx.currentTime + 0.01;
            const s = E.step % 16;
            const bar = Math.floor(E.step / 16) % m.bass.length;
            const root = m.bass[bar];

            if (s % 4 === 0) playKick(now);
            if (s === 4 || s === 12) playNoise(now, 0.09, 1700, "bandpass", 0.085);
            if (s % 2 === 1) playNoise(now, 0.032, 7200, "highpass", 0.032);
            if (s % 2 === 0) playBass(now, root * (s % 4 === 2 ? 1.0 : 0.5), stepMs / 1000 * 1.6);

            const semi = m.arp[s % m.arp.length];
            const arpFreq = root * 2 * Math.pow(2, semi / 12);
            playArp(now, arpFreq, stepMs / 1000 * 1.45, m.wave, m.cutoff);

            E.step++;
        }, stepMs);
    }

    function tone(freqs, stepDur, wave, vol) {
        if (!E.enabled) return;
        const ctx = ensureCtx();
        if (!ctx || ctx.state !== "running") return;
        let t = ctx.currentTime;
        freqs.forEach((f, idx) => {
            const osc = ctx.createOscillator();
            const g = ctx.createGain();
            osc.type = wave || "triangle";
            osc.frequency.setValueAtTime(f, t + idx * stepDur);
            g.gain.setValueAtTime(vol || 0.16, t + idx * stepDur);
            g.gain.exponentialRampToValueAtTime(0.001, t + idx * stepDur + stepDur * 1.35);
            osc.connect(g); g.connect(E.sfxGain);
            osc.start(t + idx * stepDur);
            osc.stop(t + idx * stepDur + stepDur * 1.45);
        });
    }

    E.playSfx = function (name) {
        if (!E.enabled) return;
        const ctx = ensureCtx();
        if (!ctx || ctx.state !== "running") return;
        switch (name) {
            case "click":   tone([780, 1180], 0.03, "sine", 0.10); break;
            case "coin":    tone([988, 1319], 0.06, "triangle", 0.18); break;
            case "buy":     tone([523, 659, 988], 0.055, "triangle", 0.18); break;
            case "win":     tone([523, 659, 784, 1047], 0.085, "triangle", 0.22); break;
            case "lose":    tone([330, 294, 247, 196], 0.11, "sawtooth", 0.12); break;
            case "levelup": tone([440, 554, 659, 880, 1109], 0.075, "triangle", 0.22); break;
            case "alert":   tone([880, 622, 880], 0.06, "square", 0.08); break;
        }
    };

    function applyState() {
        if (E.mp3El) {
            E.mp3El.volume = Math.max(0, Math.min(1, E.volume * 0.85));
            if (E.enabled && E.unlocked) {
                E.mp3El.play().then(() => {
                    showHint(false);
                }).catch(() => {
                    showHint(true);
                });
            } else {
                E.mp3El.pause();
            }
        }
        if (E.ctx) {
            const now = E.ctx.currentTime;
            E.master.gain.setTargetAtTime(E.enabled ? E.volume : 0, now, 0.05);
            E.sfxGain.gain.setTargetAtTime(E.enabled ? 0.55 : 0, now, 0.04);
        }
        if (!E.enabled) {
            stopSeq();
            showHint(false);
        } else if (!E.mp3Active) {
            if (E.ctx && E.ctx.state === "running") {
                showHint(false);
                startSeq();
            } else {
                showHint(true);
            }
        }
    }

    function unlockAndPlay() {
        E.unlocked = true;
        const ctx = ensureCtx();
        if (ctx && ctx.state === "suspended") {
            ctx.resume().then(() => applyState()).catch(() => {});
        } else {
            applyState();
        }
    }

    // Nạp file MP3 thật nếu được cung cấp (chỉ tạo 1 lần cho cả phiên)
    if (CFG.mp3Data) {
        if (E.mp3El) { try { E.mp3El.pause(); } catch (e) {} }
        const audio = new parentWin.Audio("data:audio/mpeg;base64," + CFG.mp3Data);
        audio.loop = true;
        audio.preload = "auto";
        E.mp3El = audio;
        E.mp3Active = true;
        stopSeq();
    }

    const moodChanged = E.mood !== CFG.mood;
    E.mood = CFG.mood || "neutral";
    E.enabled = !!CFG.enabled;
    E.volume = typeof CFG.volume === "number" ? CFG.volume : 0.42;

    if (moodChanged && E.enabled && !E.mp3Active && E.ctx && E.ctx.state === "running") {
        startSeq();
    }

    // Gắn sự kiện click 1 lần duy nhất lên trang game để mở khóa autoplay + phát tiếng click nút
    if (!E.bound) {
        E.bound = true;
        parentDoc.addEventListener("pointerdown", function (ev) {
            unlockAndPlay();
            const btn = ev.target && ev.target.closest
                ? ev.target.closest('button, [role="button"], [data-baseweb="tab"]')
                : null;
            if (btn && E.enabled) {
                setTimeout(() => E.playSfx("click"), 0);
            }
        }, true);
    }

    applyState();

    // Thử tự phát nếu người chơi đã chạm màn hình ở Intro trước đó
    if (E.enabled && navigator.userActivation && navigator.userActivation.hasBeenActive) {
        unlockAndPlay();
    }

    // Phát hàng đợi SFX từ Python (chỉ chạy đúng 1 lần theo nonce)
    if (CFG.nonce && CFG.nonce !== E.lastNonce) {
        E.lastNonce = CFG.nonce;
        if (Array.isArray(CFG.events) && CFG.events.length > 0 && E.enabled) {
            unlockAndPlay();
            CFG.events.forEach((evName, idx) => {
                setTimeout(() => E.playSfx(evName), idx * 140);
            });
        }
    }
})();
</script>
</body></html>
"""


def sync_game_audio(enabled: bool = True, mood: str = "neutral", volume: float = 0.42, bgm_mp3_path: str | None = None):
    """Đồng bộ nhạc nền + hiệu ứng game mà không bị phát lại khi Streamlit rerun."""
    events = st.session_state.pop("_fin_sfx_queue", [])
    mp3_data = ""
    if bgm_mp3_path and os.path.exists(bgm_mp3_path) and not st.session_state.get("_fin_bgm_mp3_sent"):
        mp3_data = _load_mp3_b64(bgm_mp3_path)
        st.session_state["_fin_bgm_mp3_sent"] = True

    cfg = {
        "enabled": bool(enabled),
        "mood": mood if mood in ("neutral", "bull", "bear") else "neutral",
        "volume": float(max(0.0, min(1.0, volume))),
        "mp3Data": mp3_data,
        "events": events,
        "nonce": time.time(),
    }
    html_code = _AUDIO_HTML.replace("__CONFIG__", json.dumps(cfg))
    components.html(html_code, height=0)
