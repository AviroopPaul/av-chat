from pydantic import BaseModel
from typing import List, Optional
import datetime

class Message(BaseModel):
    role: str
    content: str
    timestamp: datetime.datetime = datetime.datetime.now()

class Session(BaseModel):
    id: str
    created_at: datetime.datetime = datetime.datetime.now()
    messages: List[Message] = []
    
class Integration(BaseModel):
    name: str
    configured: bool
    
class GmailCredentials(BaseModel):
    client_id: str
    client_secret: str
    refresh_token: str
