Задание – разработать чат-сервер, предоставляющий HTTP API для работы с чатами и сообщениями.

Детали реализации

Язык программирования: Python
Хранилище данных: PostgreSQL
Сохранние данных: При перезапуске сервера данные сохраняются
Порт: 8000
Контейнеризация: Docker Compose (один контейнер для приложения, один для БД)
Деплой: Достаточно запустить docker-compose up

Основные сущности
Chat (Чат)
id - уникальный идентификатор чата (integer)

title - название чата (string, 1-200 символов)

created_at - время создания чата (datetime)

Message (Сообщение)
id - уникальный идентификатор сообщения (integer)

chat_id - ссылка на идентификатор чата (foreign key)

text - текст отправленного сообщения (string, 1-5000 символов)

created_at - время создания сообщения (datetime)

Основные API методы
Создать новый чат
Запрос:

bash
curl --header "Content-Type: application/json" \
  --request POST \
  --data '{"title": "chat_1"}' \
  http://localhost:8000/chats/
Ответ: созданный чат со всеми полями или HTTP-код ошибки.

Отправить сообщение в чат
Запрос:

bash
curl --header "Content-Type: application/json" \
  --request POST \
  --data '{"text": "Hello world"}' \
  http://localhost:8000/chats/{chat_id}/messages/
Ответ: созданное сообщение со всеми полями или HTTP-код ошибки.

Получить чат с сообщениями
Запрос:

bash
curl --header "Content-Type: application/json" \
  --request GET \
  http://localhost:8000/chats/{chat_id}?limit=20
Ответ: чат со списком последних сообщений (по умолчанию 20, максимум 100) или HTTP-код ошибки.

Удалить чат
Запрос:

bash
curl --header "Content-Type: application/json" \
  --request DELETE \
  http://localhost:8000/chats/{chat_id}
Ответ: 204 No Content или HTTP-код ошибки.

Проверка здоровья
Запрос:

bash
curl http://localhost:8000/health
Ответ: статус приложения и подключения к БД.

Особенности реализации
Валидация данных: Все входные данные проверяются (длина, пустые значения)
Каскадное удаление: При удалении чата удаляются все связанные сообщения
Сортировка сообщений: Сообщения возвращаются в хронологическом порядке
Ограничение выборки: Можно указать количество возвращаемых сообщений
Автоматическое тримминг: Пробелы по краям строк обрезаются автоматически
Технологический стек
Python 3.11 - язык программирования
FastAPI - современный веб-фреймворк
PostgreSQL - реляционная база данных
SQLAlchemy - ORM для работы с БД
Docker & Docker Compose - контейнеризация
Pydantic - валидация данных

Запуск проекта
Через Docker Compose (рекомендуется)
bash
# Клонируйте репозиторий
git clone <ваш-репозиторий>
cd chat-api

# Запустите проект
docker-compose up --build -d

# Проверьте работу
curl http://localhost:8000/health
Без Docker
bash
# Установите зависимости
pip install -r requirements.txt

# Запустите сервер
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
Тестирование
bash
# Запустите тесты
python test_api.py

# Или через pytest
pytest test_api.py -v
Пример использования
bash
# 1. Создать чат
curl -X POST http://localhost:8000/chats/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Общий чат"}'

# 2. Отправить сообщение
curl -X POST http://localhost:8000/chats/1/messages/ \
  -H "Content-Type: application/json" \
  -d '{"text": "Привет всем!"}'

# 3. Получить чат с 5 последними сообщениями
curl "http://localhost:8000/chats/1?limit=5"

# 4. Удалить чат
curl -X DELETE http://localhost:8000/chats/1
Структура проекта
text
chat-api/
├── main.py              # Основное приложение FastAPI
├── database.py          # Модели БД и подключение
├── test_api.py          # Тесты
├── requirements.txt     # Зависимости Python
├── Dockerfile          # Конфигурация Docker
├── docker-compose.yml  # Конфигурация Docker Compose
└── README.md          # Документация