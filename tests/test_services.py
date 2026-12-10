import pytest
import httpx
import fastapi
from app.main import app


@pytest.mark.asyncio(loop_scope="session")
async def test_get_map_not_found(async_client):
    response = await async_client.get("/maps/AB/nosuchcity")
    assert response.status_code == 404

@pytest.mark.asyncio(loop_scope="session")
async def test_get_map_register(async_client, clean_cache, monkeypatch):
    async def fake_get(*args, **kwargs):
        request = httpx.Request(
            "GET", 
            "https://static-maps.yandex.ru/v1"
        )
        return httpx.Response(
            content=b"fake image",
            status_code=200,
            request=request
        )

    monkeypatch.setattr(app.state.http_client, "get", fake_get)
    response: httpx.Response = await async_client.get("/maps/ru/moscow")

    assert response.status_code == 200
    assert response.content == b"fake image"

@pytest.mark.asyncio(loop_scope="session")
async def test_app_lfu_cache(async_client, clean_cache, monkeypatch):
    count_of_calls = 0
    async def fake_get(*args, **kwargs):
        request = httpx.Request(
            "GET", 
            "https://static-maps.yandex.ru/v1"
        )
        nonlocal count_of_calls
        count_of_calls += 1
        
        return httpx.Response(
            content=b"fake image",
            status_code=200,
            request=request
        )
    
    monkeypatch.setattr(app.state.http_client, "get", fake_get)
    for i in range(10):
        response: httpx.Response = await async_client.get("/maps/ru/moscow")
        assert response.status_code == 200

    assert count_of_calls == 1

@pytest.mark.asyncio(loop_scope="session")
async def test_yandex_status_error(async_client, monkeypatch):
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
async def test_yandex_timeout_error(async_client, monkeypatch):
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


@pytest.mark.asyncio(loop_scope="session")
async def test_yandex_connect_error(async_client, monkeypatch):
    async def fake_get_map_by_id(**kwargs):
        request = httpx.Request(
            "GET",
            "https://static-maps.yandex.ru/v1"
        )

        raise httpx.ConnectError(
            "upstream error",
            request=request
            )
        
    monkeypatch.setattr(
        "app.routers.maps.get_map_by_id",
        fake_get_map_by_id
    )

    response: fastapi.Response = await async_client.get("/maps/RU/Moscow")

    assert response.status_code == 502
    assert response.json()["error"] == "map_connect_error"