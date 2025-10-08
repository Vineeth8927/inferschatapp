# PROMPTS.md

This file lists the AI prompts used while building the project (AI-assisted coding).

1. **Design prompt (architecture)**

```
Design a local voice-to-chat web application that uses a Python backend (FastAPI), supports
voice input via the browser (Web Speech API), uses SQLite for durable storage, provides a
WebSocket endpoint for realtime updates, and integrates with an LLM via either OpenAI's API
or Cloudflare Workers AI REST endpoint. Provide clear separation of concerns: ai_client,
db layer, and a workflow orchestration module. Include README and run instructions.
```

2. **Frontend voice UX prompt**

```
Write a minimal frontend (index.html + app.js) that captures voice using the Web Speech API,
transcribes to text in the browser, displays interim results, and allows the user to send
the final transcription to the server. Provide a fallback text input. Use WebSocket to receive
assistant replies in realtime.
```

3. **AI response formatting prompt**

```
When calling the LLM, instruct it to reply in plain conversational text and also include a short
JSON metadata block containing 'intent' and 'summary' fields for demonstration. Show how to
parse and store both the plain text and metadata.
```

4. **Testing & mock prompt**

```
Provide a mock AI response function that the application can use when no API key is set.
It should produce plausible assistant text and a JSON metadata object.
```
