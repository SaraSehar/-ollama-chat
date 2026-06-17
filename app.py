try:
    import streamlit as st
except ImportError as exc:
    raise ImportError(
        "The streamlit package is required to run this app. "
        "Install it with `pip install streamlit`."
    ) from exc

try:
    import requests
except ImportError as exc:
    raise ImportError(
        "The requests package is required to run this app. "
        "Install it with `pip install requests`."
    ) from exc
import json
import time
from datetime import datetime
import html as html_module

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Ollama Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

OLLAMA_BASE = "http://localhost:11434"

# ── Session state ─────────────────────────────────────────────────────────────
for key, default in {
    "messages": [],
    "response_times": [],
    "error": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── App shell ── */
.stApp { background: #0d0f17; color: #c9cde0; }
.block-container { padding-top: 0 !important; max-width: 100% !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #12151f;
    border-right: 1px solid #1e2234;
    padding-top: 1rem;
}
section[data-testid="stSidebar"] > div { padding: 1rem 1.25rem; }

/* ── Sidebar headings ── */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #c9cde0 !important;
    font-size: .78rem !important;
    font-weight: 600 !important;
    letter-spacing: .08em;
    text-transform: uppercase;
    margin-bottom: .5rem !important;
}

/* ── Sidebar text ── */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span {
    color: #8892a4 !important;
    font-size: .85rem !important;
}

/* ── Divider ── */
hr { border: none; border-top: 1px solid #1e2234 !important; margin: 1rem 0 !important; }

/* ── Sliders ── */
.stSlider > div > div > div { background: #6c63ff !important; }
.stSlider > div > div > div > div { background: #6c63ff !important; }

/* ── Select box ── */
.stSelectbox > div > div {
    background: #181c2a !important;
    border: 1px solid #252a3d !important;
    border-radius: 10px !important;
    color: #c9cde0 !important;
}

/* ── Textarea ── */
.stTextArea textarea {
    background: #181c2a !important;
    border: 1px solid #252a3d !important;
    border-radius: 12px !important;
    color: #c9cde0 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: .9rem !important;
    resize: none !important;
    caret-color: #6c63ff;
    transition: border-color .2s;
}
.stTextArea textarea:focus {
    border-color: #6c63ff !important;
    box-shadow: 0 0 0 3px rgba(108,99,255,.18) !important;
    outline: none !important;
}

/* ── Buttons ── */
.stButton > button {
    border-radius: 10px !important;
    font-weight: 500 !important;
    font-size: .88rem !important;
    transition: all .18s ease !important;
    border: 1px solid #252a3d !important;
    background: #181c2a !important;
    color: #c9cde0 !important;
}
.stButton > button:hover {
    background: #1f2438 !important;
    border-color: #6c63ff !important;
    color: #fff !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(108,99,255,.25) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6c63ff, #4e46cc) !important;
    border-color: transparent !important;
    color: #fff !important;
}
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #7d75ff, #5c54d9) !important;
    box-shadow: 0 4px 20px rgba(108,99,255,.45) !important;
}

/* ── Metrics ── */
[data-testid="metric-container"] {
    background: #181c2a;
    border: 1px solid #1e2234;
    border-radius: 12px;
    padding: .75rem 1rem;
}
[data-testid="metric-container"] label { color: #5a637a !important; font-size: .72rem !important; text-transform: uppercase; letter-spacing: .06em; }
[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #6c63ff !important; font-size: 1.4rem !important; font-weight: 600 !important; }

/* ── Chat area ── */
.chat-outer { max-width: 820px; margin: 0 auto; padding: 1.5rem 1rem; }

.msg-row { display: flex; align-items: flex-end; gap: 10px; margin: 1rem 0; }
.msg-row.user  { justify-content: flex-end; }
.msg-row.ai    { justify-content: flex-start; }

.avatar {
    width: 34px; height: 34px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem; flex-shrink: 0;
}
.avatar.user { background: #6c63ff; order: 2; }
.avatar.ai   { background: #1a1e2e; border: 1px solid #252a3d; }

.bubble {
    max-width: 74%;
    padding: .75rem 1.1rem;
    border-radius: 18px;
    font-size: .93rem;
    line-height: 1.65;
    word-break: break-word;
}
.bubble.user {
    background: linear-gradient(135deg, #6c63ff, #4e46cc);
    color: #fff;
    border-radius: 18px 18px 4px 18px;
    box-shadow: 0 3px 16px rgba(108,99,255,.3);
    order: 1;
}
.bubble.ai {
    background: #181c2a;
    color: #c9cde0;
    border: 1px solid #1e2234;
    border-radius: 4px 18px 18px 18px;
}
.bubble.ai pre {
    background: #0d0f17;
    border: 1px solid #1e2234;
    border-radius: 8px;
    padding: .75rem;
    overflow-x: auto;
    font-family: 'JetBrains Mono', monospace;
    font-size: .8rem;
    margin: .5rem 0 0;
    white-space: pre-wrap;
}
.meta {
    font-size: .68rem;
    color: #3d4560;
    margin-top: 4px;
    padding: 0 4px;
}
.meta.user { text-align: right; }

/* ── Status dots ── */
.dot-online  { color: #34d399; }
.dot-offline { color: #f87171; }
.status-row { display: flex; align-items: center; gap: 6px; font-size: .85rem; }

/* ── Empty state ── */
.empty-state {
    text-align: center; padding: 4rem 1rem;
    color: #3d4560;
}
.empty-state .big { font-size: 2.8rem; margin-bottom: 1rem; }
.empty-state p { font-size: .92rem; line-height: 1.7; }

/* ── Streaming cursor ── */
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0} }
.cursor { display: inline-block; width: 2px; height: 1em; background: #6c63ff; margin-left: 2px; vertical-align: middle; animation: blink 1s step-end infinite; }

/* ── Error box ── */
.err-box {
    background: #1f0f0f; border: 1px solid #5a1a1a;
    border-radius: 10px; padding: .75rem 1rem;
    color: #f87171; font-size: .85rem; margin: .5rem 0;
}
.err-box strong { display: block; margin-bottom: 4px; color: #fc8181; }

/* ── Title ── */
.app-title {
    text-align: center;
    padding: 1.75rem 0 .25rem;
    border-bottom: 1px solid #1e2234;
    margin-bottom: 0;
}
.app-title h1 { font-size: 1.55rem; font-weight: 600; color: #c9cde0; letter-spacing: -.01em; }
.app-title span { color: #6c63ff; }
.app-title p { font-size: .8rem; color: #3d4560; margin-top: .25rem; }

/* ── Input bar ── */
.input-bar {
    position: sticky; bottom: 0;
    background: #0d0f17;
    border-top: 1px solid #1e2234;
    padding: .75rem 1rem;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────
def ollama_get(path, timeout=5):
    try:
        r = requests.get(f"{OLLAMA_BASE}{path}", timeout=timeout)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        return None
    except Exception:
        return None


def check_online():
    return ollama_get("/api/tags") is not None


def get_models():
    data = ollama_get("/api/tags")
    if data and "models" in data:
        return [m["name"] for m in data["models"]]
    return []


def stream_response(model, messages, temperature, max_tokens):
    """Stream from Ollama /api/chat. Yields str chunks."""
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {"temperature": temperature, "num_predict": max_tokens},
    }
    with requests.post(
        f"{OLLAMA_BASE}/api/chat",
        json=payload,
        stream=True,
        timeout=180,
    ) as resp:
        resp.raise_for_status()
        for raw in resp.iter_lines():
            if not raw:
                continue
            try:
                chunk = json.loads(raw)
            except json.JSONDecodeError:
                continue
            delta = chunk.get("message", {}).get("content", "")
            if delta:
                yield delta
            if chunk.get("done"):
                return


def render_bubble(role, content, ts):
    safe = html_module.escape(content)
    avatar = "🧑" if role == "user" else "🤖"
    av_cls = "user" if role == "user" else "ai"
    bub_cls = "user" if role == "user" else "ai"
    meta_cls = "user" if role == "user" else "ai"
    return f"""
    <div class="msg-row {av_cls}">
      <div class="avatar {av_cls}">{avatar}</div>
      <div>
        <div class="bubble {bub_cls}">{safe}</div>
        <div class="meta {meta_cls}">{ts}</div>
      </div>
    </div>"""


def render_streaming_bubble(partial):
    safe = html_module.escape(partial)
    return f"""
    <div class="msg-row ai">
      <div class="avatar ai">🤖</div>
      <div>
        <div class="bubble ai">{safe}<span class="cursor"></span></div>
      </div>
    </div>"""


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    is_online = check_online()

    # Status
    dot = "🟢" if is_online else "🔴"
    label = "Ollama running" if is_online else "Ollama offline"
    st.markdown(f"""
    <div class="status-row">
      <span class="{'dot-online' if is_online else 'dot-offline'}">{dot}</span>
      <span style="color:{'#34d399' if is_online else '#f87171'};font-size:.85rem;font-weight:500">{label}</span>
    </div>""", unsafe_allow_html=True)

    if not is_online:
        st.markdown("""
        <div class="err-box">
          <strong>Ollama not detected</strong>
          Open a terminal and run:<br>
          <code style="font-family:monospace">ollama serve</code>
        </div>""", unsafe_allow_html=True)

    st.divider()

    # Model
    st.markdown("### Model")
    models = get_models()
    if models:
        model = st.selectbox("", models, label_visibility="collapsed")
    else:
        model = st.text_input("Model name", value="llama3",
                              placeholder="e.g. llama3, mistral, phi3")
        st.caption("Pull a model: `ollama pull llama3`")

    st.divider()

    # Generation
    st.markdown("### Generation")
    temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.05,
                            help="0 = focused · 1 = balanced · 2 = creative")
    max_tokens = st.slider("Max tokens", 64, 4096, 1024, 64)
    system_prompt = st.text_area(
        "System prompt",
        value="You are a helpful, concise, and friendly AI assistant.",
        height=90,
    )

    st.divider()

    # Stats
    st.markdown("### Session")
    c1, c2 = st.columns(2)
    msg_count = len(st.session_state.messages)
    rt = st.session_state.response_times
    avg = f"{sum(rt)/len(rt):.1f}s" if rt else "—"
    c1.metric("Turns", msg_count // 2 if msg_count else 0)
    c2.metric("Avg time", avg)

    st.divider()

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🗑 Reset", use_container_width=True):
            st.session_state.messages = []
            st.session_state.response_times = []
            st.session_state.error = None
            st.rerun()

    if st.session_state.messages:
        export = "\n\n".join(
            f"[{m['role'].upper()}]  {m['timestamp']}\n{m['content']}"
            for m in st.session_state.messages
        )
        with col_b:
            st.download_button(
                "💾 Save",
                data=export,
                file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True,
            )


# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="app-title">
  <h1>🤖 <span>Ollama</span> Chat</h1>
  <p>Local LLM · private · runs on your machine</p>
</div>
""", unsafe_allow_html=True)

# ── Chat history ──────────────────────────────────────────────────────────────
chat_html = '<div class="chat-outer">'
if st.session_state.messages:
    for m in st.session_state.messages:
        chat_html += render_bubble(m["role"], m["content"], m["timestamp"])
else:
    chat_html += """
    <div class="empty-state">
      <div class="big">💬</div>
      <p>Start a conversation below.<br>Your messages stay on your machine.</p>
    </div>"""
chat_html += "</div>"
chat_placeholder = st.empty()
chat_placeholder.markdown(chat_html, unsafe_allow_html=True)

# ── Error display ─────────────────────────────────────────────────────────────
if st.session_state.error:
    st.markdown(f"""
    <div class="err-box">
      <strong>Error</strong>{html_module.escape(st.session_state.error)}
    </div>""", unsafe_allow_html=True)
    if st.button("Dismiss"):
        st.session_state.error = None
        st.rerun()

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

col_txt, col_btn = st.columns([6, 1])
with col_txt:
    user_input = st.text_area(
        "Message",
        key="user_input",
        placeholder="Type your message… (Shift+Enter for new line)",
        height=76,
        label_visibility="collapsed",
    )
with col_btn:
    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
    send = st.button("Send ➤", type="primary", use_container_width=True,
                     disabled=not is_online)

# ── Send logic ────────────────────────────────────────────────────────────────
if send and user_input and user_input.strip():
    text = user_input.strip()
    st.session_state.error = None

    # Append user turn
    st.session_state.messages.append({
        "role": "user",
        "content": text,
        "timestamp": datetime.now().strftime("%H:%M"),
    })

    # Build API messages
    api_msgs = []
    if system_prompt.strip():
        api_msgs.append({"role": "system", "content": system_prompt.strip()})
    for m in st.session_state.messages:
        api_msgs.append({"role": m["role"], "content": m["content"]})

    # Re-render chat with user message before streaming
    updated_html = '<div class="chat-outer">'
    for m in st.session_state.messages:
        updated_html += render_bubble(m["role"], m["content"], m["timestamp"])
    updated_html += "</div>"
    chat_placeholder.markdown(updated_html, unsafe_allow_html=True)

    # Stream AI response
    stream_slot = st.empty()
    full = ""
    t0 = time.time()
    try:
        for chunk in stream_response(model, api_msgs, temperature, max_tokens):
            full += chunk
            stream_slot.markdown(
                '<div class="chat-outer">' +
                render_streaming_bubble(full) +
                "</div>",
                unsafe_allow_html=True,
            )

        elapsed = round(time.time() - t0, 2)
        st.session_state.response_times.append(elapsed)
        stream_slot.empty()

        st.session_state.messages.append({
            "role": "assistant",
            "content": full,
            "timestamp": datetime.now().strftime("%H:%M"),
        })

    except requests.exceptions.ConnectionError:
        stream_slot.empty()
        st.session_state.error = "Lost connection to Ollama. Make sure it is still running on port 11434."
    except requests.exceptions.Timeout:
        stream_slot.empty()
        st.session_state.error = "Request timed out. The model may be overloaded — try a shorter prompt or a smaller model."
    except requests.exceptions.HTTPError as e:
        stream_slot.empty()
        code = e.response.status_code if e.response else "?"
        if code == 404:
            st.session_state.error = f"Model '{model}' not found. Run: ollama pull {model}"
        else:
            st.session_state.error = f"HTTP {code}: {str(e)}"
    except Exception as e:
        stream_slot.empty()
        st.session_state.error = str(e)

    st.rerun()