from telegram import Update
from telegram.ext import ContextTypes
import httpx
from .config import API_BASE_URL

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    user_id = update.effective_user.id

    try:
        if data.startswith("vote_"):
            parts = data.split("_")
            if len(parts) != 4:
                await query.edit_message_text("❌ Некорректные данные голосования.")
                return

            _, poll_id, option_id = parts[0], parts[1], parts[2]

            async with httpx.AsyncClient() as client:
                vote_response = await client.post(f"{API_BASE_URL}/vote/", json={
                    "user_id": user_id,
                    "poll_id": int(poll_id),
                    "option_id": int(option_id)
                })

                if vote_response.status_code == 200:
                    await query.edit_message_text(text=f"✅ Ты проголосовал!")
                else:
                    await query.edit_message_text(text="❌ Ошибка голосования.")

        elif data.startswith("like_") or data.startswith("dislike_"):
            action, poll_id = data.split("_")[0], data.split("_")[1]

            async with httpx.AsyncClient() as client:
                react_response = await client.post(f"{API_BASE_URL}/react/", json={
                    "poll_id": int(poll_id),
                    "user_id": user_id,
                    "action": action
                })

                if react_response.status_code == 200:
                    emoji = "👍" if action == "like" else "👎"
                    await query.answer(f"{emoji} Реакция учтена!", show_alert=True)
                else:
                    await query.answer("❌ Ошибка реакции", show_alert=True)

    except Exception as e:
        await query.answer(f"❌ Ошибка: {str(e)}", show_alert=True)
        await query.edit_message_text("Произошла ошибка при обработке.")