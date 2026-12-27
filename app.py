import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

from brain import get_reply

st.set_page_config(
    page_title="AINFYN AI",
    page_icon="icon.png",
    layout="wide",
)

try:
    BASE_DIR = Path(_file_).resolve().parent
except NameError:
    BASE_DIR = Path.cwd()

HISTORY_FILE = BASE_DIR / "chat_history.json"


def load_history() -> list[dict]:
    if not HISTORY_FILE.exists():
        return []
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_history(messages: list[dict]) -> None:
    HISTORY_FILE.write_text(
        json.dumps(messages, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def has_kannada(text: str) -> bool:
    return any("\u0c80" <= ch <= "\u0cff" for ch in text)


def speak_text(text: str, lang: str, key_suffix: str = "") -> None:
    clean = (text or "").strip()
    if not clean:
        return
    safe_text = json.dumps(clean, ensure_ascii=False)
    safe_lang = json.dumps(lang, ensure_ascii=False)
    components.html(
        f"""
        <div id="tts_{key_suffix}" style="display:flex;gap:8px;align-items:center;margin:4px 0;">
            <button onclick="ainfynSpeak()" style="padding:4px 10px;border-radius:6px;border:1px solid #ccc;cursor:pointer;">🔊 ಕೇಳಿ</button>
            <button onclick="ainfynStop()" style="padding:4px 10px;border-radius:6px;border:1px solid #ccc;cursor:pointer;">⏹️ Stop</button>
        </div>
        <script>
        function ainfynStop() {{
            if ("speechSynthesis" in window) {{
                window.speechSynthesis.cancel();
            }}
        }}
        function ainfynSpeak() {{
            if (!("speechSynthesis" in window)) return;
            window.speechSynthesis.cancel();
            const utter = new SpeechSynthesisUtterance({safe_text});
            const targetLang = {safe_lang};
            const voices = window.speechSynthesis.getVoices() || [];
            const match = voices.find(v => v.lang && v.lang.toLowerCase().startsWith(targetLang.slice(0, 2).toLowerCase()));
            if (match) {{
                utter.voice = match;
                utter.lang = match.lang;
            }} else {{
                utter.lang = targetLang;
            }}
            utter.rate = 1.0;
            window.speechSynthesis.speak(utter);
        }}
        </script>
        """,
        height=42,
    )


if "messages" not in st.session_state:
    st.session_state.messages = load_history()

if "last_voice_q" not in st.session_state:
    st.session_state.last_voice_q = ""

with st.sidebar:
    st.title("AINFYN TECHNOLOGIES")
    mode = st.radio("Mode", ["auto", "keywords"], index=0)
    language = st.selectbox("Language", ["ಕನ್ನಡ", "English"], index=0)
    voice_reply = st.toggle("Voice Reply (Speak)", value=True)
    if st.button("⏹️ Stop Audio"):
        components.html(
            "<script>if ('speechSynthesis' in window) window.speechSynthesis.cancel();</script>",
            height=0,
        )
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.last_voice_q = ""
        save_history([])
        st.rerun()

st.title("AINFYN AI")

voice_q = (st.query_params.get("voice_q") or "").strip()
if voice_q and voice_q != st.session_state.last_voice_q:
    st.session_state.last_voice_q = voice_q
    st.session_state.messages.append({"role": "user", "content": voice_q})
    save_history(st.session_state.messages)
    try:
        ans = get_reply(voice_q, mode=mode, language=language)
    except Exception as e:
        ans = f"Error: {e}"
    st.session_state.messages.append({"role": "assistant", "content": ans})
    save_history(st.session_state.messages)
    st.query_params.clear()
    st.rerun()

st.subheader("Voice Input")
rec_lang = "kn-IN" if language == "ಕನ್ನಡ" else "en-IN"
components.html(
    f"""
    <button id="micBtn" onclick="startMic()" style="padding:8px 14px;border-radius:8px;border:1px solid #888;cursor:pointer;">
        🎤 ಮಾತನಾಡಿ ({rec_lang})
    </button>
    <span id="micStatus" style="margin-left:10px;font-size:14px;"></span>
    <script>
    function startMic() {{
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        const status = document.getElementById("micStatus");
        if (!SR) {{
            status.innerText = "ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ Voice Input ಬೆಂಬಲವಿಲ್ಲ.";
            return;
        }}
        const rec = new SR();
        rec.lang = "{rec_lang}";
        rec.interimResults = false;
        status.innerText = "ಕೇಳುತ್ತಿದೆ...";
        rec.onresult = (e) => {{
            const text = e.results[0][0].transcript;
            status.innerText = "ಕಳಿಸುತ್ತಿದೆ: " + text;
            const url = new URL(window.parent.location.href);
            url.searchParams.set("voice_q", text);
            window.parent.location.assign(url.toString());
        }};
        rec.onerror = (e) => {{
            status.innerText = "ದೋಷ: " + e.error;
        }};
        rec.start();
    }}
    </script>
    """,
    height=52,
)

for idx, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "assistant" and voice_reply:
            tts_lang = "kn-IN" if has_kannada(msg["content"]) else "en-IN"
            speak_text(msg["content"], tts_lang, key_suffix=f"msg_{idx}")

prompt = st.chat_input("ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಟೈಪ್ ಮಾಡಿ...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    save_history(st.session_state.messages)
    try:
        reply = get_reply(prompt, mode=mode, language=language)
    except Exception as e:
        reply = f"Error: {e}"
    st.session_state.messages.append({"role": "assistant", "content": reply})
    save_history(st.session_state.messages)
    st.rerun()