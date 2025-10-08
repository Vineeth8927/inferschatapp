# main.py
# FastAPI application that serves a voice-to-chat frontend, WebSocket for realtime,
# and REST API to accept messages. Uses sqlite via db.py and an AI client in ai_client.py.

import os
import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, Depends
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from ai_client import AIClient
from db import ConversationDB
from schemas import ChatIn

app = FastAPI(title='Infera Voice-to-Chat (Local)')

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static folder
app.mount('/static', StaticFiles(directory='static'), name='static')

# serve index
@app.get('/')
async def index():
    return FileResponse('static/index.html')


# Simple in-memory room manager for websockets
class ConnectionManager:
    def __init__(self):
        self.active: dict[str, set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, room: str):
        await websocket.accept()
        self.active.setdefault(room, set()).add(websocket)

    def disconnect(self, websocket: WebSocket, room: str):
        if room in self.active and websocket in self.active[room]:
            self.active[room].remove(websocket)

    async def broadcast(self, room: str, message: dict):
        if room not in self.active: return
        to_remove = []
        for ws in list(self.active[room]):
            try:
                await ws.send_json(message)
            except Exception:
                to_remove.append(ws)
        for ws in to_remove:
            self.active[room].remove(ws)

manager = ConnectionManager()
db = ConversationDB('conversations.db')
ai = AIClient()  # uses env vars to decide provider

# REST endpoint to accept chat input (sent from frontend)
@app.post('/api/chat')
async def chat_endpoint(payload: ChatIn):
    room = payload.roomId or 'default'
    user = payload.userId or 'web-user'
    text = payload.input or ''
    if not text.strip():
        return {'error': 'empty input'}

    # Save user message (durable)
    msg = db.add_message(room, user, text, role='user')

    # Kick off workflow: call LLM, persist, and broadcast — run in background
    asyncio.create_task(process_and_respond(room, user, text, msg['id']))
    return {'status': 'accepted', 'message_id': msg['id']}

async def process_and_respond(room: str, user: str, text: str, msg_id: int):
    # Orchestration / workflow: call LLM -> store assistant reply -> broadcast to room
    try:
        prompt = db.build_prompt(room, user, text)
        result = await ai.call_llm(prompt)
        assistant_text = result.get('text') if isinstance(result, dict) else str(result)
        meta = result.get('meta') if isinstance(result, dict) else {}
    except Exception as e:
        assistant_text = f"[ERROR] AI call failed: {e}"
        meta = {}

    stored = db.add_message(room, 'assistant', assistant_text, role='assistant', metadata=meta)
    await manager.broadcast(room, {'type': 'message', 'message': stored})

# WebSocket endpoint for realtime updates / joining room
@app.websocket('/ws/{room}')
async def websocket_endpoint(websocket: WebSocket, room: str):
    await manager.connect(websocket, room)
    try:
        # Send last 50 messages on connect
        recent = db.get_messages(room, limit=50)
        await websocket.send_json({'type': 'history', 'messages': recent})
        while True:
            data = await websocket.receive_text()  # we don't expect client messages here in this app
            # ignore or log
    except WebSocketDisconnect:
        manager.disconnect(websocket, room)
