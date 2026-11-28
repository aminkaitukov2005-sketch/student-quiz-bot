
import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

dp = Dispatcher()


@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Привет! 👋\n\n"
        "Добро пожаловать в Student Quiz!\n"
        "Бот для подготовки к экзаменам и зачётам.\n\n"
        "Проект успешно запущен!"
    )


async def main():
    if not TOKEN:
        raise ValueError("Токен бота не найден")

    bot = Bot(token=TOKEN)
    logging.basicConfig(level=logging.INFO)

    print("Проект запущен. Telegram-бот работает!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
