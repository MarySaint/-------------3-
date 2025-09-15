from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from . import schemas, services
from .database import get_db
from .integrations.sheets_client import export_poll_to_sheet
from typing import List

app = FastAPI(
    title="Interactive Voting API",
    description="API для Telegram-бота интерактивного голосования",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

@app.post("/register_user/", response_model=schemas.User, tags=["Users"])
async def register_user(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    db_user = await services.UserService.get_user_by_telegram_id(db, user.telegram_id)
    if db_user:
        return db_user
    return await services.UserService.create_user(db, user)

@app.post("/create_poll/", response_model=schemas.Poll, tags=["Polls"])
async def create_poll(poll: schemas.PollCreate, db: AsyncSession = Depends(get_db)):
    return await services.PollService.create_poll(db, poll)

@app.post("/close_poll/{poll_id}", tags=["Polls"])
async def close_poll(poll_id: int, db: AsyncSession = Depends(get_db)):
    poll = await services.PollService.close_poll(db, poll_id)
    if not poll:
        raise HTTPException(status_code=404, detail="Poll not found")

    # Экспорт в Google Sheets
    stats = await services.PollService.get_poll_stats(db, poll_id)
    if stats:
        await export_poll_to_sheet(poll_id, stats)

    return {"message": f"Poll {poll_id} closed and exported to Google Sheets"}

@app.post("/vote/", tags=["Votes"])
async def vote(user_id: int, poll_id: int, option_id: int, db: AsyncSession = Depends(get_db)):
    # Проверяем, существует ли опция
    option = await db.get(models.PollOption, option_id)
    if not option:
        raise HTTPException(status_code=404, detail="Option not found")

    # Проверяем, активен ли опрос
    poll = await db.get(models.Poll, poll_id)
    if not poll or not poll.is_active:
        raise HTTPException(status_code=400, detail="Poll is closed or not found")

    # Проверяем, голосовал ли пользователь уже (по желанию — можно разрешить переголосование)
    result = await db.execute(
        select(models.Vote).where(
            models.Vote.user_id == user_id,
            models.Vote.poll_id == poll_id
        )
    )
    existing_vote = result.scalars().first()

    if existing_vote:
        # Обновляем голос (опционально)
        existing_vote.option_id = option_id
        await db.commit()
        return {"message": "Vote updated"}
    else:
        # Создаем новый голос
        new_vote = models.Vote(user_id=user_id, poll_id=poll_id, option_id=option_id)
        db.add(new_vote)
        await db.commit()

    return {"message": "Vote recorded"}

@app.post("/react/", tags=["Reactions"])
async def react(poll_id: int, user_id: int, action: str, db: AsyncSession = Depends(get_db)):
    # Получаем опрос
    poll = await db.get(models.Poll, poll_id)
    if not poll:
        raise HTTPException(status_code=404, detail="Poll not found")

    # Находим первую опцию опроса для реакции (можно расширить на конкретные опции)
    result = await db.execute(select(models.PollOption).where(models.PollOption.poll_id == poll_id).limit(1))
    option = result.scalars().first()
    if not option:
        raise HTTPException(status_code=404, detail="No options found")

    if action == "like":
        option.likes += 1
    elif action == "dislike":
        option.dislikes += 1
    else:
        raise HTTPException(status_code=400, detail="Invalid action. Use 'like' or 'dislike'")

    await db.commit()
    return {"message": f"{action.capitalize()} recorded"}

@app.get("/polls/{poll_id}/stats/", response_model=schemas.PollStats, tags=["Polls"])
async def get_poll_stats(poll_id: int, db: AsyncSession = Depends(get_db)):
    stats = await services.PollService.get_poll_stats(db, poll_id)
    if not stats:
        raise HTTPException(status_code=404, detail="Poll not found")
    return stats

@app.get("/user/{telegram_id}/", response_model=schemas.User, tags=["Users"])
async def get_user(telegram_id: int, db: AsyncSession = Depends(get_db)):
    user = await services.UserService.get_user_by_telegram_id(db, telegram_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/polls/history/", response_model=List[schemas.Poll], tags=["Polls"])
async def get_polls_history(db: AsyncSession = Depends(get_db)):
    polls = await services.PollService.get_all_polls(db)
    return polls