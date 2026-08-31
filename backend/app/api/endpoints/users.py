from typing import Any, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.dependencies import get_current_user
from app.database.session import get_db
from app.models.lot import ParkingLot
from app.models.user import User
from app.repositories.user import preference_repository
from app.schemas.lot import LotResponse
from app.schemas.user import UserPreferenceResponse, UserPreferenceUpdate, UserResponse

router = APIRouter()


@router.get('/me', response_model=UserResponse, summary='Get profile details of the authenticated user')
async def read_user_me(
    current_user: User = Depends(get_current_user)
) -> Any:
    """Return user data and persisted search personalization preferences."""
    return current_user


@router.put('/me/preferences', response_model=UserPreferenceResponse, summary='Update profile search preferences')
async def update_user_preferences(
    preference_in: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Modify preference weights or accessibility criteria for the current user."""
    pref = await preference_repository.get(db, user_id=current_user.id)
    if not pref:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Preferences record not found for this user.'
        )

    updated_pref = await preference_repository.update(
        db,
        db_obj=pref,
        obj_in_data=preference_in.model_dump(exclude_unset=True)
    )
    return updated_pref


@router.get('/me/favorites', response_model=List[LotResponse], summary='Get user favorite lots')
async def get_user_favorites(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Retrieve all parking lots flagged as favorites by the current user."""
    # Eager load favorites to prevent async lazy loading errors
    query = (
        select(User)
        .filter(User.id == current_user.id)
        .options(selectinload(User.favorites))
    )
    result = await db.execute(query)
    user_with_favs = result.scalars().first()
    return user_with_favs.favorites if user_with_favs else []


@router.post('/me/favorites/{lot_id}', response_model=List[LotResponse], summary='Add parking lot to favorites')
async def add_favorite_lot(
    lot_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Associate a parking lot ID with user favorites list."""
    lot_result = await db.execute(select(ParkingLot).filter(ParkingLot.id == lot_id))
    lot = lot_result.scalars().first()
    if not lot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Parking lot {lot_id} does not exist.'
        )

    # Eager load user favorites to update list safely
    query = (
        select(User)
        .filter(User.id == current_user.id)
        .options(selectinload(User.favorites))
    )
    result = await db.execute(query)
    user = result.scalars().first()

    if lot not in user.favorites:
        user.favorites.append(lot)
        db.add(user)
        await db.commit()
        # Re-query user eagerly loading favorites to prevent async lazy loading errors after commit
        query = (
            select(User)
            .filter(User.id == current_user.id)
            .options(selectinload(User.favorites))
        )
        result = await db.execute(query)
        user = result.scalars().first()

    return user.favorites


@router.delete('/me/favorites/{lot_id}', response_model=List[LotResponse], summary='Remove parking lot from favorites')
async def remove_favorite_lot(
    lot_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Disassociate a parking lot ID from user favorites list."""
    lot_result = await db.execute(select(ParkingLot).filter(ParkingLot.id == lot_id))
    lot = lot_result.scalars().first()
    if not lot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Parking lot {lot_id} does not exist.'
        )

    # Eager load user favorites to update list safely
    query = (
        select(User)
        .filter(User.id == current_user.id)
        .options(selectinload(User.favorites))
    )
    result = await db.execute(query)
    user = result.scalars().first()

    if lot in user.favorites:
        user.favorites.remove(lot)
        db.add(user)
        await db.commit()
        # Re-query user eagerly loading favorites to prevent async lazy loading errors after commit
        query = (
            select(User)
            .filter(User.id == current_user.id)
            .options(selectinload(User.favorites))
        )
        result = await db.execute(query)
        user = result.scalars().first()

    return user.favorites
