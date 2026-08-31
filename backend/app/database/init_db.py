import asyncio
import logging
import sys
from pathlib import Path
from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, select
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings
from app.database.seed import seed_db

logger = logging.getLogger("uvicorn")


import time


def wait_for_db() -> None:
    """Wait for PostgreSQL to be ready and accepting connections."""
    logger.info("Waiting for PostgreSQL...")
    engine = create_engine(settings.database_url)
    retries = 30
    while retries > 0:
        try:
            with engine.connect() as conn:
                conn.execute(select(1))
            break
        except Exception as e:
            logger.warning(f"PostgreSQL connection failed: {e}. Retrying in 1s...")
            retries -= 1
            if retries == 0:
                logger.error("PostgreSQL is not reachable. Exiting.")
                sys.exit(1)
            time.sleep(1)
    engine.dispose()


def run_alembic() -> None:
    """Run Alembic migrations programmatically."""
    logger.info("Running Alembic migrations...")
    try:
        backend_dir = Path(__file__).resolve().parent.parent.parent
        alembic_ini_path = backend_dir / "alembic.ini"

        alembic_cfg = Config(str(alembic_ini_path))
        alembic_cfg.set_main_option("script_location", str(backend_dir / "alembic"))

        # Check if database is already up to date
        sync_engine = create_engine(settings.database_url)
        with sync_engine.connect() as connection:
            context = MigrationContext.configure(connection)
            current_rev = context.get_current_revision()

        script = ScriptDirectory.from_config(alembic_cfg)
        head_rev = script.get_current_head()

        if current_rev == head_rev and head_rev is not None:
            logger.info("Already up to date.")
        else:
            command.upgrade(alembic_cfg, "head")
            logger.info("Database migration complete.")
    except Exception as e:
        logger.error(f"Alembic migration failed: {e}")
        sys.exit(1)


async def initialize_database() -> None:
    """Run full database initialization pipeline."""
    wait_for_db()
    run_alembic()
    await seed_db()
    
    # Programmatically update pre-existing user preference records that have 1000m to 5000m
    from sqlalchemy import update
    from app.models.preference import UserPreference
    from app.database.session import AsyncSessionLocal
    logger.info("Migrating existing user preferences from 1000m to 5000m...")
    async with AsyncSessionLocal() as session:
        try:
            await session.execute(
                update(UserPreference)
                .where(UserPreference.max_walking_distance_m == 1000.0)
                .values(max_walking_distance_m=5000.0)
            )
            await session.commit()
            logger.info("User preferences migration complete.")
        except Exception as e:
            logger.error(f"Failed to update user preferences defaults: {e}")
            await session.rollback()
