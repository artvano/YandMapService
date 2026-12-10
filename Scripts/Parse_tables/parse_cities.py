from csv import DictReader
from app.db import get_session
from asyncio import run
from contextlib import aclosing
from pathlib import Path
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
from app.models.maps import City

filename = Path(__file__).resolve().with_name("cities_table.csv")

async def import_cities():
    with open(filename, encoding="utf-8-sig", newline="") as file:
        reader = DictReader(file)
        async with aclosing(get_session()) as generator:
            session = await anext(generator)
            limit = 1000

            for idx, row in enumerate(reader):
                country_id_ = await session.execute(text(
                    "select id from countries where iso2 = :iso2"
                ), {"iso2": row["iso2"]})
                country_id_ = country_id_.scalar_one()

                if not row["population"]:
                    population_ = 0
                else:
                    population_ = int(float(row["population"]))

                await session.execute(
                    insert(City)
                    .values(
                        source_id=int(row["id"]),
                        country_id=country_id_,
                        city=row["city"],
                        city_ascii=row["city_ascii"],
                        lat=float(row["lat"]),
                        lng=float(row["lng"]),
                        population=population_
                    )
                    .on_conflict_do_nothing(index_elements=[City.source_id])
                )


                if (idx + 1) % limit == 0:
                    await session.commit()
            else:
                await session.commit()

async def main():
    await import_cities()

if __name__ == "__main__":
    run(main())