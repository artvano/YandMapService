from csv import DictReader
from pathlib import Path
from app.db import get_session
from contextlib import aclosing
from app.models.maps import Country
from asyncio import (create_task, run)
from sqlalchemy import(text)

filename = Path(__file__).resolve().with_name("cities_table.csv")


async def import_countries():
    with open(filename) as file:
        reader = DictReader(file)

        async with aclosing(get_session()) as generator:
            session = await anext(generator)
            result = await session.execute(text("select 1"))

            print(result.scalar_one())
    
async def main():            
    await create_task(import_countries())


run(main())