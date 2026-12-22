import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import telebot
from telebot import apihelper
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

apihelper.API_URL = "https://tapi.bale.ai/bot{0}/{1}"
BOT_TOKEN = "845122826:8V32MhzmyCq4-WWTLR8VB4PmFwlb_h5Un10"
ADMIN_ID = 1760616325

bot = telebot.TeleBot(BOT_TOKEN)
user_state = {}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive")

def run_web():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()

def main_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    markup.add(
        KeyboardButton("🎮 ورود به بازی"),
        KeyboardButton("❓ راهنما"),
        KeyboardButton("☎️ پشتیبانی")
    )
    return markup

def cancel_markup():
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    markup.add(KeyboardButton("🔙 لغو"))
    return markup

SUPPORT_TEXT = "☎️ پشتیبانی CuBiCA\n\nپیامت رو بنویس و بفرست، مستقیم به دست مدیر بازی می‌رسه و جوابش همین‌جا برات میاد.\n\n🖼 عکس، ویس یا فایل هم می‌تونی بفرستی"

@bot.message_handler(commands=['start'])
def start(message):
    user_state.pop(message.from_user.id, None)
    bot.send_message(
        message.chat.id,
        "به CuBiCA خوش‌آمدید\nاز منوی زیر انتخاب کنید:",
        reply_markup=main_menu()
    )

@bot.message_handler(func=lambda m: m.text == "🎮 ورود به بازی")
def game_btn(message):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🎮 ورود به بازی", url="https://cubicraft.github.io/Cubica/"))
    bot.send_message(message.chat.id, "🎮 برای ورود به بازی روی دکمه زیر بزن:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "❓ راهنما")
def help_btn(message):
    user_state.pop(message.from_user.id, None)
    text = (
        "❓ راهنمای CuBiCA\n\n"
        "🕹 کنترل‌ها\n"
        "👈 سمت چپ: جوی‌استیک برای راه رفتن\n"
        "👉 سمت راست: انگشت رو بکش تا دورت رو ببینی\n"
        "🔴 دکمه‌ی بزرگ: شلیک • 💣 نارنجک • 🔄 پر کردن\n\n"
        "Cubx و Cubi\n"
        "کوبی رو با کشتن دشمن، مأموریت‌ها، جایزه‌ی روزانه و گردونه جمع کن. "
        "کوبکس برای آیتم‌های کمیابه و از داخل بازی خریدنیه.\n\n"
        "🎁 جایزه‌ها\n"
        "هر روز «جایزه رایگان» و «گردونه» رو بگیر\n\n"
        "❓ سؤال یا مشکل داری؟\n"
        "دکمه‌ی «☎️ پشتیبانی» رو بزن، جوابت همین‌جا میاد."
    )
    bot.send_message(message.chat.id, text, reply_markup=cancel_markup())

@bot.message_handler(func=lambda m: m.text == "☎️ پشتیبانی")
def support_btn(message):
    user_state[message.from_user.id] = "support"
    bot.send_message(message.chat.id, SUPPORT_TEXT, reply_markup=cancel_markup())

@bot.message_handler(func=lambda m: m.text == "🔙 لغو")
def cancel_btn(message):
    user_state.pop(message.from_user.id, None)
    bot.send_message(message.chat.id, "به CuBiCA خوش‌آمدید\nاز منوی زیر انتخاب کنید:", reply_markup=main_menu())

@bot.message_handler(content_types=['text', 'photo', 'voice', 'document', 'audio', 'video', 'sticker'])
def handle_messages(message):
    uid = message.from_user.id

    if user_state.get(uid) == "support":
        username = f"@{message.from_user.username}" if message.from_user.username else "بدون‌یوزرنیم"
        text = (
            "📨 پیام به پشتیبانی\n"
            f"👤 کاربر: {username}\n"
            f"🆔 آیدی: {uid}\n\n"
        )
        if message.text:
            text += f"📝 پیام: {message.text}"
        elif message.caption:
            text += f"📝 کپشن: {message.caption}"

        markup = InlineKeyboardMarkup(row_width=2)
      
        markup.add(
            InlineKeyboardButton(":no_entry_sign: مسدود کردن کاربر", callback_data=f"block_{uid}"),

          InlineKeyboardButton(":warning: اخطار دادن به کاربر", callback_data=f"warn_{uid}"),
            InlineKeyboardButton(":speech_balloon: جواب به کاربر", callback_data=f"reply_{uid}"),
            InlineKeyboardButton(":bust_in_silhouette: رفتن به پروفایل", callback_data=f"profile_{uid}")
        )

        try:
            if message.text:
                bot.send_message(ADMIN_ID, text, reply_markup=markup)
            elif message.photo:
                bot.send_photo(ADMIN_ID, message.photo[-1].file_id, caption=text, reply_markup=markup)
            elif message.voice:
                bot.send_voice(ADMIN_ID, message.voice.file_id, caption=text, reply_markup=markup)
            elif message.document:
                bot.send_document(ADMIN_ID, message.document.file_id, caption=text, reply_markup=markup)
            elif message.audio:
                bot.send_audio(ADMIN_ID, message.audio.file_id, caption=text, reply_markup=markup)
            elif message.video:
                bot.send_video(ADMIN_ID, message.video.file_id, caption=text, reply_markup=markup)
            elif message.sticker:
                bot.send_sticker(ADMIN_ID, message.sticker.file_id, reply_markup=markup)
                bot.send_message(ADMIN_ID, text)
            bot.send_message(uid, ":white_check_mark: پیامت به پشتیبانی ارسال شد. منتظر جواب باش.", reply_markup=main_menu())
        except Exception as e:
            bot.send_message(ADMIN_ID, f":x: خطا در ارسال: {e}")

        user_state.pop(uid, None)
        return

    if uid == ADMIN_ID and str(user_state.get(ADMIN_ID, "")).startswith("reply_"):
        target = int(user_state[ADMIN_ID].split("_")[1])
        try:
            if message.text:
                bot.send_message(target, f":speech_balloon: جواب پشتیبانی:\n{message.text}", reply_markup=main_menu())
            elif message.photo:
                bot.send_photo(target, message.photo[-1].file_id, caption=":speech_balloon: جواب پشتیبانی", reply_markup=main_menu())
            elif message.voice:
                bot.send_voice(target, message.voice.file_id, caption=":speech_balloon: جواب پشتیبانی", reply_markup=main_menu())
            elif message.document:
                bot.send_document(target, message.document.file_id, caption=":speech_balloon: جواب پشتیبانی", reply_markup=main_menu())
            bot.send_message(ADMIN_ID, ":white_check_mark: جواب برای کاربر ارسال شد.")
        except Exception as e:
            bot.send_message(ADMIN_ID, f":x: خطا در ارسال جواب: {e}")
        user_state.pop(ADMIN_ID, None)
        return

    bot.send_message(message.chat.id, "از منوی زیر انتخاب کن:", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: True)
def admin_callbacks(call):
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, ":no_entry: دسترسی نداری.")
        return

    if "_" not in call.data:
        bot.answer_callback_query(call.id)
        return

    action, uid_str = call.data.split("_", 1)
    if not uid_str.isdigit():
        bot.answer_callback_query(call.id)
        return

    target = int(uid_str)

    if action == "warn":
        bot.answer_callback_query(call.id, "اخطار ارسال شد :white_check_mark:")
        bot.send_message(target, ":warning: اخطار: لطفاً قوانین بازی رو رعایت کن!", reply_markup=main_menu())

    elif action == "block":
        bot.answer_callback_query(call.id, "کاربر مسدود شد :no_entry_sign:")
        bot.send_message(target, ":no_entry_sign: شما از بات مسدود شدید.", reply_markup=main_menu())

    elif action == "reply":
        bot.answer_callback_query(call.id, "حالت جواب فعال شد ✍")
        user_state[ADMIN_ID] = f"reply_{target}"
        bot.send_message(ADMIN_ID, "پیام جوابت رو بفرست (متن/عکس/ویس/فایل):")

    elif action == "profile":
        bot.answer_callback_query(call.id)
        bot.send_message(ADMIN_ID, f":bust_in_silhouette: آیدی کاربر: {target}")

if name == "main":
    threading.Thread(target=run_web, daemon=True).start()
    print("Bot is running...")
    bot.polling(none_stop=True)


          
            InlineKeyboardButton("🚫 مسدود کردن کاربر", callback_data=f"block_{uid}"),
