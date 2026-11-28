from app.db import async_engine, get_session
from sqlalchemy import text
import pytest
from contextlib import aclosing


@pytest.mark.asyncio(loop_scope="session")
async def test_session_generate():
    async with aclosing(get_session()) as generator:
        db_session = await anext(generator)

        result = await db_session.execute(text("select 1"))

        assert result.scalar_one() == 1