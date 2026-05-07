import logging

from aiogram import Bot

from bot.services.wp_client import WPUser
from config import settings

logger = logging.getLogger(__name__)


async def notify_admin(bot: Bot, user: WPUser) -> None:
    text = (
        "🆕 <b>Новая регистрация</b>\n\n"
        f"👤 Имя: <b>{user.first_name}</b>\n"
        f"👤 Фамилия: <b>{user.last_name}</b>\n"
        f"📱 Телефон: <code>{user.phone}</code>\n"
        f"📧 E-mail: <code>{user.email}</code>\n"
        f"🔑 Роль: <b>People</b>"
    )
    try:
        await bot.send_message(chat_id=settings.admin_chat_id, text=text, parse_mode="HTML")
    except Exception:
        logger.exception("Failed to send admin notification")


async def notify_user_success(bot: Bot, chat_id: int, user: WPUser) -> None:
    text = (
        "✅ <b>Вы успешно зарегистрированы!</b>\n\n"
        f"👤 {user.first_name} {user.last_name}\n"
        f"📱 {user.phone}\n"
        f"📧 {user.email}\n\n"
        "Ваши данные сохранены в системе."
    )
    try:
        await bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")
    except Exception:
        logger.exception("Failed to send user success notification")
