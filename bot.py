import random
from aiogram import Bot, Dispatcher, executor, types
from PIL import Image
import os

TOKEN = os.getenv("TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

user_data = {}

def mosaic(img, size=20):
    w, h = img.size
    img = img.resize((w//size, h//size), Image.NEAREST)
    img = img.resize((w, h), Image.NEAREST)
    return img

@dp.message_handler(commands=["start"])
async def start(msg: types.Message):
    img = Image.open("images/hidden.jpg")
    m_img = mosaic(img)

    user_data[msg.from_user.id] = {
        "original": img,
        "current": m_img
    }

    os.makedirs("tmp", exist_ok=True)
    path = f"tmp/{msg.from_user.id}.png"
    m_img.save(path)

    kb = types.InlineKeyboardMarkup()
    for i in ["✌ 가위", "✊ 바위", "✋ 보"]:
        kb.add(types.InlineKeyboardButton(i, callback_data=i))

    await msg.answer_photo(
        open(path, "rb"),
        caption="가위바위보를 선택하세요!",
        reply_markup=kb
    )

@dp.callback_query_handler()
async def game(call: types.CallbackQuery):
    uid = call.from_user.id
    user = call.data.split()[-1]
    bot_choice = random.choice(["가위","바위","보"])

    result = "패배"
    if user == bot_choice:
        result = "무승부"
    elif (user=="가위" and bot_choice=="보") or \
         (user=="바위" and bot_choice=="가위") or \
         (user=="보" and bot_choice=="바위"):
        result = "승리"

    reveal = {"승리":150, "무승부":50, "패배":10}[result]

    orig = user_data[uid]["original"]
    cur = user_data[uid]["current"]

    for _ in range(reveal):
        x = random.randint(0, orig.size[0]-1)
        y = random.randint(0, orig.size[1]-1)
        cur.putpixel((x,y), orig.getpixel((x,y)))

    path = f"tmp/{uid}.png"
    cur.save(path)

    await call.message.edit_media(
        media=types.InputMediaPhoto(
            open(path, "rb"),
            caption=f"{result}! (봇: {bot_choice})"
        ),
        reply_markup=call.message.reply_markup
    )

if __name__ == "__main__":
    executor.start_polling(dp)
