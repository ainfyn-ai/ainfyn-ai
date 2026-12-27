import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path.cwd() / ".env", override=True)

try:
    from google import genai
except Exception:
    genai = None


def _fallback(q: str) -> str:
    return f"ಆಫ್‌ಲೈನ್ ಮೋಡ್: '{q}' — .env ನಲ್ಲಿ ಸರಿಯಾದ GEMINI_API_KEY ಇದೆಯೇ ಎಂದು ನೋಡಿ."


def get_reply(question: str, mode: str = "auto", language: str = "Auto") -> str:
    q = (question or "").strip()
    if not q:
        return "ದಯವಿಟ್ಟು ಪ್ರಶ್ನೆ ಬರೆಯಿರಿ."

    key = (os.getenv("GEMINI_API_KEY") or "").strip()
    if mode == "keywords" or not key or genai is None:
        return _fallback(q)

    hint = ""
    if language == "ಕನ್ನಡ":
        hint = "Always reply in clear Kannada. "
    elif language == "English":
        hint = "Always reply in clear English. "

    try:
        client = genai.Client(api_key=key)
        res = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"{hint}You are AINFYN AI by AINFYN TECHNOLOGIES.\nUser: {q}",
        )
        return res.text or _fallback(q)
    except Exception as e:
        return f"{_fallback(q)}\n\n(Error: {e})"