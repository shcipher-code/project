# Веб-админка NoProblemVPN

**FastAPI** + **HTML / CSS / JS**. Одна БД с ботом (`data.config.db` → `utils/postgres_db.py`).

## Запуск

Из **корня** проекта (рядом с `bot.py`):

```bash
pip install -r admin_panel/requirements.txt
python3 -m admin_panel.scripts.create_admin --username admin --password 'YourPass123'
python3 app.py
```

Панель: http://127.0.0.1:8081/ (порт `ADMIN_PORT`, по умолчанию 8081 — бот часто на 8080).

## Структура

| Файл | Назначение |
|------|------------|
| `app.py` (корень) | Точка входа, uvicorn |
| `admin_panel/loader.py` | FastAPI, lifespan, `db.setup()` |
| `admin_panel/api/` | REST API |
| `admin_panel/static/` | Фронтенд |
| `utils/postgres_db.py` | Таблицы и методы панели |

## Переменные

- `ADMIN_SECRET_KEY` — подпись сессий
- `ADMIN_PORT` — порт (8081)
- `ADMIN_DEBUG` — reload + `/api/docs`
- `BOT_TOKEN` — рассылки (или `TOKEN` из `data.config`)

PostgreSQL — те же настройки, что у бота в `data/config.py`.

## Таблицы панели (в `_init_database`)

`admin_users`, `admin_sessions`, `admin_audit_log`, `promocodes`, `promocode_uses`, `broadcast_jobs`, `bot_prices`
