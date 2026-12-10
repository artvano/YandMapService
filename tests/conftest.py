from httpx import ASGITransport, AsyncClient
from asgi_lifespan import LifespanManager
from app.main import app
import pytest_asyncio


@pytest_asyncio.fixture(loop_scope="session")
async def app_with_lifespan():
    async with LifespanManager(app) as manager:
        yield manager.app


@pytest_asyncio.fixture(loop_scope="session")
async def async_client(app_with_lifespan):
    transport = ASGITransport(app=app_with_lifespan)
    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:
        yield client

@pytest_asyncio.fixture(loop_scope="session")
async def clean_cache(app_with_lifespan):
    cache = app.state.cache
    cache.clear()
    yield
    cache.clear()