from app.models.zone import ParkingZone
from app.repositories.base import BaseRepository


class ParkingZoneRepository(BaseRepository[ParkingZone]):
    def __init__(self) -> None:
        super().__init__(ParkingZone)


zone_repository = ParkingZoneRepository()
