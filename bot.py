import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from config import API_TOKEN
from database import create_table
from questQwiz import cmd_start, cmd_quiz, handle_answer, show_stats

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# Регистрация хендлеров
dp.message(Command("start"))(cmd_start)
dp.message(Command("quiz"))(cmd_quiz)
dp.message(Command("stats"))(show_stats)  # <-- новая команда
dp.message(lambda msg: msg.text == "Начать игру")(cmd_quiz)
dp.callback_query(lambda c: c.data.startswith("answer_"))(handle_answer)

async def main():
    await create_table()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())