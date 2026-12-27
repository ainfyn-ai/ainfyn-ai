# AINFYN AI

*AINFYN TECHNOLOGIES* ಅಭಿವೃದ್ಧಿಪಡಿಸುತ್ತಿರುವ Python ಆಧಾರಿತ AI ಸಹಾಯಕ (Web UI, CLI ಮತ್ತು Browser Voice I/O ಬೆಂಬಲದೊಂದಿಗೆ).

## Project Structure
- app.py — Streamlit Web UI, Kannada/English Voice Input (kn-IN / en-IN), TTS (🔊 ಕೇಳಿ / ⏹️ Stop), ಮತ್ತು chat_history.json ಮೂಲಕ ಚಾಟ್ ಸೇವ್.
- brain.py — Gemini (gemini-3.5-flash-lite) ಮೂಲಕ ಉತ್ತರ ನೀಡುವ ಕೋರ್ ಲಾಜಿಕ್.
- main.py — Command-Line Interface (CLI).
- .env — API keys (GitHub ಗೆ ಅಪ್‌ಲೋಡ್ ಮಾಡಬೇಡಿ).
- requirements.txt — Python ಅವಲಂಬನೆಗಳು (streamlit, google-genai, python-dotenv).
- .gitignore — .env, chat_history.json, __pycache__ ಮುಂತಾದವುಗಳನ್ನು ಹೊರಗಿಡಲು.

## Setup & Run
1. Dependencies ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡಿ:
   pip install -r requirements.txt

2. .env ಫೈಲ್‌ನಲ್ಲಿ ನಿಮ್ಮ Google AI Studio API key ಇರಿಸಿ:
   GEMINI_API_KEY=your_api_key_here

3. Web App ಚಲಾಯಿಸಿ:
   streamlit run app.py

4. CLI ಚಲಾಯಿಸಿ:
   python main.py