import aiomysql
from typing import Dict, Optional, List

# Подключение к базе данных
async def get_db_connection():
    return await aiomysql.connect(
        host='ваш хост',
        port='ваш порт',
        user='ваш логин',
        password='ваш пароль',
        db='ваша база',
        autocommit=True
    )



async def get_cuisines() -> Optional[List[Dict]]:
    conn = await get_db_connection()
    async with conn.cursor(aiomysql.DictCursor) as cursor:
        await cursor.execute("SELECT title FROM cuisines")
        result = await cursor.fetchall()  # fetchall для списка всех строк
    await conn.ensure_closed()  # или await conn.close() — зависит от вашей библиотеки
    return result

async def get_traits() -> Optional[List[Dict]]:
    conn = await get_db_connection()
    async with conn.cursor(aiomysql.DictCursor) as cursor:
        await cursor.execute("SELECT title FROM traits;")
        result = await cursor.fetchall()
    await conn.ensure_closed()
    return result

async def get_aver_bill() -> Optional[List[Dict]]:
    conn = await get_db_connection()
    async with conn.cursor(aiomysql.DictCursor) as cursor:
        await cursor.execute("SELECT aver_bill FROM restaurants GROUP BY aver_bill ORDER by aver_bill ASC;")
        result = await cursor.fetchall()
    await conn.ensure_closed()
    return result


async def get_rest_for_list(cuisine: str, trait: str, budget: int) -> Optional[List[Dict]]:
    conn = await get_db_connection()
    async with conn.cursor(aiomysql.DictCursor) as cursor:
        query = """
            SELECT
                r.res_name, 
                r.aver_bill
            FROM restaurants r
            JOIN restaurant_cuisine rc ON r.ID = rc.restaurant_id
            JOIN cuisines c ON rc.cuisine_id = c.ID
            JOIN restaurant_trait rt on r.ID = rt.res_id
            JOIN traits t on rt.trait_id = t.ID
            WHERE c.title LIKE %s AND t.title LIKE %s AND r.aver_bill = %s;
        """
        await cursor.execute(query, (cuisine, trait, budget))
        result = await cursor.fetchall()
    await conn.ensure_closed()
    return result

async def get_restaurant_by_name(name: str) -> Optional[Dict]:
    conn = await get_db_connection()
    async with conn.cursor(aiomysql.DictCursor) as cursor:
        query = """
            SELECT r.res_name as res_name, r.aver_bill as aver_bill, r.addresses as addresses, r.full_info as info_link
            FROM restaurants r
            WHERE r.res_name = %s;
        """
        await cursor.execute(query, (name,))
        result = await cursor.fetchone()
    await conn.ensure_closed()
    return result

async def get_all_cuisines(name: str) -> Optional[List[Dict]]:
    conn = await get_db_connection()
    async with conn.cursor(aiomysql.DictCursor) as cursor:
        query = """
            SELECT
                c.title as cuisine
            FROM restaurants r
            JOIN restaurant_cuisine rc ON r.ID = rc.restaurant_id
            JOIN cuisines c ON rc.cuisine_id = c.ID
            WHERE r.res_name = %s;
        """
        await cursor.execute(query, (name,))
        result = await cursor.fetchall()
    await conn.ensure_closed()
    return result

async def get_all_traits(name: str) -> Optional[List[Dict]]:
    conn = await get_db_connection()
    async with conn.cursor(aiomysql.DictCursor) as cursor:
        query = """
            SELECT
                t.title as trait
            FROM restaurants r
            JOIN restaurant_trait rt on r.ID = rt.res_id
            JOIN traits t on rt.trait_id = t.ID
            WHERE r.res_name LIKE %s;
        """
        await cursor.execute(query, (name,))
        result = await cursor.fetchall()
    await  conn.ensure_closed()
    return  result