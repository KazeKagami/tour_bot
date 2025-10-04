from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from database import get_cuisines, get_aver_bill, get_rest_for_list, get_all_cuisines, get_traits, get_all_traits
from typing import List, Dict

async def fetch_res_cuisines(res_name: str) -> List[Dict]:
    cuisines_list = await get_all_cuisines(res_name)
    return cuisines_list

async def fetch_res_traits(res_name: str) -> List[Dict]:
    traits_list = await get_all_traits(res_name)
    return traits_list

async def fetch_res_for_list(cuisine: str, trait: str, budget: int) -> List[Dict]:
    restaurants_db = await get_rest_for_list(cuisine, trait, budget)
    return restaurants_db

########################################################################################################################

async def fetch_cuisines() -> list[str]:
    cuisines = await get_cuisines()
    return [c['title'] for c in cuisines]

async def fetch_budget() -> list[int]:
    budget = await get_aver_bill()
    return [c['aver_bill'] for c in budget]

async def fetch_traits() -> list[str]:
    trait = await get_traits()
    return [c['title'] for c in trait]

########################################################################################################################

async def get_cuisine_keyboard():
    cuisines_list = await fetch_cuisines()
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=c)] for c in cuisines_list],
        resize_keyboard=True
    )

async def get_budget_keyboard():
    budget_list = await fetch_budget()
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=str(c))] for c in budget_list],
        resize_keyboard=True
    )

async def get_trait_keyboard():
    trait_list = await fetch_traits()
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=c)] for c in trait_list],
        resize_keyboard=True
    )