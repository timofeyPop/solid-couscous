from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List
import logging
from pydantic import BaseModel, Field, validator
from datetime import datetime
from sqlalchemy import text  
from database import get_db, Chat, Message, Base, engine

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создание таблиц при старте
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Chat API", version="1.0.0")

# Pydantic схемы
class ChatCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    
    @validator('title')
    def trim_title(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('Title cannot be empty')
        return v

class MessageCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    
    @validator('text')
    def trim_text(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('Text cannot be empty')
        return v

class MessageResponse(BaseModel):
    id: int
    chat_id: int
    text: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ChatResponse(BaseModel):
    id: int
    title: str
    created_at: datetime
    messages: List[MessageResponse] = []

# API Endpoints
@app.post("/chats/", response_model=ChatResponse)
def create_chat(chat: ChatCreate, db: Session = Depends(get_db)):
    """Создать новый чат"""
    logger.info(f"Creating chat: {chat.title}")
    db_chat = Chat(title=chat.title)
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

@app.post("/chats/{chat_id}/messages/", response_model=MessageResponse)
def create_message(chat_id: int, message: MessageCreate, db: Session = Depends(get_db)):
    """Отправить сообщение в чат"""
    # Проверяем существование чата
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        logger.warning(f"Chat {chat_id} not found")
        raise HTTPException(status_code=404, detail="Chat not found")
    
    logger.info(f"Creating message in chat {chat_id}")
    db_message = Message(text=message.text, chat_id=chat_id)
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

@app.get("/chats/{chat_id}", response_model=ChatResponse)
def get_chat(
    chat_id: int,
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Получить чат с последними сообщениями"""
    logger.info(f"Getting chat {chat_id} with {limit} messages")
    
    # Получаем чат
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    # Получаем последние сообщения
    messages = (
        db.query(Message)
        .filter(Message.chat_id == chat_id)
        .order_by(Message.created_at)
        .limit(limit)
        .all()
    )
    
    chat.messages = messages
    return chat

@app.delete("/chats/{chat_id}", status_code=204)
def delete_chat(chat_id: int, db: Session = Depends(get_db)):
    """Удалить чат со всеми сообщениями"""
    logger.info(f"Deleting chat {chat_id}")
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    
    db.delete(chat)
    db.commit()
    return None

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Проверка здоровья приложения"""
    try:
        # Исправленная строка - добавьте text()
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}
@app.get("/")
def root():
    """Корневой endpoint"""
    return {"message": "Chat API", "docs": "/docs", "health": "/health"}