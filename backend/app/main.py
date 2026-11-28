import asyncio
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.api.routes import router as api_router
from app.ai_engine.slot_scoring import rank_parking_slots
from app.core.config import get_settings
from app.database.init_db import initialize_database

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database schema and initial data
    try:
        await initialize_database()
    except Exception as e:
        print(f"CRITICAL: Database initialization failed: {e}", file=sys.stderr)
    yield


app = FastAPI(
    title=settings.app_name,
    description="An AI-Based Intelligent Parking Allocation and Dynamic Path Optimization System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Listing 4.4: Authentic Backend API Route as specified in Capstone Report Chapter 4
@app.get("/recommendations")
def get_recommendations():
    slots = [
        {
            "slot_id": "B-14",
            "available": True,
            "vehicle_compatible": True,
            "accessible": True,
            "low_congestion": True,
            "near_destination": True,
        },
        {
            "slot_id": "B-12",
            "available": True,
            "vehicle_compatible": True,
            "accessible": False,
            "low_congestion": False,
            "near_destination": True,
        },
        {
            "slot_id": "C-03",
            "available": True,
            "vehicle_compatible": True,
            "accessible": False,
            "low_congestion": True,
            "near_destination": False,
        },
    ]
    preferences = {
        "compatibility": 30,
        "accessibility": 20,
        "congestion": 20,
        "proximity": 30,
    }
    recommendations = rank_parking_slots(slots, preferences)
    return {"recommendations": recommendations}


# Mount all API routes under /api/v1
app.include_router(api_router, prefix=settings.api_v1_prefix)

# Serve built React frontend if available
frontend_dist = Path(__file__).resolve().parent.parent.parent / "frontend" / "dist"
if frontend_dist.exists() and (frontend_dist / "index.html").exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
