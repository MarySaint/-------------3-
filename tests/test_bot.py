import pytest
from unittest.mock import AsyncMock, patch
from telegram import Update, User, Message

@pytest.mark.asyncio
async def test_start_handler():
    update = AsyncMock(spec=Update)
    update.effective_user = User(id=123, first_name="Test", is_bot=False)
    update.message = AsyncMock(spec=Message)
    update.message.reply_text = AsyncMock()

    context = AsyncMock()

    with patch('httpx.AsyncClient') as MockClient:
        instance = MockClient.return_value.__aenter__.return_value
        instance.post.return_value.status_code = 200
        instance.post.return_value.json.return_value = {
            "telegram_id": 123,
            "first_name": "Test",
            "is_admin": False
        }

        from bot.handlers import start
        await start(update, context)

        update.message.reply_text.assert_called_once()
        text = update.message.reply_text.call_args[0][0]
        assert "Ты зарегистрирован" in text