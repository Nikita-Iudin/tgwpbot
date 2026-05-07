import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from bot.handlers.start import router as start_router
from bot.handlers.registration import router as registration_router
from bot.services.wp_client import WordPressClient
from config import settings

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )


async def main() -> None:
    setup_logging()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    dp.include_router(start_router)
    dp.include_router(registration_router)

    wp_client = WordPressClient()

    try:
        logger.info("Bot starting...")
        await dp.start_polling(bot)
    finally:
        await wp_client.close()
        await bot.session.close()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
