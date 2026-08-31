import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.core.security import create_access_token, get_password_hash, verify_password
from app.database.session import get_db
from app.models.user import User
from app.models.lot import ParkingLot
from app.models.preference import UserPreference
from app.repositories.user import user_repository
from app.schemas.user import Token, UserCreate, UserResponse

import logging
logger = logging.getLogger('parksense.api.auth')

async def populate_favorites_for_user(db: AsyncSession, user_id: str):
    """Auto-populates user favorites list with 100 random parking lots."""
    query = (
        select(User)
        .filter(User.id == user_id)
        .options(selectinload(User.favorites))
    )
    result = await db.execute(query)
    user = result.scalars().first()
    if user and len(user.favorites) == 0:
        lots_query = select(ParkingLot).order_by(func.random()).limit(100)
        lots_res = await db.execute(lots_query)
        random_lots = lots_res.scalars().all()
        for lot in random_lots:
            user.favorites.append(lot)
        db.add(user)
        await db.commit()

router = APIRouter()


@router.post('/register', response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary='Register a new user account')
async def register_user(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Register user details, hashing password and seeding default preferences."""
    existing_user = await user_repository.get_by_email(db, email=user_in.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='The user with this email already exists in the system.'
        )

    # 1. Generate user record
    user_id = f'usr_{uuid.uuid4().hex[:12]}'
    hashed_password = get_password_hash(user_in.password)
    user_obj_data = {
        'id': user_id,
        'email': user_in.email,
        'hashed_password': hashed_password,
        'full_name': user_in.full_name,
        'is_active': True,
        'is_admin': False
    }
    user = await user_repository.create(db, obj_in_data=user_obj_data)

    # 2. Seed default preferences record
    preference = UserPreference(
        user_id=user_id,
        preferred_parking_type='garage',
        max_price=10.0,
        max_walking_distance_m=5000.0,
        require_ev=False,
        prefer_covered=False,
        require_accessible=False
    )
    db.add(preference)
    await db.commit()

    # Auto-seed 100 favorites
    await populate_favorites_for_user(db, user_id)

    # Re-fetch user eagerly loading preferences to avoid greenlet lazy loading exceptions
    stmt = (
        select(User)
        .filter(User.id == user_id)
        .options(selectinload(User.preference))
    )
    res = await db.execute(stmt)
    user = res.scalars().first()

    # Broadcast new user registration
    try:
        from app.api.endpoints.websocket import manager
        await manager.broadcast_notification(
            notif_type='new_user_login',
            message=f"New Analyst registered: {user.full_name or user.email}.",
            details={'user_id': user.id, 'full_name': user.full_name, 'email': user.email}
        )
    except Exception as e:
        logger.error(f"WebSocket registration notification failed: {e}")

    return user


@router.post('/token', response_model=Token, summary='OAuth2 token login route')
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> Any:
    """Authenticate username (email) and password, issuing a stateless bearer JWT."""
    user = await user_repository.get_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Incorrect email or password',
            headers={'WWW-Authenticate': 'Bearer'},
        )
    
    # Auto-seed 100 favorites if empty
    await populate_favorites_for_user(db, user.id)

    # Broadcast user login
    try:
        from app.api.endpoints.websocket import manager
        await manager.broadcast_notification(
            notif_type='new_user_login',
            message=f"Operator {user.full_name or user.email} has logged in.",
            details={'user_id': user.id, 'full_name': user.full_name, 'email': user.email}
        )
    except Exception as e:
        logger.error(f"WebSocket login notification failed: {e}")

    return {
        'access_token': create_access_token(subject=user.id),
        'token_type': 'bearer'
    }
