from fastapi import (
    FastAPI, Request, 
    Response, HTTPException,
)
from app.routers.maps import router as main_router
from app.exception_handlers import register_exception_handlers
from contextlib import asynccontextmanager
from httpx import AsyncClient
import logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncClient(timeout=10.0) as client:
        app.state.http_client = client 
        yield


app = FastAPI(lifespan=lifespan)
register_exception_handlers(app=app)
app.include_router(main_router)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.middleware("http")
async def base_log_middleware(request: Request, next_call):
    logging.info(f"Baze request: {request.method} {request.url}")
    response: Response = await next_call(request)
    logging.info(f"Baze request status code: {response.status_code}")

    return response