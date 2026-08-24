# QuestLog

Небольшой игровой трекер задач на FastAPI. Для тех, кто устал обесценивать свои усилия.

## Функционал:
- Регистрация, Авторизация
- Добавление категорий и прокачка каждой из них
- Создание/редактирование/удаление тасков
- Начисление xp за выполненные задания и простая лвл-система
- Хэширование пароля bcrypt
- Валидация
- Сессии и cookie
- Автотесты

## Стек

- Python, FastAPI
- SQLAlchemy, SQLite
- HTML/CSS, JavaScript, Jinja2
- Pydantic
- Alembic
- pytest

## Запуск

1. Создать .env на основе .env.example
2. Скачать зависимости из requirements.txt
3. В терминале в директории проекта: alembic upgrade head
4. Запустить desktop.py (python desktop.py)

Аккуратно! Очень сырое демо: ![img_1.png](static/img/img_1.png)

