from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from httpx import HTTPStatusError, TimeoutException, ConnectError
import logging
from fastapi import FastAPI

logger = logging.getLogger(__name__)


async def http_exc_handler(
    request: Request,
    exc: HTTPException
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "http_error",
            "message": exc.detail
        }
    )

async def inside_exc_handler(
    request: Request,
    exc: HTTPStatusError
):
    logger.error(
        "Yandex Static API returned status %d",
        exc.response.status_code
    )

    return JSONResponse(
        status_code=502,
        content={
            "error": "map_provider_error",
            "message": "Map provider returned an error"
        }
    )

async def insinde_timeout_exc_handler(
    request: Request,
    exc: TimeoutException
):
    logger.error(
        "Yandex Static API returned timeout error"
    )

    return JSONResponse(
        status_code=504,
        content={
            "error": "map_timeout_error",
            "message": "map provider returned timeout error"
        }
    )


async def connection_exc_handler(
    request: Request,
    exc: ConnectError
):
    logger.error(
        "Yandex Static API returned connect error"
    )

    return JSONResponse(
        status_code=502,
        content={
            "error": "map_connect_error",
            "message": "map provider returned connect error"
        }
    )
def register_exception_handlers(app: FastAPI):
    app.add_exception_handler(
        HTTPException,
        http_exc_handler
    )
    app.add_exception_handler(
        HTTPStatusError,
        inside_exc_handler
    )
    app.add_exception_handler(
        TimeoutException,
        insinde_timeout_exc_handler
    )
    app.add_exception_handler(
        ConnectError,
        connection_exc_handler
    )

