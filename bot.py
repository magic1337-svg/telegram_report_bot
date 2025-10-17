import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

import os
TOKEN = os.getenv("8414420311:AAHH29P0MCsdSbA0ViZjN4CqUiIimX7rPrM")
bot = Bot(token=TOKEN)
dp = Dispatcher()

# Хранилище данных пользователей
user_data = {}

@dp.message(Command("start"))
async def start(message: types.Message):
    user_data[message.from_user.id] = {
        "name": "",
        "rate": None,
        "shifts": [],
        "shift_count": None
    }
    await message.answer("Привет! Введи своё ФИО:")

@dp.message(lambda msg: msg.from_user.id in user_data and user_data[msg.from_user.id]["name"] == "")
async def get_name(message: types.Message):
    user_data[message.from_user.id]["name"] = message.text.strip()
    await message.answer("Отлично! Введи текущий курс доллара (например: 92.50):")

@dp.message(lambda msg: msg.from_user.id in user_data and user_data[msg.from_user.id]["rate"] is None)
async def get_rate(message: types.Message):
    try:
        rate = float(message.text.replace(",", "."))
        user_data[message.from_user.id]["rate"] = rate
        await message.answer("Принято ✅ Сколько смен в этой неделе?")
    except ValueError:
        await message.answer("Введите число в формате: 92.50")

@dp.message(lambda msg: msg.from_user.id in user_data and user_data[msg.from_user.id]["shift_count"] is None and user_data[msg.from_user.id]["rate"] is not None)
async def get_shift_count(message: types.Message):
    try:
        count = int(message.text)
        if count <= 0:
            await message.answer("Количество смен должно быть больше нуля.")
            return
        user_data[message.from_user.id]["shift_count"] = count
        await message.answer(f"Хорошо! Теперь введи дату и заработок за смену №1 (пример: 06.10.2025 168.53)")
    except ValueError:
        await message.answer("Введите количество смен числом (например: 5)")

@dp.message()
async def get_shift_data(message: types.Message):
    user_id = message.from_user.id
    data = user_data.get(user_id)

    if not data:
        await message.answer("Начни с команды /start 😊")
        return

    if data["rate"] is None or data["shift_count"] is None:
        await message.answer("Сначала укажи курс и количество смен 💰")
        return

    try:
        parts = message.text.strip().split()
        if len(parts) != 2:
            await message.answer("Введите данные в формате: 06.10.2025 168.53")
            return

        date, value = parts[0], float(parts[1].replace(",", "."))
        data["shifts"].append((date, value))
    except ValueError:
        await message.answer("Ошибка! Введите в формате: 06.10.2025 168.53")
        return

    if len(data["shifts"]) < data["shift_count"]:
        await message.answer(f"Введи дату и заработок за смену №{len(data['shifts']) + 1} (пример: 07.10.2025 200.75)")
    else:
        total_usd = sum(v for _, v in data["shifts"])
        total_rub = total_usd * data["rate"]

        report_lines = "\n".join([
            f"{date} | {amount:,.2f}$"
            for date, amount in data["shifts"]
        ])

        report = f"""
Модель :
{data['name']}
Количество смен: {data['shift_count']}
{report_lines}

___
Итог: {total_usd:,.2f}$ (~{total_rub:,.2f}₽ по курсу {data['rate']})
Количество продвижений: 0 (0$)
{data['name']}
""".strip()

        await message.answer(report)
        user_data[user_id] = {"name": "", "rate": None, "shifts": [], "shift_count": None}

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
