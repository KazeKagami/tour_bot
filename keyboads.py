from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_back_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🔙 В главное меню")]],
        resize_keyboard=True
    )


def faq():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔍 Поиск", callback_data="start")],
            [InlineKeyboardButton(text="❓ FAQ", callback_data="faq")]
        ]
    )



def start_choice(ret = None, end = None):
    if end == 1:
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="✅ Подтвердить поиск", callback_data="confirm_choice")],
                [InlineKeyboardButton(text="🔁 Начать заново", callback_data="start")]
            ]
        )
    elif ret == 1:
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🔁 Начать заново", callback_data="start")]
            ]
        )

def current_settings(cuisine, budget, trait):
    text_do = "Желаете что-то изменить?"
    return f"{text_do}\n\n<b><u>📌 Ваши текущие настройки:</u>\nКухня</b>: {cuisine}\n<b>Атмосфера</b>: {trait}\n<b>Бюджет</b>: {budget}"


def back_to_list():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔙 Назад к списку")]
        ]
    )

def addresses_likeable(items: list) -> str:
    if not items:
        return "Не указано"
    return "\n".join(f"• {item}" for item in items)
