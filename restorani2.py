import logging
import asyncio
import random

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram import Router, F
from aiogram.types import ReplyKeyboardRemove

from database import get_restaurant_by_name
from keyboads import faq, start_choice, addresses_likeable, current_settings
from data_funcs import get_cuisine_keyboard, get_trait_keyboard, get_budget_keyboard, \
    fetch_cuisines, fetch_traits, fetch_res_for_list, fetch_res_cuisines, fetch_res_traits, fetch_budget

API_TOKEN = "ваш токен"

logging.basicConfig(
    level=logging.INFO,
    handlers=[logging.StreamHandler()]  # Только консоль
)

logger = logging.getLogger(__name__)
bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
router = Router()


class SearchRestaurant(StatesGroup):
    choosing_cuisine = State()
    choosing_trait = State()
    choosing_budget = State()

@router.message(CommandStart())
@router.message(F.text == "🔙 В главное меню")
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Привет! Это бот по выбору ресторанов в Ростове-на-Дону по твоим критериям!\n"
        "Что вы хотите сейчас сделать?",
        reply_markup=faq()
    )

@router.callback_query(lambda c: c.data == "faq")
async def show_info(callback: CallbackQuery):
    await callback.message.answer(
        "Этот бот поможет тебе подобрать ресторан по кухне и бюджету в Ростове-на-Дону. "
        "Просто начни с кнопки 'Начать поиск'!"
        "\nБот не совершенен! Если что-то пошло не так, прописывайте /start!"
    )

########################################################################################################################
#### Choosing settings ####
########################################################################################################################

@router.callback_query(lambda c: c.data == "start")
async def choosing_cuisine(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    await state.set_state(SearchRestaurant.choosing_cuisine)
    await callback.message.answer("Выберите кухню из списка:", reply_markup=await get_cuisine_keyboard())

@router.message(SearchRestaurant.choosing_cuisine)
async def choosing_trait(message: Message, state: FSMContext):
    cuisines = await fetch_cuisines()
    if message.text not in cuisines:
        await message.answer("Пожалуйста, выберите кухню из списка:", reply_markup=await get_cuisine_keyboard())
        return
    await state.update_data(cuisine=message.text)
    await state.set_state(SearchRestaurant.choosing_trait)
    await message.answer("Выберите атмсоферу из списка:", reply_markup=await get_trait_keyboard())

@router.message(SearchRestaurant.choosing_trait)
async def choosing_budget(message: Message, state: FSMContext):
    traits = await fetch_traits()
    if message.text not in traits:
        await message.answer("Пожалуйста, выберите атмосферу из списка:", reply_markup=await get_trait_keyboard())
        return
    await state.update_data(trait=message.text)
    await state.set_state(SearchRestaurant.choosing_budget)
    await message.answer("Выберите средний чек из списка:", reply_markup=await get_budget_keyboard())

@router.message(SearchRestaurant.choosing_budget)
async def choosing_budget_process(message: Message, state: FSMContext):
    budget = await fetch_budget()
    if not message.text.isdigit() or int(message.text) not in [int(b) for b in budget]:
        await message.answer("Пожалуйста, выберите сумму из предложенных вариантов.",
                             reply_markup=await get_budget_keyboard())
        return
    await state.update_data(budget=message.text, budget_choose = True)
    data = await state.get_data()
    cuisine = data.get("cuisine")
    trait = data.get("trait")
    budget = data.get("budget")
    await message.answer(text=f"{current_settings(cuisine, budget, trait)}", reply_markup=ReplyKeyboardRemove(), parse_mode="HTML")
    await message.answer("Если текущие настройки вас не устраивают вы можете начать заново.\nВ ином случае вы можете подтвердить выбор:", reply_markup=start_choice(end=1))

########################################################################################################################
#### Res's show settings ####
########################################################################################################################

@router.callback_query(lambda c: c.data == "confirm_choice")
async def show_restaurants(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    cuisine = data.get("cuisine")
    trait = data.get("trait")
    budget = data.get("budget")

    if not cuisine or not trait or not budget:
        await callback.message.answer("У вас должны быть заполнены все параметры", reply_markup=start_choice(ret=1))

    restaurants = await fetch_res_for_list(cuisine, trait, budget)

    if not restaurants:
        await state.clear()
        await callback.message.answer("Рестораны по вашему запросу не найдены. Попробуйте заново.", reply_markup=start_choice(end=1))
        return

    random.shuffle(restaurants)
    top_res = restaurants[:5]
    await state.update_data(restaurants=top_res)

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"{r['res_name']} • {r['aver_bill']}₽",
                                  callback_data=f"details:{r['res_name']}")]
            for r in top_res
        ]
    )
    await callback.message.answer(f"Вот подходящие рестораны кухни {cuisine} с бюджетом {budget}₽:", reply_markup=keyboard)
    await callback.message.answer("Чтобы поменять запрос вернитесь в главное меню", reply_markup=start_choice(ret=1))



@router.callback_query(lambda c: c.data.startswith("details:"))
async def show_details(callback: CallbackQuery):
    res_name = callback.data.split("details:", 1)[1]
    restaurant = await get_restaurant_by_name(res_name)

    cuisines_list = await fetch_res_cuisines(res_name)
    cuisines_names = [c['cuisine'] for c in cuisines_list] if cuisines_list else []

    traits_list = await fetch_res_traits(res_name)
    traits_names = [c['trait'] for c  in traits_list] if traits_list else []

    addresses = restaurant['addresses'].split(", ")
    addresses_html = addresses_likeable(addresses)

    if not restaurant:
        await callback.message.answer("Информация о ресторане не найдена.")
        await callback.answer()
        return

    msg = (
        f"🍽 <b><u>{restaurant['res_name']}</u></b>\n"
        f"📍 <b><u>Адрес:</u></b> {addresses_html}\n"
        f"💰 <b><u>Средний чек:</u></b> {restaurant['aver_bill']}₽\n"
        f"🍴 <b><u>Кухня:</u></b> {', '.join(cuisines_names) if cuisines_names else 'Не указано'}\n"
        f"🌸 <b><u>Атмосфера:</u></b> {', '.join(traits_names) if traits_names else '-'}\n\n"
        f"<a href='{restaurant['info_link']}'>Посмотреть подробнее</a>"
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад к списку", callback_data="back_to_list")]
        ]
    )
    await callback.message.edit_text(msg, reply_markup=keyboard, parse_mode="HTML")
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_list")
async def back_to_list(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    restaurants = data.get("restaurants", [])
    cuisine = data.get("cuisine")
    trait = data.get("trait")
    budget = data.get("budget")

    if not restaurants or not cuisine or not trait or not budget:
        await callback.message.answer("Не удалось восстановить список. Начните заново.")
        await callback.answer()
        return

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"{r['res_name']} • {r['aver_bill']}₽", callback_data=f"details:{r['res_name']}")]
            for r in restaurants
        ]
    )
    await callback.message.edit_text(
        f"Вот подходящие рестораны кухни {cuisine} с бюджетом {budget}₽:",
        reply_markup=keyboard
    )
    await callback.answer()




async def main():
    logger.info("Запуск бота...")
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
