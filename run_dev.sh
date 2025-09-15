#!/bin/bash
echo "🚀 Запуск API..."
uvicorn api.main:app --reload --port 8000 &
API_PID=$!

echo "🤖 Запуск Telegram-бота..."
python -m bot.bot &
BOT_PID=$!

trap "kill $API_PID $BOT_PID" SIGINT SIGTERM
wait