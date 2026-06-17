import httpx
import pytest
from jsonschema import Draft202012Validator

from tests.conftest import assert_json_response, assert_user_body


pytestmark = pytest.mark.asyncio


async def test_full_user_crud_flow(
    client: httpx.AsyncClient,
    user_response_validator: Draft202012Validator,
) -> None:
    create_response = await client.post(
        "/users",
        json={"name": "Katherine Johnson", "email": "katherine@example.com"},
    )
    assert_json_response(create_response, 201)
    created_body = create_response.json()
    assert_user_body(
        created_body,
        expected_name="Katherine Johnson",
        expected_email="katherine@example.com",
        user_response_validator=user_response_validator,
    )
    user_id = created_body["id"]
    assert user_id is not None

    get_response = await client.get(f"/users/{user_id}")
    assert_json_response(get_response, 200)
    assert get_response.json()["id"] == user_id
    assert_user_body(
        get_response.json(),
        expected_name="Katherine Johnson",
        expected_email="katherine@example.com",
        user_response_validator=user_response_validator,
    )

    update_response = await client.put(
        f"/users/{user_id}",
        json={"name": "Katherine G. Johnson", "email": "kgj@example.com"},
    )
    assert_json_response(update_response, 200)
    assert update_response.json()["id"] == user_id
    assert_user_body(
        update_response.json(),
        expected_name="Katherine G. Johnson",
        expected_email="kgj@example.com",
        user_response_validator=user_response_validator,
    )

    verify_response = await client.get(f"/users/{user_id}")
    assert_json_response(verify_response, 200)
    assert verify_response.json()["id"] == user_id
    assert_user_body(
        verify_response.json(),
        expected_name="Katherine G. Johnson",
        expected_email="kgj@example.com",
        user_response_validator=user_response_validator,
    )

    delete_response = await client.delete(f"/users/{user_id}")
    assert delete_response.status_code == 204
    assert delete_response.content == b""

    missing_response = await client.get(f"/users/{user_id}")
    assert_json_response(missing_response, 404)
    assert missing_response.json() == {"detail": "User not found"}
