import sqlite3
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, CallbackContext
import os

TOKEN = os.environ.get("TOKEN")  # Телеграм-токен из переменной окружения

def start(update: Update, context: CallbackContext):
    update.message.reply_text("Привет! Запишитесь на онлайн-консультацию. Выберите дату:")

    conn = sqlite3.connect('slots.db')
    c = conn.cursor()
    c.execute("SELECT DISTINCT date FROM slots WHERE available=1 ORDER BY date")
    dates = c.fetchall()
    conn.close()

    keyboard = [[InlineKeyboardButton(date[0], callback_data=f"date_{date[0]}")] for date in dates]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text("Выберите дату:", reply_markup=reply_markup)

def button(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()
    data = query.data

    conn = sqlite3.connect('slots.db')
    c = conn.cursor()

    if data.startswith("date_"):
        date = data.split("_")[1]
        c.execute("SELECT id, time FROM slots WHERE date=? AND available=1 ORDER BY time", (date,))
        slots = c.fetchall()
        keyboard = [[InlineKeyboardButton(slot[1], callback_data=f"slot_{slot[0]}")] for slot in slots]
        reply_markup = InlineKeyboardMarkup(keyboard)
        query.edit_message_text(f"Доступные слоты на {date}:", reply_markup=reply_markup)

    elif data.startswith("slot_"):
        slot_id = int(data.split("_")[1])
        c.execute("SELECT date, time, available FROM slots WHERE id=?", (slot_id,))
        slot = c.fetchone()
        if slot[2] == 0:
            query.edit_message_text("Этот слот уже занят, выберите другой.")
            conn.close()
            return

        # Бронируем слот
        c.execute(
            "UPDATE slots SET available=0, client_name=?, client_chat_id=? WHERE id=?",
            (query.from_user.full_name, query.from_user.id, slot_id)
        )
        conn.commit()
        query.edit_message_text(f"Вы успешно записаны на {slot[0]} в {slot[1]}.\nДо встречи!")

    conn.close()

def main():
    updater = Updater(TOKEN)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CallbackQueryHandler(button))
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
