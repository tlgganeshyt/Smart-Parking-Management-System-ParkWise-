import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

logger = logging.getLogger('uvicorn')
settings = get_settings()

from sqlalchemy.engine import make_url

db_url = settings.database_url

try:
    parsed_url = make_url(db_url)
    db_host = parsed_url.host
    db_name = parsed_url.database
except Exception as e:
    logger.error(f'Failed to parse DATABASE_URL: {e}')
    db_host = 'unknown'
    db_name = 'unknown'

logger.info(f'Environment: {settings.environment}')
logger.info(f'Database host: {db_host}')
logger.info(f'Database: {db_name}')

# create_async_engine works natively with postgresql+psycopg in SQLAlchemy 2.x
engine = create_async_engine(
    db_url,
    echo=settings.environment == 'development',
    future=True,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for injecting async database sessions into FastAPI routes."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f'Database transaction error, rolling back: {str(e)}')
            await session.rollback()
            raise
        finally:
            await session.close()
