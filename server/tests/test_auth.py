import pytest

@pytest.mark.anyio
async def test_signup_success(client):
    payload = {"username": "user", "password": "password123!"}
    response = await client.post("/auth/signup", json=payload)

    assert response.status_code == 201


@pytest.mark.anyio
async def test_signup_user_exists(client):
    payload = {"username": "user", "password": "password123!"}
    await client.post("/auth/signup", json=payload)
    second = await client.post("/auth/signup", json=payload)

    assert second.status_code == 409

@pytest.mark.anyio
async def test_login_success(client):
    payload = {"username": "user", "password": "password123!"}
    await client.post("/auth/signup", json=payload)
    login = await client.post("/auth/login", json=payload)

    assert login.status_code == 200


@pytest.mark.anyio
async def test_login_invalid_user_or_pass(client):
    payload = {"username": "user", "password": "password123!"}
    wrong_user = {"username": "wrong", "password": "password123!"}
    wrong_pass = {"username": "user", "password": "wrong"}
    await client.post("/auth/signup", json=payload)
    wrong_user = await client.post("/auth/login", json=wrong_user)
    wrong_pass = await client.post("/auth/login", json=wrong_pass)

    assert wrong_user.status_code == 401
    assert wrong_pass.status_code == 401


@pytest.mark.anyio
async def test_logout(client):
    pass

@pytest.mark.anyio
async def test_me(client):
    pass