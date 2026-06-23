# Telegram-бот на Python (aiogram)

Кратко: бот показывает меню, текущее время, погоду и курсы валют.

Установка:
```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Подготовка `.env`:
1. Скопируйте `.env.example` в `.env`.
2. Заполните `TELEGRAM_TOKEN` (токен бота) и `OPENWEATHER_API_KEY` (опционально).

Запуск:
```bash
python bot.py
```

Структура проекта:

- bot.py — основной скрипт с хендлерами
- config.py — загрузка переменных окружения
- services.py — запросы к OpenWeather и exchangerate.host
- requirements.txt — зависимости
- .env.example — пример конфигурации
