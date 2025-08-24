#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from datetime import datetime

import requests
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# -------------------------------------------------
# 1️⃣ توکن ربات تلگرام
# -------------------------------------------------
TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TOKEN:
    raise RuntimeError("❌ متغیر محیطی TELEGRAM_TOKEN تنظیم نشده!")

bot = telebot.TeleBot(TOKEN)

# -------------------------------------------------
# 2️⃣ کلید API نوسان برای دلار و طلا
# -------------------------------------------------
NAVASAN_API_KEY = os.getenv("NAVASAN_KEY")
if not NAVASAN_API_KEY:
    raise RuntimeError("❌ متغیر محیطی NAVASAN_KEY تنظیم نشده!")

# -------------------------------------------------
# 3️⃣ دریافت قیمت دلار و طلا از Navasan
# -------------------------------------------------
def get_price_navasan(symbol: str) -> int | None:
    url = f"https://api.navasan.net/v1/last/{symbol}?api_key={NAVASAN_API_KEY}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return int(data["value"])
    except Exception as e:
        print(f"⚠️ خطا در دریافت {symbol} از Navasan: {e}")
        return None

# -------------------------------------------------
# 4️⃣ دریافت قیمت بیت‌کوین دلاری از CoinGecko
# -------------------------------------------------
def get_price_bitcoin() -> int | None:
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return int(data["bitcoin"]["usd"])
    except Exception as e:
        print(f"⚠️ خطا در دریافت بیت‌کوین: {e}")
        return None

# -------------------------------------------------
# 5️⃣ ساخت پیام قیمت‌ها
# -------------------------------------------------
def get_prices_message() -> str:
    now = datetime.now()
    prices = {
        "دلار": get_price_navasan("usd_rl"),
        "طلا": get_price_navasan("geram18"),
        "بیت‌کوین": get_price_bitcoin()
    }

    msg_lines = [f"📊 گزارش قیمت ({now.strftime('%Y-%m-%d %H:%M')})", ""]

    for name, price in prices.items():
        if price is not None:
            if name == "بیت‌کوین":
                msg_lines.append(f"{name} 💰 {price:,} دلار")
            else:
                msg_lines.append(f"{name} 💰 {price:,} تومان")
        else:
            msg_lines.append(f"{name}: ❌ دریافت نشد")
        msg_lines.append("")

    return "\n".join(msg_lines)

# -------------------------------------------------
# 6️⃣ دکمه Inline برای آپدیت قیمت‌ها
# -------------------------------------------------
def get_update_keyboard():
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("آپدیت قیمت‌ها 🔄", callback_data="update_prices"))
    return keyboard

# -------------------------------------------------
# 7️⃣ هندلر /start
# -------------------------------------------------
@bot.message_handler(commands=["start"])
def start(message):
    chat_id = message.chat.id
    msg = bot.send_message(chat_id, "سلام 👋\nبرای مشاهده قیمت‌ها روی دکمه زیر بزنید.", reply_markup=get_update_keyboard())

# -------------------------------------------------
# 8️⃣ هندلر Callback دکمه
# -------------------------------------------------
@bot.callback_query_handler(func=lambda call: call.data == "update_prices")
def update_prices(call):
    msg = get_prices_message()
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, msg, reply_markup=get_update_keyboard())

# -------------------------------------------------
# 9️⃣ اجرای ربات
# -------------------------------------------------
print("🚀 ربات در حال اجرا ...")
bot.infinity_polling()
