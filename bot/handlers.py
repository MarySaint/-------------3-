from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
import httpx
import json
from .config import API_BASE_URL
import base64

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{API_BASE_URL}/register_user/", json={
                "telegram_id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name
            })
            if response.status_code == 200:
                await update.message.reply_text(
                    f"👋 Привет, {user.first_name}!\n"
                    "Ты зарегистрирован в системе голосования.\n\n"
                    "📌 Команды:\n"
                    "/newpoll <вопрос> — создать опрос\n"
                    "/stats <id> — статистика опроса\n"
                )
            else:
                await update.message.reply_text("❌ Ошибка регистрации. Попробуй позже.")
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка подключения к серверу: {str(e)}")

async def newpoll(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❗ Используй: /newpoll <вопрос>")
        return

    question = " ".join(context.args)
    user = update.effective_user

    async with httpx.AsyncClient() as client:
        try:
            # Создаем опрос с тремя стандартными вариантами
            poll_data = {
                "question": question,
                "created_by": user.id,
                "options": [
                    {"text": "Да"},
                    {"text": "Нет"},
                    {"text": "Воздержался"}
                ]
            }

            response = await client.post(f"{API_BASE_URL}/create_poll/", json=poll_data)
            if response.status_code != 200:
                await update.message.reply_text("❌ Ошибка создания опроса.")
                return

            poll = response.json()
            poll_id = poll["id"]

            # Создаем кнопки
            keyboard = [
                [
                    InlineKeyboardButton("✅ Да", callback_data=f"vote_{poll_id}_1"),
                    InlineKeyboardButton("❌ Нет", callback_data=f"vote_{poll_id}_2"),
                    InlineKeyboardButton("➖ Воздержался", callback_data=f"vote_{poll_id}_3")
                ],
                [
                    InlineKeyboardButton("👍 Лайк", callback_data=f"like_{poll_id}"),
                    InlineKeyboardButton("👎 Дизлайк", callback_data=f"dislike_{poll_id}")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await update.message.reply_text(
                f"📊 Новое голосование #{poll_id}:\n\n<b>{question}</b>",
                reply_markup=reply_markup,
                parse_mode="HTML"
            )

        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка: {str(e)}")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❗ Используй: /stats <poll_id>")
        return

    poll_id = context.args[0]
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{API_BASE_URL}/polls/{poll_id}/stats/")
            if response.status_code != 200:
                await update.message.reply_text("❌ Опрос не найден.")
                return

            stats_data = response.json()
            message = f"📊 <b>Статистика опроса #{poll_id}</b>\n<b>{stats_data['question']}</b>\n\n"
            for opt in stats_data["options"]:
                message += f"• <b>{opt['text']}</b>: 👍{opt['likes']} 👎{opt['dislikes']}\n"

            await update.message.reply_text(message, parse_mode="HTML")

            # Отправка графика
            if "chart" in stats_data and stats_data["chart"]:
                image_data = base64.b64decode(stats_data["chart"])
                await update.message.reply_photo(photo=image_data)

        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка загрузки статистики: {str(e)}")