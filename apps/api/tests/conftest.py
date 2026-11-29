"""Shared fixtures.

Safety rule (CLAUDE.md): tests only ever talk to TEST_DATABASE_URL. The app under
test is built with DATABASE_URL replaced by TEST_DATABASE_URL, and the session
aborts if the two point at the same database.
"""

from collections.abc import AsyncIterator

import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy.engine import make_url

from app.config import Settings
from app.main import create_app


def make_test_settings() -> Settings:
    settings = Settings()
    if not settings.TEST_DATABASE_URL:
        pytest.exit("TEST_DATABASE_URL is not set; refusing to run tests.", returncode=2)
    test_db = make_url(settings.TEST_DATABASE_URL).database
    dev_db = make_url(settings.DATABASE_URL).database
    if test_db == dev_db:
        pytest.exit("TEST_DATABASE_URL points at the dev database; refusing.", returncode=2)
    return settings.model_copy(update={"DATABASE_URL": settings.TEST_DATABASE_URL, "ENV": "test"})


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    return make_test_settings()


async def _client_for(app: FastAPI) -> AsyncIterator[httpx.AsyncClient]:
    # ASGITransport does not run the lifespan, so dispose the engine ourselves.
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    await app.state.engine.dispose()


@pytest.fixture
async def client(test_settings: Settings) -> AsyncIterator[httpx.AsyncClient]:
    async for c in _client_for(create_app(test_settings)):
        yield c


@pytest.fixture
async def unreachable_db_client(test_settings: Settings) -> AsyncIterator[httpx.AsyncClient]:
    """App whose database is a closed local port: a real "connection refused".

    Nothing listens on 127.0.0.1:1, so asyncpg fails immediately. No real
    credentials and no real database are involved.
    """
    settings = test_settings.model_copy(
        update={"DATABASE_URL": "postgresql+asyncpg://nobody:nopass@127.0.0.1:1/unreachable"}
    )
    async for c in _client_for(create_app(settings)):
        yield c
