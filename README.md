# QuestLog

Небольшой игровой трекер задач на FastAPI.

## Функционал:
- Регистрация
- Авторизация
- Создание/редактирование/удаление задач
- Добавление категорий задачам
- Начисление xp за выполненные задания и простая лвл-система
- Хэширование пароля bcrypt

## Стек

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Jinja2
- HTML/CSS
- pytest

## Запуск

1. Создать .env
2. Скачать зависимости из requirements.txt
3. Создать PostgreSQL бд (модель бд - в models.py)
4. В терминале uvicorn main:app --reload

