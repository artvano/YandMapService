from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.maps import City, Country
from httpx import AsyncClient
from app.core.config import settings
from fastapi import Response, HTTPException
from sqlalchemy import func 
import logging
from app.cache.lfu_cache import LFUCache

async def get_map_by_id(
        city_name: str,
        country_iso2: str,
        width: int,
        height: int,
        session: AsyncSession,
        http_client: AsyncClient,
        cache: LFUCache
) -> Response:
    
    content = cache.get(
        iso2=country_iso2,
        city=city_name,
        width=width,
        height=height
    )

    if content is not None:
        return Response(
            content=content,
            media_type="image/png"
        )

    query = await session.execute(
        select(City)
        .join(Country, City.country_id == Country.id)
        .where(
            func.lower(City.city) == city_name.strip().lower(),
            Country.iso2 == country_iso2.upper())
    )

    city = query.scalar_one_or_none()

    if not city:
        raise HTTPException(
            status_code=404,
            detail="City not found"
        )
    
    params = {
        "ll": f"{city.lng},{city.lat}",
        "z": 13,
        "size": f"{width},{height}",
        "pt": f"{city.lng},{city.lat},pm2rdm",
        "lang": "ru_RU",
        "apikey": settings.yandex_api_key,
    }

    response = await http_client.get(
        "https://static-maps.yandex.ru/v1",
        params=params
    )
    logging.info(f"Yandex Static API request status code: {response.status_code}")
        
    response.raise_for_status()

    cache.put(
        iso2=country_iso2,
        city=city_name,
        width=width,
        height=height,
        content=response.content
    )

    return Response(
        content=response.content,
        media_type="image/png"
    )