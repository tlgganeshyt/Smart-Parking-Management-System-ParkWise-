"""
Database Initialization Module.
Creates tables from metadata and seeds initial demonstration dataset.
"""

import logging
from sqlalchemy import select
from app.database.base import Base
from app.database.session import engine, AsyncSessionLocal
from app.database.seed import seed_smart_parking_data

logger = logging.getLogger("uvicorn")


async def initialize_database() -> None:
    logger.info("Initializing Smart Parking database schema...")
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database schema synchronized successfully.")

        async with AsyncSessionLocal() as session:
            await seed_smart_parking_data(session)
        logger.info("Database seeding completed.")
    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        raise e
