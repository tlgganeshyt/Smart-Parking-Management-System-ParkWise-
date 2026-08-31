import asyncio
import sys

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as api_router
from app.core.config import get_settings

settings = get_settings()


from app.database.init_db import initialize_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database (wait for DB, run migrations, and seed if empty)
    try:
        await initialize_database()
    except Exception as e:
        import sys
        print(f"CRITICAL: Database initialization failed: {e}", file=sys.stderr)
        sys.exit(1)

    # Load ML models on startup to verify configuration and compile transformers
    try:
        from app.services.prediction_service import PredictionService
        PredictionService.load_artifacts()
    except Exception as e:
        import sys
        print(f"ERROR: Failed to load ML model assets on startup: {e}", file=sys.stderr)
    yield


from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(
    title=settings.app_name,
    version='0.1.0',
    openapi_url=f'{settings.api_v1_prefix}/openapi.json',
    docs_url='/docs',
    redoc_url='/redoc',
    lifespan=lifespan,
)

Instrumentator().instrument(app).expose(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get('/', tags=['system'])
def root() -> dict[str, str]:
    return {'message': f'{settings.app_name} backend is running'}