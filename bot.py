from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)
import os
from dotenv import load_dotenv
import json
from pathlib import Path

# Загружаем .env
load_dotenv()
TOKEN = os.getenv('BOT_TOKEN')

if not TOKEN:
    raise ValueError("BOT_TOKEN не найден в .env! Добавь BOT_TOKEN=твой_токен")

# Загрузка вопросов и ответов из JSON файла
QUESTIONS_PATH = Path(__file__).parent / "questions.json"
with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
    QUESTIONS = json.load(f)

def build_questions_keyboard() -> InlineKeyboardMarkup:
    keyboard = []
    for key, qa in QUESTIONS.items():
        keyboard.append([InlineKeyboardButton(qa["text"], callback_data=key)])
    return InlineKeyboardMarkup(keyboard)

def build_back_keyboard() -> InlineKeyboardMarkup:
    keyboard = [[InlineKeyboardButton("⬅️ Назад к вопросам", callback_data="back_to_menu")]]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Выберите вопрос:",
        reply_markup=build_questions_keyboard()
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "back_to_menu":
        await query.edit_message_text(
            text="Выберите вопрос:",
            reply_markup=build_questions_keyboard()
        )
        return

    qa = QUESTIONS.get(data)
    if qa:
        await query.edit_message_text(
            text=qa["answer"],
            reply_markup=build_back_keyboard()
        )
    else:
        await query.edit_message_text("Неизвестный вопрос.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Напишите /start, чтобы увидеть список вопросов.")

def main() -> None:
    app = Application.builder().token(TOKEN).build()  # TOKEN из env

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("Бот запущен")
    app.run_polling()

if __name__ == "__main__":
    main()
