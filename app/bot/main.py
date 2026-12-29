import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.filters import ExceptionTypeFilter

from app.bot.api import ApiError, api
from app.bot.config import bot_settings
from app.bot.handlers import on_api_error, router


async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=bot_settings.bot_token)
    dp = Dispatcher()
    dp.include_router(router)
    dp.errors.register(on_api_error, ExceptionTypeFilter(ApiError))
    try:
        await dp.start_polling(bot)
    finally:
        await api.close()


if __name__ == "__main__":
    asyncio.run(main())
