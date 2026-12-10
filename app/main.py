from fastapi import (
    FastAPI, Request, 
    Response,
)
from app.routers.maps import router as main_router
from app.exception_handlers import register_exception_handlers
from app.cache.lfu_cache import LFUCache
from app.db import async_engine
from contextlib import asynccontextmanager
from httpx import AsyncClient
import logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.cache = LFUCache(capacity=20)

    try:
        async with AsyncClient(timeout=10.0) as client:
            app.state.http_client = client 
            yield
    finally:
        await async_engine.dispose()

app = FastAPI(lifespan=lifespan)
register_exception_handlers(app=app)
app.include_router(main_router)
logging.basicConfig(level=logging.INFO)

@app.middleware("http")
async def base_log_middleware(request: Request, next_call):
    logging.info(f"Baze request: {request.method} {request.url}")
    response: Response = await next_call(request)
    logging.info(f"Baze request status code: {response.status_code}")

    return response