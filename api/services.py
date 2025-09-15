from sqlalchemy.future import select
from sqlalchemy import update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from . import models
from .schemas import PollCreate, UserCreate
from datetime import datetime
import base64
import matplotlib.pyplot as plt
import io
from typing import List, Optional

class PollService:
    @staticmethod
    async def create_poll(db: AsyncSession, poll: PollCreate):
        db_poll = models.Poll(
            question=poll.question,
            created_by=poll.created_by,
            expires_at=poll.expires_at,
            is_geo=poll.is_geo,
            latitude=poll.latitude,
            longitude=poll.longitude,
            radius_km=poll.radius_km
        )
        db.add(db_poll)
        await db.commit()
        await db.refresh(db_poll)

        for opt in poll.options:
            db_option = models.PollOption(text=opt.text, poll_id=db_poll.id)
            db.add(db_option)

        await db.commit()
        await db.refresh(db_poll)
        return db_poll

    @staticmethod
    async def close_poll(db: AsyncSession, poll_id: int):
        stmt = update(models.Poll).where(models.Poll.id == poll_id).values(is_active=False)
        result = await db.execute(stmt)
        await db.commit()
        if result.rowcount == 0:
            return None
        return await db.get(models.Poll, poll_id)

    @staticmethod
    async def get_poll_stats(db: AsyncSession, poll_id: int):
        poll = await db.get(models.Poll, poll_id)
        if not poll:
            return None

        result = await db.execute(select(models.PollOption).where(models.PollOption.poll_id == poll_id))
        options = result.scalars().all()

        options_data = [
            {
                "id": opt.id,
                "text": opt.text,
                "likes": opt.likes,
                "dislikes": opt.dislikes
            }
            for opt in options
        ]

        stats = {
            "id": poll.id,
            "question": poll.question,
            "is_active": poll.is_active,
            "created_at": poll.created_at,
            "options": options_data
        }

        # Generate chart
        labels = [opt["text"] for opt in options_data]
        likes = [opt["likes"] for opt in options_data]
        dislikes = [opt["dislikes"] for opt in options_data]

        fig, ax = plt.subplots(figsize=(10, 6))
        x = range(len(labels))
        ax.bar([i - 0.2 for i in x], likes, width=0.4, label='👍 Likes', color='green')
        ax.bar([i + 0.2 for i in x], dislikes, width=0.4, label='👎 Dislikes', color='red')
        ax.set_xlabel('Options')
        ax.set_ylabel('Votes')
        ax.set_title(f'Stats for: {poll.question}')
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=45, ha='right')
        ax.legend()
        plt.tight_layout()

        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        image_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close()

        stats["chart"] = image_base64
        return stats

    @staticmethod
    async def get_all_polls(db: AsyncSession):
        result = await db.execute(select(models.Poll).order_by(models.Poll.created_at.desc()))
        return result.scalars().all()

class UserService:
    @staticmethod
    async def create_user(db: AsyncSession, user: UserCreate):
        db_user = models.User(**user.dict())
        db.add(db_user)
        await db.commit()
        await db.refresh(db_user)
        return db_user

    @staticmethod
    async def get_user_by_telegram_id(db: AsyncSession, telegram_id: int):
        result = await db.execute(select(models.User).where(models.User.telegram_id == telegram_id))
        return result.scalars().first()