import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app, get_db
from database import Base

# Тестовая база данных
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_create_chat():
    """Тест создания чата"""
    response = client.post("/chats/", json={"title": "Test Chat"})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Chat"
    return data["id"]

def test_create_chat_empty_title():
    """Тест создания чата с пустым заголовком"""
    response = client.post("/chats/", json={"title": ""})
    assert response.status_code == 422  # Validation error

def test_create_message():
    """Тест создания сообщения"""
    chat_id = test_create_chat()
    response = client.post(
        f"/chats/{chat_id}/messages/",
        json={"text": "Hello World"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["text"] == "Hello World"
    assert data["chat_id"] == chat_id

def test_create_message_invalid_chat():
    """Тест создания сообщения в несуществующем чате"""
    response = client.post(
        "/chats/999/messages/",
        json={"text": "Hello"}
    )
    assert response.status_code == 404

def test_get_chat_with_messages():
    """Тест получения чата с сообщениями"""
    chat_id = test_create_chat()
    # Создаем 3 сообщения
    for i in range(3):
        client.post(
            f"/chats/{chat_id}/messages/",
            json={"text": f"Message {i}"}
        )
    
    response = client.get(f"/chats/{chat_id}?limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data["messages"]) == 3

def test_delete_chat():
    """Тест удаления чата"""
    chat_id = test_create_chat()
    # Создаем сообщение
    client.post(
        f"/chats/{chat_id}/messages/",
        json={"text": "Test message"}
    )
    
    # Удаляем чат
    response = client.delete(f"/chats/{chat_id}")
    assert response.status_code == 204
    
    # Проверяем, что чат удален
    response = client.get(f"/chats/{chat_id}")
    assert response.status_code == 404

def test_health_check():
    """Тест проверки здоровья"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])