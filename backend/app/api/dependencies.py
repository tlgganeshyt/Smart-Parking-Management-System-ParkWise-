from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional

from app.core.config import get_settings
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.user import User

settings = get_settings()

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f'{settings.api_v1_prefix}/auth/token'
)

oauth2_scheme_optional = OAuth2PasswordBearer(
    tokenUrl=f'{settings.api_v1_prefix}/auth/token',
    auto_error=False
)


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> User:
    """FastAPI dependency to retrieve the currently authenticated user from Bearer JWT."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Could not validate credentials',
        headers={'WWW-Authenticate': 'Bearer'},
    )
    user_id = decode_access_token(token)
    if user_id is None:
        raise credentials_exception

    # Eager load 'preference' relationship to avoid greenlet lazy loading failures
    query = (
        select(User)
        .filter(User.id == user_id, User.is_active == True)
        .options(selectinload(User.preference))
    )
    result = await db.execute(query)
    user = result.scalars().first()
    if user is None:
        raise credentials_exception
    return user


async def get_current_user_optional(
    db: AsyncSession = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme_optional)
) -> Optional[User]:
    """Retrieve the currently authenticated user, or None if the request is anonymous."""
    if token is None:
        return None
    user_id = decode_access_token(token)
    if user_id is None:
        return None

    query = (
        select(User)
        .filter(User.id == user_id, User.is_active == True)
        .options(selectinload(User.preference))
    )
    result = await db.execute(query)
    return result.scalars().first()


async def get_current_active_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """Dependency verifying that the active user possesses Admin privileges."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='The user does not have enough privileges'
        )
    return current_user
