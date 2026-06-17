import httpx
import pytest
from jsonschema import Draft202012Validator

from tests.conftest import assert_json_response, assert_user_body, create_user


pytestmark = pytest.mark.asyncio


async def test_create_user(
    client: httpx.AsyncClient,
    user_response_validator: Draft202012Validator,
) -> None:
    response = await client.post(
        "/users",
        json={"name": "Ada Lovelace", "email": "ada@example.com"},
    )

    assert_json_response(response, 201)
    assert_user_body(
        response.json(),
        expected_name="Ada Lovelace",
        expected_email="ada@example.com",
        user_response_validator=user_response_validator,
    )


async def test_get_user_by_id(
    client: httpx.AsyncClient,
    user_response_validator: Draft202012Validator,
) -> None:
    created_user = await create_user(client, name="Grace Hopper", email="grace@example.com")

    response = await client.get(f"/users/{created_user['id']}")

    assert_json_response(response, 200)
    body = response.json()
    assert body["id"] == created_user["id"]
    assert_user_body(
        body,
        expected_name="Grace Hopper",
        expected_email="grace@example.com",
        user_response_validator=user_response_validator,
    )


async def test_update_user(
    client: httpx.AsyncClient,
    user_response_validator: Draft202012Validator,
) -> None:
    created_user = await create_user(client)

    response = await client.put(
        f"/users/{created_user['id']}",
        json={"name": "Ada Byron", "email": "ada.byron@example.com"},
    )

    assert_json_response(response, 200)
    body = response.json()
    assert body["id"] == created_user["id"]
    assert_user_body(
        body,
        expected_name="Ada Byron",
        expected_email="ada.byron@example.com",
        user_response_validator=user_response_validator,
    )


async def test_delete_user(client: httpx.AsyncClient) -> None:
    created_user = await create_user(client)

    response = await client.delete(f"/users/{created_user['id']}")

    assert response.status_code == 204
    assert response.content == b""
