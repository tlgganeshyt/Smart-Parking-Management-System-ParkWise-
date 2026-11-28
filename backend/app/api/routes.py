from fastapi import APIRouter

from app.api.endpoints.admin import router as admin_router
from app.api.endpoints.auth import router as auth_router
from app.api.endpoints.bookings import router as bookings_router
from app.api.endpoints.facilities import router as facilities_router
from app.api.endpoints.navigation import router as navigation_router
from app.api.endpoints.reachability import router as reachability_router
from app.api.endpoints.recommendations import router as recommendations_router
from app.api.endpoints.slots import router as slots_router
from app.api.endpoints.vehicles import router as vehicles_router

router = APIRouter()


@router.get('/health', summary='System Health Check')
def health_check() -> dict[str, str]:
    return {
        'status': 'healthy',
        'system': 'ParkWise - Smart Parking Management System',
        'institution': 'Madanapalle Institute of Technology & Science',
    }


router.include_router(auth_router, prefix='/auth', tags=['Authentication'])
router.include_router(vehicles_router, prefix='/vehicles', tags=['Vehicles'])
router.include_router(facilities_router, prefix='/facilities', tags=['Facilities'])
router.include_router(slots_router, prefix='/slots', tags=['Parking Slots'])
router.include_router(recommendations_router, prefix='/recommendations', tags=['AI Recommendations'])
router.include_router(reachability_router, prefix='/reachability', tags=['BFS Reachability'])
router.include_router(navigation_router, prefix='/navigation', tags=['A* Navigation & Re-routing'])
router.include_router(bookings_router, prefix='/bookings', tags=['Bookings'])
router.include_router(admin_router, prefix='/admin', tags=['Admin Management'])
