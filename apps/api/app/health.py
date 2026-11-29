"""Liveness (/healthz) and readiness (/readyz) probes."""

import asyncio
import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.errors import AppError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["health"])

DB_CHECK_TIMEOUT_SECONDS = 3


async def check_database(session: AsyncSession) -> None:
    """Raise AppError(503) unless `SELECT 1` succeeds within the timeout."""
    try:
        async with asyncio.timeout(DB_CHECK_TIMEOUT_SECONDS):
            await session.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError, TimeoutError) as exc:
        # Log only the exception type: its message can contain host and user names.
        logger.warning("Database readiness check failed: %s", type(exc).__name__)
        raise AppError(
            "DATABASE_UNAVAILABLE", "The database is not reachable.", status_code=503
        ) from exc


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    """The process is up. Does not touch the database."""
    return {"status": "ok"}


@router.get("/readyz")
async def readyz(session: Annotated[AsyncSession, Depends(get_session)]) -> dict[str, str]:
    """The API can serve requests: the database answers."""
    # TODO(worker phase): also require a worker heartbeat younger than 2 min (§9.2, §12).
    await check_database(session)
    return {"status": "ok"}
