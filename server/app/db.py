from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, AsyncSession, async_sessionmaker
from app.config import get_settings
from _collections_abc import AsyncGenerator

settings = get_settings()

engine: AsyncEngine = create_async_engine(
    settings.database_url
)

async_session_factory = async_sessionmaker(
    engine, 
    expire_on_commit=False
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session