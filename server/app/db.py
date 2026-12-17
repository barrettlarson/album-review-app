from sqlalchemy.ext.asyncio import create_async_engine, AsyncGenerator, AsyncEngine, AsyncSession, async_sessionmaker
from app.config import get_settings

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