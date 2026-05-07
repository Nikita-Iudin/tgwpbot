from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from bot.handlers.registration import RegStates

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Зарегистрироваться", callback_data="register")],
    ])
    await message.answer(
        "👋 Привет! Я бот регистрации.\n\n"
        "Нажмите кнопку ниже, чтобы зарегистрироваться в системе.",
        reply_markup=kb,
    )


@router.callback_query(F.data == "register")
async def start_registration(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(RegStates.first_name)
    await callback.message.answer("Введите ваше <b>имя</b>:", parse_mode="HTML")
