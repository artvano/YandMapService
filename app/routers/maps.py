from fastapi import(
    APIRouter,
    Depends,
    Response, Request,
    Query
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
    request: Request,
    width: int = Query(default=450, ge=100, le=650),
    height: int = Query(default=450, ge=100, le=450),
    session: AsyncSession = Depends(get_session),
) -> Response:
    
    return await get_map_by_id(
        city_name=city_name, 
        country_iso2=country_iso2, 
        width=width, 
        height=height, 
        session=session,
        http_client=request.app.state.http_client,
        cache=request.app.state.cache
    )