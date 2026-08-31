from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.preference import UserPreference
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self) -> None:
        super().__init__(User)

    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """Fetch active user by email."""
        result = await db.execute(
            select(self.model).filter(
                self.model.email == email,
                self.model.is_active == True
            )
        )
        return result.scalars().first()


class UserPreferenceRepository(BaseRepository[UserPreference]):
    def __init__(self) -> None:
        super().__init__(UserPreference)

    async def get(self, db: AsyncSession, user_id: str) -> Optional[UserPreference]:
        """Fetch preferences by user ID (UserPreference primary key)."""
        result = await db.execute(
            select(self.model).filter(self.model.user_id == user_id)
        )
        return result.scalars().first()


user_repository = UserRepository()
preference_repository = UserPreferenceRepository()
