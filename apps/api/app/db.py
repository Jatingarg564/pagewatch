"""Async SQLAlchemy engine and the per-request session dependency.

There is deliberately no module-level engine: create_app() builds one from the
settings it is given and stores it on app.state, so tests can never pick up the
dev database by accident.
"""

from collections.abc import AsyncIterator

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine as _create_async_engine

CONNECT_TIMEOUT_SECONDS = 3


def create_engine(database_url: str) -> AsyncEngine:
    # create_async_engine does not connect yet; the first query does.
    return _create_async_engine(
        database_url,
        pool_pre_ping=True,  # drop dead pooled connections instead of failing a request
        connect_args={"timeout": CONNECT_TIMEOUT_SECONDS},  # asyncpg connect timeout
    )


def create_sessionmaker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    # expire_on_commit=False: objects stay readable after commit (no lazy reload in async).
    return async_sessionmaker(engine, expire_on_commit=False)


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    sessionmaker: async_sessionmaker[AsyncSession] = request.app.state.sessionmaker
    async with sessionmaker() as session:
        yield session
