from fastapi import(
    APIRouter,
    Depends,
    Response
)
from sqlalchemy.ext.asyncio import (
    AsyncSession
)
from app.db import get_session
from app.services.maps import get_map_by_id

router = APIRouter(prefix="/maps")


@router.get("/{country_iso2}/{city_name}")
async def get_result(
    city_name: str,
    country_iso2: str,
    width: int = 450,
    height: int = 450,
    session: AsyncSession = Depends(get_session)
) -> Response:
    
    return await get_map_by_id(
        city_name=city_name, 
        country_iso2=country_iso2, 
        width=width, 
        height=height, 
        session=session
    )