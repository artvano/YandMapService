import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app

@pytest.mark.asyncio(loop_scope="session")
async def test_get_map_not_found():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test"
    ) as client:
        response = await client.get("/maps/AB/nosuchcity")

    assert response.status_code == 404
