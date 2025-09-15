import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    response = await client.post("/register_user/", json={
        "telegram_id": 123456,
        "username": "testuser",
        "first_name": "Test",
        "last_name": "User"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["telegram_id"] == 123456
    assert data["username"] == "testuser"

@pytest.mark.asyncio
async def test_create_poll(client: AsyncClient):
    # Register user first
    await client.post("/register_user/", json={"telegram_id": 123456, "first_name": "Test"})

    response = await client.post("/create_poll/", json={
        "question": "Любишь ли ты Python?",
        "created_by": 123456,
        "options": [{"text": "Да"}, {"text": "Нет"}]
    })
    assert response.status_code == 200
    data = response.json()
    assert data["question"] == "Любишь ли ты Python?"
    assert len(data["options"]) == 2
    assert data["options"][0]["text"] == "Да"