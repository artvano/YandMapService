import pytest
import httpx
import fastapi


@pytest.mark.asyncio(loop_scope="session")
async def test_get_map_not_found(async_client):
    response = await async_client.get("/maps/AB/nosuchcity")
    assert response.status_code == 404

@pytest.mark.asyncio(loop_scope="session")
async def test_yandex_error_becomes_502(async_client, monkeypatch):
    async def fake_get_map_by_id(**kwargs):
        request = httpx.Request(
            "GET",
            "https://static-maps.yandex.ru/v1"
        )
        response = httpx.Response(403, request=request)
        raise httpx.HTTPStatusError(
            "upstream error",
            request=request,
            response=response
        )

    monkeypatch.setattr(
        "app.routers.maps.get_map_by_id",
        fake_get_map_by_id
    )
    response: fastapi.Response = await async_client.get("/maps/RU/Moscow")

    assert response.status_code == 502
    assert response.json()["error"] == "map_provider_error"


@pytest.mark.asyncio(loop_scope="session")
async def test_yandex_error_becomes_504(async_client, monkeypatch):
    async def fake_get_map_by_id(**kwargs):
        request = httpx.Request(
            "GET",
            "https://static-maps.yandex.ru/v1"
        )
        raise httpx.TimeoutException(
            "upstream error",
            request=request,
        )

    monkeypatch.setattr(
        "app.routers.maps.get_map_by_id",
        fake_get_map_by_id
    )

    response: fastapi.Response = await async_client.get("/maps/RU/Moscow")

    assert response.status_code == 504
    assert response.json()["error"] == "map_timeout_error"