import httpx
import pytest

from tests.conftest import assert_json_response, create_user


pytestmark = pytest.mark.asyncio


async def test_create_user_without_name(client: httpx.AsyncClient) -> None:
    response = await client.post("/users", json={"email": "missing-name@example.com"})

    assert_json_response(response, 422)
    body = response.json()
    assert body["detail"][0]["loc"] == ["body", "name"]
    assert "Field required" in body["detail"][0]["msg"]


async def test_create_user_with_invalid_email(client: httpx.AsyncClient) -> None:
    response = await client.post("/users", json={"name": "Ada Lovelace", "email": "not-email"})

    assert_json_response(response, 422)
    body = response.json()
    assert body["detail"][0]["loc"] == ["body", "email"]
    assert "valid email address" in body["detail"][0]["msg"]


async def test_create_user_with_duplicate_email(client: httpx.AsyncClient) -> None:
    await create_user(client, name="Ada Lovelace", email="ada@example.com")

    response = await client.post(
        "/users",
        json={"name": "Another Ada", "email": "ada@example.com"},
    )

    assert_json_response(response, 409)
    assert response.json() == {"detail": "Email already exists"}


async def test_get_nonexistent_user(client: httpx.AsyncClient) -> None:
    response = await client.get("/users/999")

    assert_json_response(response, 404)
    assert response.json() == {"detail": "User not found"}


async def test_update_nonexistent_user(client: httpx.AsyncClient) -> None:
    response = await client.put(
        "/users/999",
        json={"name": "Missing User", "email": "missing@example.com"},
    )

    assert_json_response(response, 404)
    assert response.json() == {"detail": "User not found"}


async def test_delete_nonexistent_user(client: httpx.AsyncClient) -> None:
    response = await client.delete("/users/999")

    assert_json_response(response, 404)
    assert response.json() == {"detail": "User not found"}
