from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.api.dependencies import get_current_user_optional
from app.database.session import get_db
from app.models.user import User
from app.schemas.recommendation import (
    RecommendationRequest,
    RecommendationResponse,
)
from app.services.recommendation_service import recommendation_service

router = APIRouter()


@router.post('', response_model=RecommendationResponse, summary='Fetch ranked parking recommendations near target destination')
async def get_parking_recommendations(
    request: RecommendationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
) -> RecommendationResponse:
    """
    Get Top 5 recommended parking facilities matching destination coordinates,
    real-time travel conditions, weather forecasts, and user preferences.
    """
    recommendations = await recommendation_service.get_recommendations(db, request, current_user)
    return RecommendationResponse(recommendations=recommendations)
