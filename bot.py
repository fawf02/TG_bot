"""Telegram bot using aiogram 3.x with a simple ReplyKeyboard menu."""

import asyncio
from datetime import datetime
import logging

from aiogram import Bot, Dispatcher, F, types
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from config import TOKEN
from services import get_weather_async, get_rates_async

# ---------------- LOGGING ----------------

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s %(levelname)s %(name)s: %(message)s"
)

console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

file_handler = logging.FileHandler("bot.log", encoding="utf-8")
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)

# ---------------- BOT ----------------

bot = Bot(token=TOKEN)
dp = Dispatcher()

# ---------------- KEYBOARDS ----------------

menu_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🕒 Текущее время")],
        [KeyboardButton(text="🌤️ Температура")],
        [KeyboardButton(text="📊 Курсы валют")],
    ],
    resize_keyboard=True,
)

back_kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔙 Назад")]
    ],
    resize_keyboard=True,
)

# ---------------- HANDLERS ----------------


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    """Стартовое меню"""

    text = (
        "<b>Привет! Я — помощник.</b>\n\n"
        "Выберите действие:\n\n"
        "🕒 <b>Текущее время</b>\n"
        "🌤️ <b>Температура</b>\n"
        "📊 <b>Курсы валют</b>\n\n"
        "Используйте кнопку <b>🔙 Назад</b> "
        "для возврата в меню."
    )

    try:
        await message.answer(
            text,
            reply_markup=menu_kb,
            parse_mode=ParseMode.HTML,
        )
    except Exception:
        logger.exception("Error in cmd_start")
        await message.answer("Ошибка отображения меню.")


@dp.message(
    F.text.in_(
        [
            "🕒 Текущее время",
            "Текущее время",
        ]
    )
)
async def time_handler(message: types.Message):
    """Показ текущего времени"""

    try:
        now = datetime.now()

        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%d.%m.%Y")

        text = (
            f"<b>🕒 Текущее время:</b> "
            f"<code>{time_str}</code>\n"
            f"<b>📅 Дата:</b> "
            f"<code>{date_str}</code>"
        )

        await message.answer(
            text,
            reply_markup=back_kb,
            parse_mode=ParseMode.HTML,
        )

    except Exception:
        logger.exception("Error in time_handler")
        await message.answer("Ошибка получения времени.")


@dp.message(
    F.text.in_(
        [
            "🌤️ Температура",
            "Температура",
        ]
    )
)
async def temp_handler(message: types.Message):
    """Показ погоды"""

    city = "Семей"  

    try:
        report = await get_weather_async(city)

        text = f"<b>🌤️ Погода — {city}</b>\n\n{report}"

        await message.answer(
            text,
            reply_markup=back_kb,
            parse_mode=ParseMode.HTML,
        )

    except Exception:
        logger.exception("Error in temp_handler")
        await message.answer(
            "Не удалось получить погоду."
        )


@dp.message(
    F.text.in_(
        [
            "📊 Курсы валют",
            "Курсы валют",
        ]
    )
)
async def rates_handler(message: types.Message):
    """Показ курсов валют"""

    try:
        report = await get_rates_async()

        text = (
            "📊 <b>Курсы валют (KZT)</b>\n\n"
            f"{report}"
        )

        await message.answer(
            text,
            reply_markup=back_kb,
            parse_mode=ParseMode.HTML,
        )

    except Exception:
        logger.exception("Error in rates_handler")
        await message.answer(
            "Не удалось получить курсы валют."
        )


@dp.message(
    F.text.in_(
        [
            "🔙 Назад",
            "Назад",
        ]
    )
)
async def back_handler(message: types.Message):
    """Возврат в меню"""

    try:
        await message.answer(
            "Главное меню:",
            reply_markup=menu_kb,
        )

    except Exception:
        logger.exception("Error in back_handler")
        await message.answer("Ошибка возврата в меню.")


@dp.message()
async def fallback(message: types.Message):
    """Любой текст = поиск погоды по городу"""

    try:
        city = message.text.strip()

        report = await get_weather_async(city)

        await message.answer(
            f"<b>🌤️ Погода — {city}</b>\n\n{report}",
            reply_markup=back_kb,
            parse_mode=ParseMode.HTML,
        )

    except Exception:
        logger.exception("Error in fallback")
        await message.answer(
            "Не удалось получить данные.\n"
            "Введите другой город или используйте меню."
        )

# ---------------- MAIN ----------------


async def main():
    logger.info("Bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped")
    except Exception:
        logger.exception("Unexpected bot error")