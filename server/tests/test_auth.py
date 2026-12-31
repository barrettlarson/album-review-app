import pytest
from datetime import datetime, timedelta, timezone
from sqlalchemy import update
from app.models import UserSession

pytestmark = pytest.mark.anyio

async def test_signup_success(client, payload):
    response = await client.post("/auth/signup", json=payload)

    assert response.status_code == 201


async def test_signup_user_exists(client, payload):
    await client.post("/auth/signup", json=payload)
    second = await client.post("/auth/signup", json=payload)

    assert second.status_code == 409

async def test_login_success(client, payload):
    await client.post("/auth/signup", json=payload)
    login = await client.post("/auth/login", json=payload)

    assert login.status_code == 200


async def test_login_invalid_user_or_pass(client, payload):
    wrong_user = {"username": "wrong", "password": "password123!"}
    wrong_pass = {"username": "user", "password": "wrong"}
    await client.post("/auth/signup", json=payload)
    wrong_user = await client.post("/auth/login", json=wrong_user)
    wrong_pass = await client.post("/auth/login", json=wrong_pass)

    assert wrong_user.status_code == 401
    assert wrong_pass.status_code == 401


async def test_logout_ends_session(logged_in_client, payload):
    token = logged_in_client.cookies["session"]
    logout = await logged_in_client.post("/auth/logout", json=payload)
    assert logout.status_code == 200

    me = await logged_in_client.get("/auth/me", headers={"Cookie": f"session={token}"})
    assert me.status_code == 401

async def test_me(client, payload):
    await client.post("/auth/signup", json=payload)
    await client.post("/auth/login", json=payload)
    me = await client.get("/auth/me")

    assert me.status_code == 200
    data = me.json()
    assert data["username"] == "user"

async def test_me_expired_session(logged_in_client, db_session):
    await db_session.execute(
        update(UserSession).values(
            expires_at=datetime.now(timezone.utc) - timedelta(minutes=1)
        )
    )
    await db_session.commit()

    me = await logged_in_client.get("/auth/me")
    assert me.status_code == 401
