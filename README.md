# Infera — Voice-to-Chat (Local) — Python

A local voice-to-chat AI application that demonstrates:
- LLM integration (OpenAI or Cloudflare Workers AI via REST)
- Workflow/coordination (worker tasks & orchestration module)
- User input via voice (Web Speech API) or text
- Durable storage (SQLite)

This project is intended to run locally.

## Features
- Browser frontend that captures microphone voice using the Web Speech API (Chrome/Edge).
- FastAPI backend with WebSocket support for realtime messages.
- AI client that can call OpenAI API or Cloudflare Workers AI REST endpoint.
- Durable storage using SQLite (stores messages and conversation memory).
- "Workflow" orchestration module (simple, async) that performs LLM call → persist → broadcast.

## Requirements
- Python 3.10+
- Chrome or Edge for SpeechRecognition support (or use text input fallback)

## Setup (local)

1. Clone or extract the project and `cd` into it:
```bash
unzip infera_voice_chat.zip -d infera_voice_chat
cd infera_voice_chat
```

2. Create a virtual environment and install dependencies:
```bash
python -m venv .venv
source .venv/bin/activate    # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

3. Configure environment variables. Create a `.env` file in the project root with **one** of these options:

### Option A — Use OpenAI (recommended for easiest local testing)
```ini
OPENAI_API_KEY=sk-...
AI_PROVIDER=openai
```

### Option B — Use Cloudflare Workers AI (if you have tokens)
```ini
AI_PROVIDER=cloudflare
WORKERS_ACCOUNT_ID=<your_account_id>
WORKERS_AI_API_TOKEN=<your_workers_ai_token>
```

### Option C — Mock mode (no external API)
```ini
AI_PROVIDER=mock
```

4. Run the app:
```bash
uvicorn main:app --reload
```

5. Open the frontend:
Visit `http://localhost:8000` in Chrome or Edge. Click the microphone button to start voice capture (the Web Speech API will transcribe speech locally in the browser) and press Send. The conversation will appear in the chat window and messages are persisted to `conversations.db`.

## Notes
- Browser SpeechRecognition is used for client-side voice-to-text. If your browser doesn't support it, use the text input box.
- Durable storage: `conversations.db` SQLite file in the project root.
- WebSocket endpoint: `ws://localhost:8000/ws/{room}` — the frontend connects to `default` room.

## Project structure
```
infera_voice_chat/
├─ main.py            # FastAPI app + routes + WebSocket
├─ ai_client.py       # AI client adapter (OpenAI / Cloudflare / mock)
├─ db.py              # SQLite helper for durable storage
├─ schemas.py         # pydantic schemas
├─ requirements.txt
├─ PROMPTS.md         # AI prompts used to develop code
├─ static/
│  ├─ index.html
│  ├─ app.js
│  └─ styles.css
└─ conversations.db    # created at runtime
```

## Running tests / sanity
- Start the app and open the page. Try voice input and text fallback. Check `conversations.db` with `sqlite3`.

## Security & privacy
- Keep API keys secret. Do not commit `.env` to source control.
- For production, replace SQLite with a managed DB or Cloudflare Durable Objects/KV as needed.

Enjoy — if you'd like, I can adapt this to deploy on Cloudflare Pages + Workers (Durable Objects) as requested originally.
