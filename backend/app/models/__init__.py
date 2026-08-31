from app.database.base import Base
from app.models.allocation import ParkingAllocation
from app.models.lot import ParkingLot
from app.models.slot import ParkingSlot
from app.models.zone import ParkingZone
from app.models.user import User, user_favorites
from app.models.preference import UserPreference

__all__ = [
    'Base',
    'ParkingZone',
    'ParkingLot',
    'ParkingSlot',
    'ParkingAllocation',
    'User',
    'user_favorites',
    'UserPreference',
]
