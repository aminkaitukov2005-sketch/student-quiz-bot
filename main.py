
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

from database import init_db, add_user

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

dp = Dispatcher()


@dp.message(CommandStart())
async def start_handler(message: Message):
    user = message.from_user

    add_user(user.id, user.full_name)

    print(f"Пользователь зарегистрирован или уже существует: {user.id}")

    await message.answer(
        f"Привет, {user.first_name}! 👋\n\n"
        "Добро пожаловать в Student Quiz!\n"
        "Бот для подготовки к экзаменам и зачётам.\n\n"
        "✅ Ваши данные сохранены в базе данных."
    )


async def main():
    if not TOKEN:
        raise ValueError("Токен бота не найден")

    init_db()

    bot = Bot(token=TOKEN)
    logging.basicConfig(level=logging.INFO)

    print("Проект запущен. Telegram-бот работает!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
