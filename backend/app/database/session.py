import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

logger = logging.getLogger('uvicorn')
settings = get_settings()

from sqlalchemy.engine import make_url

db_url = settings.database_url
if db_url.startswith('sqlite://'):
    db_url = db_url.replace('sqlite://', 'sqlite+aiosqlite://')
elif db_url.startswith('postgresql://'):
    db_url = db_url.replace('postgresql://', 'postgresql+psycopg://')
elif db_url.startswith('postgres://'):
    db_url = db_url.replace('postgres://', 'postgresql+psycopg://')

is_sqlite = 'sqlite' in db_url

try:
    parsed_url = make_url(db_url)
    db_host = parsed_url.host or 'localhost'
    db_name = parsed_url.database or 'smart_parking.db'
except Exception as e:
    logger.error(f'Failed to parse DATABASE_URL: {e}')
    db_host = 'local'
    db_name = 'smart_parking.db'

logger.info(f'Environment: {settings.environment}')
logger.info(f'Database host: {db_host}')
logger.info(f'Database: {db_name}')

engine_kwargs = {
    'echo': False,
    'future': True,
}
if is_sqlite:
    engine_kwargs['connect_args'] = {'check_same_thread': False}
else:
    engine_kwargs['pool_pre_ping'] = True

engine = create_async_engine(db_url, **engine_kwargs)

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
