import asyncio
import sys
import logging
from sqlalchemy import text

# Setup python path to allow importing app modules
from app.database.session import AsyncSessionLocal
from app.database.seed import seed_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('parksense.reseed')

async def reseed():
    logger.info("Starting database re-seed with Indian locations...")
    
    async with AsyncSessionLocal() as session:
        try:
            logger.info("Truncating existing parking and allocations data...")
            # Truncating with CASCADE automatically handles clearing child tables and foreign keys
            await session.execute(text("TRUNCATE TABLE parking_allocations CASCADE;"))
            await session.execute(text("TRUNCATE TABLE user_favorites CASCADE;"))
            await session.execute(text("TRUNCATE TABLE parking_slots CASCADE;"))
            await session.execute(text("TRUNCATE TABLE parking_lots CASCADE;"))
            await session.execute(text("TRUNCATE TABLE parking_zones CASCADE;"))
            await session.commit()
            logger.info("Truncation completed successfully.")
        except Exception as e:
            logger.error(f"Failed to clear existing tables: {e}")
            await session.rollback()
            raise

    # Trigger seeding process
    logger.info("Executing seed_db parser...")
    await seed_db()
    logger.info("Database successfully re-seeded with Indian locations!")

if __name__ == '__main__':
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(reseed())
