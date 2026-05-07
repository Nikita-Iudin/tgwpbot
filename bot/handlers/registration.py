import logging

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State

from bot.services.wp_client import WordPressClient, WPUser
from bot.services.notifier import notify_admin, notify_user_success
from bot.utils.validators import validate_name, validate_phone, validate_email, normalize_phone

logger = logging.getLogger(__name__)


class RegStates(StatesGroup):
    first_name = State()
    last_name = State()
    phone = State()
    email = State()
    confirm = State()


router = Router()

wp_client = WordPressClient()


@router.message(F.text == "/cancel")
async def cancel_registration(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("❌ Регистрация отменена.")


@router.message(RegStates.first_name)
async def process_first_name(message: Message, state: FSMContext) -> None:
    if not validate_name(message.text):
        await message.answer("Имя не может быть пустым. Попробуйте ещё раз:")
        return

    await state.update_data(first_name=message.text.strip())
    await state.set_state(RegStates.last_name)
    await message.answer("Введите вашу <b>фамилию</b>:", parse_mode="HTML")


@router.message(RegStates.last_name)
async def process_last_name(message: Message, state: FSMContext) -> None:
    if not validate_name(message.text):
        await message.answer("Фамилия не может быть пустой. Попробуйте ещё раз:")
        return

    await state.update_data(last_name=message.text.strip())
    await state.set_state(RegStates.phone)
    await message.answer(
        "Введите ваш <b>номер телефона</b> в формате +7XXXXXXXXXX:",
        parse_mode="HTML",
    )


@router.message(RegStates.phone)
async def process_phone(message: Message, state: FSMContext) -> None:
    phone = normalize_phone(message.text)

    if not validate_phone(phone):
        await message.answer("Неверный формат телефона. Введите в формате +7XXXXXXXXXX:")
        return

    await state.update_data(phone=phone)
    await state.set_state(RegStates.email)
    await message.answer("Введите ваш <b>e-mail</b>:", parse_mode="HTML")


@router.message(RegStates.email)
async def process_email(message: Message, state: FSMContext) -> None:
    email = message.text.strip().lower()

    if not validate_email(email):
        await message.answer("Неверный формат e-mail. Попробуйте ещё раз:")
        return

    email_exists = await wp_client.check_email_exists(email)
    if email_exists:
        await message.answer(
            "⚠️ Этот e-mail уже зарегистрирован в системе.\n"
            "Введите другой e-mail:"
        )
        return

    await state.update_data(email=email)

    data = await state.get_data()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm"),
            InlineKeyboardButton(text="❌ Отмена", callback_data="cancel"),
        ],
    ])
    summary = (
        f"<b>Проверьте ваши данные:</b>\n\n"
        f"👤 Имя: {data['first_name']}\n"
        f"👤 Фамилия: {data['last_name']}\n"
        f"📱 Телефон: {data['phone']}\n"
        f"📧 E-mail: {data['email']}"
    )
    await state.set_state(RegStates.confirm)
    await message.answer(summary, parse_mode="HTML", reply_markup=kb)


@router.callback_query(F.data == "cancel", RegStates.confirm)
async def cancel_confirm(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    await callback.message.answer("❌ Регистрация отменена.")


@router.callback_query(F.data == "confirm", RegStates.confirm)
async def confirm_registration(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    await state.clear()

    user = WPUser(
        first_name=data["first_name"],
        last_name=data["last_name"],
        phone=data["phone"],
        email=data["email"],
    )

    await callback.message.answer("⏳ Регистрация...")

    try:
        result = await wp_client.create_user(user)
    except Exception:
        logger.exception("WP create user error")
        await callback.message.answer("❌ Ошибка при регистрации. Попробуйте позже.")
        return

    if result["success"]:
        await notify_user_success(callback.bot, callback.from_user.id, user)
        await notify_admin(callback.bot, user)
    else:
        error_msg = result.get("message", "Неизвестная ошибка")
        await callback.message.answer(f"❌ Ошибка: {error_msg}")
