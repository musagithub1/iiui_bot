"""
IIUI Survey Bot — Streamlit Frontend
Run with: streamlit run app.py
"""

from __future__ import annotations

import sys
import os
import queue
import logging
import threading
import time
from pathlib import Path

# ── Ensure the project root is on sys.path (required on Streamlit Cloud) ───────
# Streamlit Cloud mounts code at /mount/src/<repo>/ but the CWD may differ.
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import streamlit as st

# ── Page config MUST be the very first Streamlit call ─────────────────────────
st.set_page_config(
    page_title="IIUI Survey Bot",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Import bot (after page config so st.error / st.stop work correctly) ───────
try:
    from iiui_survey_bot import IIUISurveyBot
except ImportError as _e:
    st.error(f"❌ Cannot import bot module: {_e}")
    st.info("💡 Make sure `iiui_survey_bot.py` is in the same directory as `app.py`.")
    st.stop()

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Hide default Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }

/* ── Background ── */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    min-height: 100vh;
}

/* ── Main card ── */
.main-card {
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 24px;
    padding: 2.5rem 2.5rem 2rem;
    margin: 1.5rem auto;
    max-width: 680px;
    box-shadow: 0 25px 60px rgba(0,0,0,0.45);
}

/* ── Header ── */
.hero-title {
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-align: center;
    margin: 0;
}
.hero-sub {
    color: rgba(255,255,255,0.55);
    text-align: center;
    font-size: 0.92rem;
    margin-top: 0.35rem;
    margin-bottom: 2rem;
}

/* ── Input labels ── */
label, .stTextInput label, .stSelectbox label, .stTextArea label {
    color: rgba(255,255,255,0.80) !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
}

/* ── Inputs ── */
.stTextInput input,
.stTextInput input:focus,
.stTextArea textarea,
.stTextArea textarea:focus,
div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea {
    background: #1a1740 !important;
    background-color: #1a1740 !important;
    border: 1px solid rgba(167,139,250,0.35) !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    caret-color: #a78bfa !important;
    padding: 0.65rem 1rem !important;
    font-size: 0.95rem !important;
    font-family: 'Inter', sans-serif !important;
    transition: border 0.2s ease, box-shadow 0.2s ease;
}
.stTextInput input:focus,
.stTextArea textarea:focus,
div[data-baseweb="input"] input:focus,
div[data-baseweb="textarea"] textarea:focus {
    border-color: #a78bfa !important;
    box-shadow: 0 0 0 3px rgba(167,139,250,0.20) !important;
    outline: none !important;
}
.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: rgba(255,255,255,0.35) !important;
}
div[data-baseweb="input"],
div[data-baseweb="textarea"] {
    background: transparent !important;
    background-color: transparent !important;
}
div[data-baseweb="input"] button,
div[data-baseweb="input"] button:hover,
div[data-baseweb="input"] button:focus,
div[data-baseweb="input"] [role="button"] {
    background: #1a1740 !important;
    background-color: #1a1740 !important;
    border: none !important;
    box-shadow: none !important;
    color: rgba(255,255,255,0.60) !important;
    border-radius: 0 12px 12px 0 !important;
    width: 40px !important;
}
div[data-baseweb="input"] button svg,
div[data-baseweb="input"] [role="button"] svg {
    fill: rgba(255,255,255,0.60) !important;
    stroke: rgba(255,255,255,0.60) !important;
}

/* ── Selectbox ── */
.stSelectbox > div > div {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 12px !important;
    color: #fff !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #4f46e5) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.75rem 2rem !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
    width: 100% !important;
    cursor: pointer !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
    box-shadow: 0 6px 20px rgba(124,58,237,0.40) !important;
    letter-spacing: 0.01em !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 30px rgba(124,58,237,0.55) !important;
    color: #ffffff !important;
}
.stButton > button:active { transform: translateY(0) !important; }
.stButton > button:focus {
    box-shadow: 0 0 0 3px rgba(124,58,237,0.40) !important;
    color: #ffffff !important;
}

/* ── Log box ── */
.log-box {
    background: rgba(0,0,0,0.45);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    font-family: 'Courier New', monospace;
    font-size: 0.78rem;
    color: #a3e635;
    max-height: 320px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-all;
    line-height: 1.6;
}

/* ── Stat cards ── */
.stat-row { display: flex; gap: 1rem; margin-top: 1.2rem; }
.stat-card {
    flex: 1;
    background: rgba(255,255,255,0.06);
    border-radius: 14px;
    padding: 1rem;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.10);
}
.stat-card .stat-num { font-size: 2rem; font-weight: 700; line-height: 1; }
.stat-card .stat-label {
    font-size: 0.75rem;
    color: rgba(255,255,255,0.55);
    margin-top: 0.3rem;
}
.green  { color: #34d399; }
.red    { color: #f87171; }
.yellow { color: #fbbf24; }
.blue   { color: #60a5fa; }

/* ── Divider ── */
.custom-divider {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.08);
    margin: 1.5rem 0;
}

/* ── Badge ── */
.status-badge {
    display: inline-block;
    padding: 0.25rem 0.8rem;
    border-radius: 99px;
    font-size: 0.78rem;
    font-weight: 600;
}
.badge-running { background: rgba(251,191,36,0.15); color: #fbbf24; border: 1px solid rgba(251,191,36,0.3); }
.badge-success { background: rgba(52,211,153,0.15); color: #34d399; border: 1px solid rgba(52,211,153,0.3); }
.badge-error   { background: rgba(248,113,113,0.15); color: #f87171; border: 1px solid rgba(248,113,113,0.3); }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# Background bot runner
# ══════════════════════════════════════════════════════════════════════════════
class QueueLogHandler(logging.Handler):
    """Logging handler that forwards every log record into a queue.Queue."""

    def __init__(self, q: queue.Queue):
        super().__init__()
        self.q = q
        self.setFormatter(logging.Formatter("%(asctime)s  %(message)s", datefmt="%H:%M:%S"))

    def emit(self, record):
        try:
            self.q.put(self.format(record))
        except Exception:
            pass


def run_bot_thread(
    reg_no: str,
    password: str,
    rating: str,
    comment: str,
    log_q: queue.Queue,
    result: dict,
) -> None:
    """Runs the bot in a background daemon thread and streams logs into ``log_q``."""
    handler = QueueLogHandler(log_q)
    root = logging.getLogger()
    root.addHandler(handler)
    bot = None

    try:
        log_q.put("🚀  Launching browser (headless)…")
        # Always headless from the Streamlit UI (no display in thread / cloud)
        bot = IIUISurveyBot(reg_no=reg_no, password=password, headless=True)

        log_q.put("🔐  Logging in…")
        if not bot.login():
            log_q.put("❌  Login failed. Check your credentials.")
            result["status"]  = "error"
            result["message"] = "Login failed. Please verify your registration number and password."
            return

        log_q.put("✅  Login successful! Scanning for pending surveys…")
        summary = bot.complete_all_surveys(rating=rating, comment=comment)

        result["status"]  = "success"
        result["summary"] = summary

    except Exception as exc:
        log_q.put(f"❌  Fatal error: {exc}")
        result["status"]  = "error"
        result["message"] = str(exc)

    finally:
        if bot:
            bot.close()
        root.removeHandler(handler)
        log_q.put(None)  # Sentinel — signals the UI that the thread is done


# ══════════════════════════════════════════════════════════════════════════════
# Session-state helpers
# ══════════════════════════════════════════════════════════════════════════════
_DEFAULT_STATE = {
    "running":    False,
    "log_lines":  [],
    "result":     {},      # ← single source of truth for the final result
    "thread":     None,
    "log_q":      None,
}

for _k, _v in _DEFAULT_STATE.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


def drain_queue() -> None:
    """Pull all currently-available log lines off the queue into session state."""
    if st.session_state.log_q is None:
        return
    while True:
        try:
            msg = st.session_state.log_q.get_nowait()
        except queue.Empty:
            break
        if msg is None:                     # Sentinel — bot finished
            st.session_state.running = False
        else:
            st.session_state.log_lines.append(msg)


# ══════════════════════════════════════════════════════════════════════════════
# UI
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="main-card">', unsafe_allow_html=True)

# Header
st.markdown('<h1 class="hero-title">🤖 IIUI Survey Bot</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-sub">Enter your ERP credentials — the bot handles everything else automatically.</p>',
    unsafe_allow_html=True
)

st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

# ── Form ───────────────────────────────────────────────────────────────────────
is_running = st.session_state.running

reg_no = st.text_input(
    "📋  Registration Number",
    placeholder="e.g. 5111124029",
    disabled=is_running,
    key="reg_input",
)

password = st.text_input(
    "🔒  Password",
    type="password",
    placeholder="Your ERP portal password",
    disabled=is_running,
    key="pass_input",
)

rating = st.selectbox(
    "⭐  Rating for all questions",
    options=["Strongly Agree", "Agree", "Neutral", "Disagree", "Strongly Disagree"],
    disabled=is_running,
    key="rating_input",
)

comment = st.text_area(
    "💬  Comment (filled in all text fields)",
    value="I filled this survey using my personal Agent, Thank you",
    height=80,
    disabled=is_running,
    key="comment_input",
)

st.markdown("<br>", unsafe_allow_html=True)

# ── Start / Stop button ────────────────────────────────────────────────────────
if not is_running:
    if st.button("🚀  Start Survey Bot", type="primary", key="start_btn"):
        if not reg_no.strip():
            st.error("Please enter your registration number.")
        elif not password.strip():
            st.error("Please enter your password.")
        else:
            # Reset state
            st.session_state.log_lines = []
            st.session_state.result    = {}
            st.session_state.running   = True
            st.session_state.log_q     = queue.Queue()

            t = threading.Thread(
                target=run_bot_thread,
                args=(
                    reg_no.strip(),
                    password.strip(),
                    rating,
                    comment.strip(),
                    st.session_state.log_q,
                    st.session_state.result,     # ← thread writes straight into session_state.result
                ),
                daemon=True,
            )
            t.start()
            st.session_state.thread = t
            st.rerun()
else:
    if st.button("⛔  Stop", type="primary", key="stop_btn"):
        st.session_state.running = False
        st.rerun()

# ── Progress area ──────────────────────────────────────────────────────────────
if is_running or st.session_state.log_lines:
    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    drain_queue()

    # Status badge
    if st.session_state.running:
        st.markdown(
            '<span class="status-badge badge-running">⏳ Running…</span>',
            unsafe_allow_html=True
        )
    elif st.session_state.result.get("status") == "success":
        st.markdown(
            '<span class="status-badge badge-success">✅ Completed</span>',
            unsafe_allow_html=True
        )
    elif st.session_state.result.get("status") == "error":
        st.markdown(
            '<span class="status-badge badge-error">❌ Error</span>',
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Live log (last 120 lines)
    log_text = "\n".join(st.session_state.log_lines[-120:])
    st.markdown(f'<div class="log-box">{log_text}</div>', unsafe_allow_html=True)

    # Auto-refresh while running
    if st.session_state.running:
        time.sleep(0.8)
        st.rerun()

# ── Result summary ─────────────────────────────────────────────────────────────
final = st.session_state.result
if not st.session_state.running and final:
    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    if final.get("status") == "success":
        s = final.get("summary", {})
        completed = s.get("completed", 0)
        failed    = s.get("failed", 0)
        skipped   = s.get("skipped", 0)

        st.markdown(f"""
        <div class="stat-row">
            <div class="stat-card">
                <div class="stat-num green">{completed}</div>
                <div class="stat-label">Surveys Submitted</div>
            </div>
            <div class="stat-card">
                <div class="stat-num yellow">{skipped}</div>
                <div class="stat-label">Skipped</div>
            </div>
            <div class="stat-card">
                <div class="stat-num red">{failed}</div>
                <div class="stat-label">Failed</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if completed == 0 and failed == 0:
            st.info("ℹ️  All surveys were already submitted — nothing new to fill!")

    elif final.get("status") == "error":
        st.error(f"❌  {final.get('message', 'An unknown error occurred.')}")

# ── Debug screenshots ──────────────────────────────────────────────────────────
ss_dir = Path("debug_screenshots")
screenshots = sorted(ss_dir.glob("*.png"), reverse=True)[:5] if ss_dir.exists() else []

if screenshots and not st.session_state.running:
    with st.expander("📸 Debug Screenshots (latest 5)"):
        for img in screenshots:
            st.image(str(img), caption=img.name, use_container_width=True)

# ── Reset button ───────────────────────────────────────────────────────────────
if not st.session_state.running and final:
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄  Run Again", key="reset_btn"):
        st.session_state.log_lines = []
        st.session_state.result    = {}
        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown(
    "<p style='text-align:center; color:rgba(255,255,255,0.2); font-size:0.75rem; "
    "margin-top:1.5rem;'>IIUI Survey Bot • Educational Use Only</p>",
    unsafe_allow_html=True
)
