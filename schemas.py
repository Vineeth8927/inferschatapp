# schemas.py
from pydantic import BaseModel

class ChatIn(BaseModel):
    roomId: str | None = 'default'
    userId: str | None = 'web-user'
    input: str
