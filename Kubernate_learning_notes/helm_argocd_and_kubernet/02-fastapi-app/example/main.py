from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
from datetime import datetime

app = FastAPI(
    title="Learning API",
    description="My first FastAPI app for Kubernetes",
    version="1.0.0"
)

# Data Models
class Message(BaseModel):
    text: str
    author: Optional[str] = "Anonymous"

class MessageResponse(BaseModel):
    id: int
    text: str
    author: str
    timestamp: str

# In-memory database (just for learning)
messages_db: List[MessageResponse] = []
message_counter = 0

# Routes
@app.get("/")
def read_root():
    """Root endpoint"""
    return {
        "message": "Welcome to Learning FastAPI!",
        "docs": "/docs",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    """Health check endpoint (for Kubernetes)"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/messages")
def get_messages(limit: Optional[int] = 10):
    """Get all messages"""
    return {
        "total": len(messages_db),
        "messages": messages_db[-limit:]
    }

@app.post("/api/messages")
def create_message(msg: Message):
    """Create a new message"""
    global message_counter
    message_counter += 1
    
    response = MessageResponse(
        id=message_counter,
        text=msg.text,
        author=msg.author,
        timestamp=datetime.now().isoformat()
    )
    messages_db.append(response)
    return response

@app.get("/api/messages/{message_id}")
def get_message(message_id: int):
    """Get a specific message"""
    for msg in messages_db:
        if msg.id == message_id:
            return msg
    raise HTTPException(status_code=404, detail="Message not found")

@app.get("/info")
def get_info():
    """Get app info"""
    return {
        "app": "Learning FastAPI",
        "environment": os.getenv("ENVIRONMENT", "development"),
        "debug": os.getenv("DEBUG", "false")
    }
