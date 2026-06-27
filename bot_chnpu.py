import asyncio
import aiohttp
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

bot = Bot(token=TOKEN)
dp = Dispatcher()

SITES = {
    "chnpu": {"name": "ЧНПУ", "domain": "chnpu.edu.ua", "type": "wp"},
    "nu4k": {"name": "nu4k", "domain": "nu4k.wordpress.com", "type": "wpcom"}
}

def period_keyboard():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 день", callback_data="period_1")],
        [InlineKeyboardButton(text="3 дні", callback_data="period_3")],
        [InlineKeyboardButton(text="7 днів", callback_data="period_7")],
        [InlineKeyboardButton(text="14 днів", callback_data="period_14")],
        [InlineKeyboardButton(text="30 днів", callback_data="period_30")],
    ])
    return keyboard

@dp.message(Command("start"))
async def start(message: Message):
    await message.answer("👋 Бот моніторингу сайтів\nОберіть дію:", reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Перевірити зміни", callback_data="check_changes")]
    ]))

@dp.callback_query(F.data == "check_changes")
async def choose_site(callback):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="ЧНПУ (chnpu.edu.ua)", callback_data="site_chnpu")],
        [InlineKeyboardButton(text="nu4k", callback_data="site_nu4k")],
    ])
    await callback.message.answer("Оберіть сайт:", reply_markup=keyboard)
    await callback.answer()

@dp.callback_query(F.data.startswith("site_"))
async def choose_period(callback):
    site_key = callback.data.split("_")[1]
    await callback.message.answer("Оберіть період:", reply_markup=period_keyboard())
    # Зберігаємо вибраний сайт (тимчасово в callback_data)
    await callback.answer()

@dp.callback_query(F.data.startswith("period_"))
async def check_changes(callback):
    days = int(callback.data.split("_")[1])
    await callback.message.answer(f"🔄 Перевіряю зміни за {days} днів...")

    # Тут можна розширити для chnpu
    url = "https://public-api.wordpress.com/wp/v2/sites/chnpu.edu.ua/posts?per_page=20"
    # Для chnpu.edu.ua може знадобитися інший URL — протестуємо

    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                data = await resp.json()
                text = f"📋 Зміни за {days} днів:\n\n"
                for post in data:
                    text += f"• <a href='{post['link']}'>{post['title']['rendered']}</a> ({post['modified'][:10]})\n"
                await callback.message.answer(text, parse_mode="HTML", disable_web_page_preview=True)
            else:
                await callback.message.answer("Помилка підключення до сайту.")
    await callback.answer()

async def main():
    print("🤖 Бот запущений")
    await dp.start_polling(bot)

if __name__ == "__main__":
    import os
    asyncio.run(main())
