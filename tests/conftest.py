from httpx import ASGITransport, AsyncClient
from asgi_lifespan import LifespanManager
from app.main import app
import pytest_asyncio

@pytest_asyncio.fixture(loop_scope="session")
async def async_client():
    async with LifespanManager(app) as manager:
        transport = ASGITransport(app=manager.app)

        async with AsyncClient(
            transport=transport,
            base_url="http://test"
        ) as client:
            yield client