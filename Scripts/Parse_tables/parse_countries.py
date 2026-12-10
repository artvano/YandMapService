from csv import DictReader
from pathlib import Path
from app.db import get_session
from contextlib import aclosing
from app.models.maps import Country
from asyncio import run
from sqlalchemy.dialects.postgresql import insert

filename = Path(__file__).resolve().with_name("cities_table.csv")


async def import_countries():
    with open(filename, encoding="utf-8-sig", newline="") as file:
        reader = DictReader(file)

        async with aclosing(get_session()) as generator:
            session = await anext(generator)
            limit = 1000

            for idx, row in enumerate(reader):
                await session.execute(
                    insert(Country)
                    .values(country=row["country"], iso2=row["iso2"])
                    .on_conflict_do_nothing(index_elements=[Country.iso2])
                )
                
                if (idx + 1) % limit == 0:
                    await session.commit()

            else:
                await session.commit()
                
    
async def main():             
    await import_countries()


if __name__ == "__main__":
    run(main())