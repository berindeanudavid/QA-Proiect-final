from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import httpx
import pytest
import pytest_asyncio
from jsonschema import Draft202012Validator, FormatChecker
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def db_session(tmp_path: Path) -> Iterator[Session]:
    database_url = f"sqlite:///{tmp_path / 'test_users.db'}"
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def override_db(db_session: Session) -> Iterator[None]:
    def _get_test_db() -> Iterator[Session]:
        yield db_session

    app.dependency_overrides[get_db] = _get_test_db
    try:
        yield
    finally:
        app.dependency_overrides.clear()


@pytest_asyncio.fixture()
async def client(override_db: None) -> AsyncIterator[httpx.AsyncClient]:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as async_client:
        yield async_client


@pytest.fixture(scope="session")
def user_response_validator() -> Draft202012Validator:
    schema_path = Path(__file__).resolve().parents[1] / "schemas" / "user_response_schema.json"
    schema = schema_path.read_text(encoding="utf-8")
    import json

    return Draft202012Validator(json.loads(schema), format_checker=FormatChecker())


def assert_json_response(response: httpx.Response, expected_status: int) -> None:
    assert response.status_code == expected_status
    assert response.headers["content-type"].startswith("application/json")


def assert_user_body(
    body: dict,
    *,
    expected_name: str,
    expected_email: str,
    user_response_validator: Draft202012Validator,
) -> None:
    user_response_validator.validate(body)
    assert set(body) == {"id", "name", "email"}
    assert body["id"] is not None
    assert isinstance(body["id"], int)
    assert body["name"] is not None
    assert isinstance(body["name"], str)
    assert body["name"] == expected_name
    assert body["email"] is not None
    assert isinstance(body["email"], str)
    assert body["email"] == expected_email


async def create_user(
    client: httpx.AsyncClient,
    *,
    name: str = "Ada Lovelace",
    email: str = "ada@example.com",
) -> dict:
    response = await client.post("/users", json={"name": name, "email": email})
    assert_json_response(response, 201)
    return response.json()
