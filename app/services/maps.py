from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.maps import City, Country
from httpx import AsyncClient
from app.core.config import settings
from fastapi import Response

async def get_map_by_id(
        city_name: str,
        country_iso2: str,
        width: int,
        height: int,
        session: AsyncSession,
) -> Response:

    query = await session.execute(
        select(City)
        .join(Country, City.country_id == Country.id)
        .where(
            City.city == city_name,
            Country.iso2 == country_iso2.upper())
    )

    city = query.scalar_one_or_none()

    params = {
        "ll": f"{city.lng},{city.lat}",
        "z": 13,
        "size": f"{width},{height}",
        "pt": f"{city.lng},{city.lat},pm2rdm",
        "lang": "ru_RU",
        "apikey": settings.yandex_api_key,
    }

    async with AsyncClient(timeout=10.0) as client:
        response = await client.get(
            "https://static-maps.yandex.ru/v1",
            params=params
        )
        print("Yandex status:", response.status_code)
        print("Yandex content-type:", response.headers.get("content-type"))
        print("Yandex body:", response.text[:1000] if response.is_error else "image received")
        response.raise_for_status()

    return Response(
        content=response.content,
        media_type="image/png"
    )