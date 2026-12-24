import asyncio
import subprocess
import sys

from sqlalchemy import select, func

from app.db import async_session_maker
from app.models.maps import Country, City

async def check_database() -> bool:
    async with async_session_maker() as session:
        countries_count = await session.scalar(
            select(func.count()).select_from(Country)
        )

        cities_count = await session.scalar(
            select(func.count()).select_from(City)
        )

        return countries_count > 0 and cities_count > 0


async def main():
    if await check_database():
        print("Database already seeded. Skipping.")
        return

    print("Starting database seeding...")

    subprocess.run(
        [sys.executable, "Scripts/Parse_tables/parse_countries.py"],
        check=True
    )

    subprocess.run(
        [sys.executable, "Scripts/Parse_tables/parse_cities.py"],
        check=True
    )

    print("Database seeding completed.")


if __name__ == "__main__":
    asyncio.run(main())