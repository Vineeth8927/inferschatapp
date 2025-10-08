# db.py
# Simple SQLite-backed conversation storage (durable).
import sqlite3
import json
from typing import List, Dict, Any
import time

class ConversationDB:
    def __init__(self, path='conversations.db'):
        self.path = path
        self._ensure_db()

    def _conn(self):
        return sqlite3.connect(self.path, check_same_thread=False)

    def _ensure_db(self):
        conn = self._conn()
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room TEXT,
                role TEXT,
                sender TEXT,
                text TEXT,
                metadata TEXT,
                ts INTEGER
            )
        ''')
        conn.commit()
        conn.close()

    def add_message(self, room: str, sender: str, text: str, role: str='user', metadata: dict=None) -> Dict[str, Any]:
        conn = self._conn()
        cur = conn.cursor()
        ts = int(time.time() * 1000)
        meta_json = json.dumps(metadata or {})
        cur.execute('INSERT INTO messages (room, role, sender, text, metadata, ts) VALUES (?,?,?,?,?,?)',
                    (room, role, sender, text, meta_json, ts))
        conn.commit()
        id_ = cur.lastrowid
        conn.close()
        return {'id': id_, 'room': room, 'role': role, 'sender': sender, 'text': text, 'metadata': metadata or {}, 'ts': ts}

    def get_messages(self, room: str, limit: int=100) -> List[Dict[str, Any]]:
        conn = self._conn()
        cur = conn.cursor()
        cur.execute('SELECT id, role, sender, text, metadata, ts FROM messages WHERE room = ? ORDER BY id ASC LIMIT ?', (room, limit))
        rows = cur.fetchall()
        conn.close()
        out = []
        for r in rows:
            id_, role, sender, text, metadata, ts = r
            try:
                meta = json.loads(metadata or '{}')
            except Exception:
                meta = {}
            out.append({'id': id_, 'role': role, 'sender': sender, 'text': text, 'metadata': meta, 'ts': ts})
        return out

    def build_prompt(self, room: str, user: str, latest_text: str, context_size:int=6) -> str:
        msgs = self.get_messages(room, limit=context_size)
        prompt = 'The following is a conversation between a user and an assistant. Use prior context to answer.\n\n'
        for m in msgs:
            role = m['sender'] if m['role']=='user' else 'Assistant'
            prompt += f"{role}: {m['text']}\n"
        prompt += f"{user}: {latest_text}\nAssistant:"
        return prompt
