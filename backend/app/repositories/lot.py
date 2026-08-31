from app.models.lot import ParkingLot
from app.repositories.base import BaseRepository


class ParkingLotRepository(BaseRepository[ParkingLot]):
    def __init__(self) -> None:
        super().__init__(ParkingLot)


lot_repository = ParkingLotRepository()
