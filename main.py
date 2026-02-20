import asyncio
import aiohttp
from aiogram import  Bot, Dispatcher,types
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import Command
from aiogram import F
from aiogram.types import CallbackQuery
import tracemalloc

tracemalloc.start()

api_token = "8577020377:AAH4Yro64coQOW1yuJ6rNLEMWAml9pnVytw"

mybot = Bot(token=api_token)
disp = Dispatcher() #отримує вхідні події від бота та направляє їх до відповідних handler

location = {}  # зберігає локації юзерів

location_btn = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Відправити локацію", request_location=True)],
            [KeyboardButton(text="/ShowWeather")],
            [KeyboardButton(text="/ShowCity")]
        ],
    resize_keyboard=True,
    one_time_keyboard=True
)

@disp.message(CommandStart())
async def startH(msg: Message):
    keyb = InlineKeyboardMarkup(inline_keyboard=[
               [
                   InlineKeyboardButton(text="Clear",callback_data="clear")
               ]
                            ])
    btnClear = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text = "Clear")]
        ],  resize_keyboard =True
    )
    await msg.answer("Привіт, Я новий бот",
                     reply_markup=location_btn)


@disp.message(F.location) # фільтр- спрацьовує тільки якщо є локація
async def save_location(message: Message):
    location[message.from_user.id] = (message.location.latitude, message.location.longitude)
    await message.answer("Локація збережена", location=location[message.from_user.id])

@disp.message(Command("ShowCity"))
async def showCity(msg: Message):
    if msg.from_user.id in location:
        lat, lon = location[msg.from_user.id]

        city_url = f"https://api.bigdatacloud.net/data/reverse-geocode-client?latitude={lat}&longitude={lon}&localityLanguage=uk"

        async with aiohttp.ClientSession() as session:
            async with session.get(city_url) as response:
                data = await response.json()
        city = data["city"]
        locality = data["locality"]
        await msg.answer(f"{city}, {locality}")
    else:
        await msg.answer("Будь ласка, спочатку надішліть свою локацію")


@disp.message(Command("ShowWeather"))
async def showWeather(msg: Message):
    if msg.from_user.id in location:
        lat, lon = location[msg.from_user.id]
        weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m"

        async with aiohttp.ClientSession() as session:
            async with session.get(weather_url) as response:
                data1 = await response.json()
        temp = data1["current"]["temperature_2m"]

        await msg.answer(f"Погода: {temp} ")
    else:
        await msg.answer("Будь ласка, спочатку надішліть свою локацію")

@disp.message(F.text == "Clear")
async def clear(message: Message):
    print("Method clear run")
    chatId= message.chat.id
    msgId = message.message_id
    for i in range(10):
        try:
            print("Try started")
            await mybot.delete_message(chatId, msgId-i)
        except :
            pass

@disp.callback_query(F.data == "clear")
async def clear(callback: CallbackQuery):
    print("Method clear run")
    chatId= callback.message.chat.id
    msgId = callback.message.message_id
    for i in range(10):
        try:
            print("Try started")
            await mybot.delete_message(chatId, msgId-i)
        except :
            pass

async def startBot():
    await disp.start_polling(mybot)


asyncio.run(startBot())