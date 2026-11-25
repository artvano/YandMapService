from sqlalchemy.ext.asyncio import ( 
    async_sessionmaker,
    create_async_engine
)
from app.core.config import settings

async_engine = create_async_engine(settings.database_url)

AsyncSession = async_sessionmaker(
    async_engine,
    expire_on_commit=False
)

async def get_session():
    async with AsyncSession() as session:
        yield session