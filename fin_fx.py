import json
import time
import streamlit as st
import streamlit.components.v1 as components

VALID_FX = {"win", "jackpot", "shield", "lose"}

FX_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;background:transparent;">
<script>
(function () {
    const FX = __PAYLOAD__;
    const REDUCED = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    try {
        if (window.frameElement) {
            window.frameElement.style.cssText =
                "display:none;width:0;height:0;border:none;pointer-events:none;position:fixed;";
        }
    } catch (e) {}

    let parentWin = null;
    let parentDoc = null;
    try {
        if (window.parent && window.parent.document && window.parent.document.body) {
            parentWin = window.parent;
            parentDoc = window.parent.document;
        } else {
            return;
        }
    } catch (e) {
        return;
    }

    // Chống chạy lặp lại cùng một sự kiện nếu DOM không đổi
    if (parentWin.__FIN_FX_LAST_ID__ === FX.id) return;
    parentWin.__FIN_FX_LAST_ID__ = FX.id;

    // Dọn overlay cũ nếu sự kiện mới tới sát nhau
    if (typeof parentWin.__FIN_FX_CLEANUP__ === "function") {
        try { parentWin.__FIN_FX_CLEANUP__(); } catch (e) {}
    }

    const PALETTES = {
        win:     ["#22d3ee", "#4ade80", "#fde047", "#f472b6", "#ffffff"],
        jackpot: ["#fde047", "#fbbf24", "#fb923c", "#f472b6", "#22d3ee", "#ffffff"],
        shield:  ["#67e8f9", "#22d3ee", "#38bdf8", "#818cf8", "#ecfeff"],
        lose:    ["#fb7185", "#f43f5e", "#fda4af"]
    };

    const TEXT_COLORS = {
        win:     { fg: "#4ade80", glow: "rgba(74, 222, 128, 0.78)", border: "rgba(74, 222, 128, 0.72)" },
        jackpot: { fg: "#fde047", glow: "rgba(253, 224, 71, 0.85)", border: "rgba(251, 191, 36, 0.88)" },
        shield:  { fg: "#67e8f9", glow: "rgba(56, 189, 248, 0.85)", border: "rgba(103, 232, 249, 0.85)" },
        lose:    { fg: "#fb7185", glow: "rgba(244, 63, 94, 0.80)",  border: "rgba(251, 113, 133, 0.80)" }
    };

    const root = parentDoc.createElement("div");
    root.id = "fin-fx-overlay";
    root.style.cssText = [
        "position:fixed",
        "inset:0",
        "width:100vw",
        "height:100vh",
        "z-index:999995",
        "pointer-events:none",
        "overflow:hidden"
    ].join(";");
    parentDoc.body.appendChild(root);

    const canvas = parentDoc.createElement("canvas");
    canvas.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;";
    root.appendChild(canvas);

    let rafId = null;
    let timers = [];
    let cleaned = false;

    function addTimer(fn, ms) {
        const t = setTimeout(fn, ms);
        timers.push(t);
        return t;
    }

    function cleanup() {
        if (cleaned) return;
        cleaned = true;
        timers.forEach((t) => clearTimeout(t));
        timers = [];
        if (rafId) cancelAnimationFrame(rafId);
        if (root.parentNode) root.parentNode.removeChild(root);
    }
    parentWin.__FIN_FX_CLEANUP__ = cleanup;

    // 1. Số lãi/lỗ bay nổi giữa màn hình
    if (FX.label) {
        const tc = TEXT_COLORS[FX.type] || TEXT_COLORS.win;
        const pop = parentDoc.createElement("div");
        pop.style.cssText = [
            "position:absolute",
            "left:50%",
            "top:40%",
            "transform:translate(-50%, -50%)",
            "display:flex",
            "flex-direction:column",
            "align-items:center",
            "gap:4px",
            "padding:10px 24px",
            "border-radius:16px",
            "background:rgba(9, 13, 36, 0.84)",
            `border:1.5px solid ${tc.border}`,
            `box-shadow:0 0 28px ${tc.glow}, 0 12px 32px rgba(0,0,0,0.45)`,
            "backdrop-filter:blur(8px)",
            "text-align:center",
            "will-change:transform,opacity"
        ].join(";");

        if (FX.sublabel) {
            const sub = parentDoc.createElement("div");
            sub.textContent = FX.sublabel;
            sub.style.cssText = [
                "font:700 11px/1.2 'JetBrains Mono', monospace",
                "letter-spacing:1.6px",
                "color:#e2e8f0",
                "text-transform:uppercase"
            ].join(";");
            pop.appendChild(sub);
        }

        const val = parentDoc.createElement("div");
        val.textContent = FX.label;
        val.style.cssText = [
            "font:800 clamp(22px, 3.2vw, 34px)/1.1 'Chakra Petch', 'Nunito', sans-serif",
            `color:${tc.fg}`,
            `text-shadow:0 0 16px ${tc.glow}`
        ].join(";");
        pop.appendChild(val);

        root.appendChild(pop);

        if (typeof pop.animate === "function") {
            const up = FX.type === "lose" ? 28 : -86;
            pop.animate(
                [
                    { transform: "translate(-50%, -30%) scale(0.72)", opacity: 0 },
                    { transform: "translate(-50%, -55%) scale(1.08)", opacity: 1, offset: 0.16 },
                    { transform: "translate(-50%, -62%) scale(1.0)",  opacity: 1, offset: 0.68 },
                    { transform: `translate(-50%, calc(-50% + ${up}px)) scale(0.94)`, opacity: 0 }
                ],
                { duration: FX.type === "jackpot" ? 2500 : 1950, easing: "cubic-bezier(0.22, 1, 0.36, 1)", fill: "forwards" }
            );
        }
    }

    // 2. Hiệu ứng viền nháy / sóng khiên / rung nhẹ màn hình
    if (FX.type === "shield") {
        const ring = parentDoc.createElement("div");
        ring.style.cssText = [
            "position:absolute",
            "left:50%",
            "top:50%",
            "width:120px",
            "height:120px",
            "border-radius:50%",
            "border:3px solid rgba(103, 232, 249, 0.95)",
            "box-shadow:0 0 40px rgba(34, 211, 238, 0.85), inset 0 0 36px rgba(56, 189, 248, 0.55)",
            "transform:translate(-50%, -50%) scale(0.2)"
        ].join(";");
        root.appendChild(ring);
        if (typeof ring.animate === "function") {
            ring.animate(
                [
                    { transform: "translate(-50%, -50%) scale(0.2)", opacity: 0.95 },
                    { transform: "translate(-50%, -50%) scale(12)",  opacity: 0 }
                ],
                { duration: 950, easing: "cubic-bezier(0.16, 1, 0.3, 1)", fill: "forwards" }
            );
        }
    }

    if (FX.type === "lose") {
        const flash = parentDoc.createElement("div");
        flash.style.cssText = [
            "position:absolute",
            "inset:0",
            "background:radial-gradient(ellipse at 50% 50%, transparent 42%, rgba(244, 63, 94, 0.44) 100%)"
        ].join(";");
        root.appendChild(flash);
        if (typeof flash.animate === "function") {
            flash.animate(
                [{ opacity: 0 }, { opacity: 1, offset: 0.14 }, { opacity: 0.25, offset: 0.45 }, { opacity: 0 }],
                { duration: 760, easing: "ease-out", fill: "forwards" }
            );
        }

        if (!REDUCED) {
            const shakeTarget =
                parentDoc.querySelector('[data-testid="stMainBlockContainer"]') ||
                parentDoc.querySelector('.block-container');
            if (shakeTarget && typeof shakeTarget.animate === "function") {
                shakeTarget.animate(
                    [
                        { translate: "0px 0px" },
                        { translate: "-10px 2px" },
                        { translate: "9px -2px" },
                        { translate: "-7px 2px" },
                        { translate: "5px -1px" },
                        { translate: "-3px 0px" },
                        { translate: "0px 0px" }
                    ],
                    { duration: 420, easing: "ease-out" }
                );
            }
        }
    }

    // 3. Confetti (ưu tiên canvas-confetti CDN, tự fallback sang Canvas thuần nếu mạng chậm/chặn)
    if (REDUCED || FX.type === "lose") {
        addTimer(cleanup, FX.type === "lose" ? 2150 : 2000);
        return;
    }

    function fireWithLibrary(confettiFn) {
        const fire = confettiFn.create(canvas, { resize: true, useWorker: false });
        const colors = PALETTES[FX.type] || PALETTES.win;

        if (FX.type === "jackpot") {
            fire({ particleCount: 90, spread: 80, startVelocity: 52, origin: { x: 0.5, y: 0.60 }, colors: colors });
            addTimer(() => {
                fire({ particleCount: 55, angle: 60, spread: 68, startVelocity: 48, origin: { x: 0.04, y: 0.68 }, colors: colors });
                fire({ particleCount: 55, angle: 120, spread: 68, startVelocity: 48, origin: { x: 0.96, y: 0.68 }, colors: colors });
            }, 260);
            addTimer(() => {
                fire({ particleCount: 45, spread: 100, startVelocity: 40, scalar: 1.15, origin: { x: 0.5, y: 0.35 }, colors: colors });
            }, 620);
        } else if (FX.type === "shield") {
            fire({ particleCount: 65, spread: 360, startVelocity: 36, gravity: 0.55, ticks: 120, origin: { x: 0.5, y: 0.5 }, colors: colors, shapes: ["circle", "square"] });
        } else {
            fire({ particleCount: 50, angle: 62, spread: 62, startVelocity: 45, origin: { x: 0.06, y: 0.72 }, colors: colors });
            fire({ particleCount: 50, angle: 118, spread: 62, startVelocity: 45, origin: { x: 0.94, y: 0.72 }, colors: colors });
        }
        addTimer(cleanup, FX.type === "jackpot" ? 3600 : 2800);
    }

    function firePureCanvasFallback() {
        const ctx = canvas.getContext("2d");
        if (!ctx) { addTimer(cleanup, 2000); return; }
        const dpr = parentWin.devicePixelRatio || 1;
        const w = parentWin.innerWidth || 1280;
        const h = parentWin.innerHeight || 720;
        canvas.width = w * dpr;
        canvas.height = h * dpr;
        ctx.scale(dpr, dpr);

        const colors = PALETTES[FX.type] || PALETTES.win;
        const count = FX.type === "jackpot" ? 130 : (FX.type === "shield" ? 75 : 85);
        const parts = [];
        for (let i = 0; i < count; i++) {
            const fromLeft = i % 2 === 0;
            const x = FX.type === "shield" ? w * 0.5 : (fromLeft ? w * 0.08 : w * 0.92);
            const y = FX.type === "shield" ? h * 0.5 : h * 0.72;
            const angle = FX.type === "shield"
                ? Math.random() * Math.PI * 2
                : (fromLeft ? -Math.PI * (0.18 + Math.random() * 0.34) : -Math.PI * (0.48 + Math.random() * 0.34));
            const speed = FX.type === "shield" ? 4 + Math.random() * 8 : 7 + Math.random() * 11;
            parts.push({
                x: x, y: y,
                vx: Math.cos(angle) * speed,
                vy: Math.sin(angle) * speed,
                g: FX.type === "shield" ? 0.14 : 0.28,
                size: 5 + Math.random() * 6,
                rot: Math.random() * Math.PI * 2,
                vr: (Math.random() - 0.5) * 0.28,
                color: colors[i % colors.length],
                alpha: 1
            });
        }

        const start = performance.now();
        const maxMs = FX.type === "jackpot" ? 2800 : 2200;

        function step(now) {
            if (cleaned) return;
            const elapsed = now - start;
            ctx.clearRect(0, 0, w, h);
            let alive = 0;
            for (let i = 0; i < parts.length; i++) {
                const p = parts[i];
                p.x += p.vx;
                p.y += p.vy;
                p.vy += p.g;
                p.vx *= 0.992;
                p.rot += p.vr;
                p.alpha = Math.max(0, 1 - elapsed / maxMs);
                if (p.alpha > 0.02 && p.y < h + 40) {
                    alive++;
                    ctx.save();
                    ctx.globalAlpha = p.alpha;
                    ctx.translate(p.x, p.y);
                    ctx.rotate(p.rot);
                    ctx.fillStyle = p.color;
                    ctx.fillRect(-p.size / 2, -p.size / 3, p.size, p.size * 0.65);
                    ctx.restore();
                }
            }
            if (alive > 0 && elapsed < maxMs) {
                rafId = requestAnimationFrame(step);
            } else {
                cleanup();
            }
        }
        rafId = requestAnimationFrame(step);
    }

    let launched = false;
    function launch(useLib) {
        if (launched || cleaned) return;
        launched = true;
        if (useLib && typeof parentWin.confetti === "function") {
            try {
                fireWithLibrary(parentWin.confetti);
                return;
            } catch (e) {}
        }
        firePureCanvasFallback();
    }

    if (typeof parentWin.confetti === "function") {
        launch(true);
    } else {
        const existing = parentDoc.getElementById("fin-confetti-cdn");
        if (!existing) {
            const sc = parentDoc.createElement("script");
            sc.id = "fin-confetti-cdn";
            // Mẹo production: có thể ghim phiên bản cụ thể từ trang canvas-confetti / jsDelivr
            sc.src = "https://cdn.jsdelivr.net/npm/canvas-confetti/dist/confetti.browser.min.js";
            sc.async = true;
            sc.onload = () => launch(true);
            sc.onerror = () => launch(false);
            parentDoc.head.appendChild(sc);
        }
        // Chờ tối đa 450ms; nếu mạng chậm thì chạy luôn bộ Canvas dự phòng để không bị trễ nhịp
        addTimer(() => launch(typeof parentWin.confetti === "function"), 450);
    }
})();
</script>
</body>
</html>
"""


def queue_fx(fx_type="win", label="", sublabel=""):
    """Đặt hiệu ứng FX vào hàng đợi để vẫn nổ mượt ngay sau st.rerun()."""
    safe_type = fx_type if fx_type in VALID_FX else "win"
    st.session_state["_fin_fx_event"] = {
        "id": f"{time.time_ns()}",
        "type": safe_type,
        "label": str(label),
        "sublabel": str(sublabel),
    }


def render_fx_layer():
    """Đọc và xả hàng đợi FX (gọi 1 lần ở cuối màn hình chơi chính trong app.py)."""
    event = st.session_state.pop("_fin_fx_event", None)
    if not event:
        return
    payload = json.dumps(event, ensure_ascii=False).replace("</", "<\\/")
    html_code = FX_HTML_TEMPLATE.replace("__PAYLOAD__", payload)
    components.html(html_code, height=0)
