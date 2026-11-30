"""Error handlers produce the standard error body (design doc §9.1).

The 422 and 500 tests need routes that do not exist in the real app, so they use
their own app instance with test-only routes added. The shared app is untouched.
"""

from collections.abc import AsyncIterator

import httpx
import pytest
from pydantic import BaseModel

from app.config import Settings
from app.main import create_app


class _Probe(BaseModel):
    n: int


@pytest.fixture
async def probe_client(test_settings: Settings) -> AsyncIterator[httpx.AsyncClient]:
    app = create_app(test_settings)

    @app.post("/_test/validate")
    async def _validate(probe: _Probe) -> dict[str, int]:
        return {"n": probe.n}

    @app.get("/_test/boom")
    async def _boom() -> None:
        raise RuntimeError("internal-secret-detail")

    # Starlette re-raises unhandled exceptions after sending the 500 response;
    # raise_app_exceptions=False lets the test inspect that response instead.
    transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    await app.state.engine.dispose()


async def test_wrong_method_uses_error_format(client: httpx.AsyncClient) -> None:
    response = await client.post("/api/v1/healthz")
    assert response.status_code == 405
    assert response.json() == {
        "error": {"code": "METHOD_NOT_ALLOWED", "message": "Method Not Allowed", "details": {}}
    }


async def test_validation_error_does_not_echo_input(probe_client: httpx.AsyncClient) -> None:
    response = await probe_client.post("/_test/validate", json={"n": "secret-value"})
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert error["message"] == "Request validation failed."
    assert error["details"]["errors"]
    assert all("input" not in err for err in error["details"]["errors"])
    assert "secret-value" not in response.text


async def test_unexpected_error_returns_generic_500(probe_client: httpx.AsyncClient) -> None:
    response = await probe_client.get("/_test/boom")
    assert response.status_code == 500
    assert response.json() == {
        "error": {"code": "INTERNAL_ERROR", "message": "Something went wrong.", "details": {}}
    }
    assert "internal-secret-detail" not in response.text
