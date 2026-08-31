from fastapi import APIRouter

from app.api.predictions import router as predictions_router
from app.api.endpoints.zones import router as zones_router
from app.api.endpoints.lots import router as lots_router
from app.api.endpoints.slots import router as slots_router
from app.api.endpoints.allocations import router as allocations_router
from app.api.endpoints.proxies import router as proxies_router
from app.api.endpoints.websocket import router as ws_router
from app.api.endpoints.recommendations import router as recommendations_router
from app.api.endpoints.auth import router as auth_router
from app.api.endpoints.users import router as users_router
from app.api.endpoints.digital_twin import router as digital_twin_router

router = APIRouter()


@router.get('/health', summary='Health check')
def health_check() -> dict[str, str]:
    return {'status': 'ok'}


router.include_router(predictions_router, prefix='/predictions', tags=['predictions'])
router.include_router(zones_router, prefix='/parking/zones', tags=['parking-zones'])
router.include_router(lots_router, prefix='/parking/lots', tags=['parking-lots'])
router.include_router(slots_router, prefix='/parking/slots', tags=['parking-slots'])
router.include_router(allocations_router, prefix='/parking/allocations', tags=['parking-allocations'])
router.include_router(proxies_router, prefix='/external', tags=['external-proxies'])
router.include_router(ws_router, prefix='/parking', tags=['realtime-websocket'])
router.include_router(recommendations_router, prefix='/parking/recommendations', tags=['parking-recommendations'])
router.include_router(auth_router, prefix='/auth', tags=['authentication'])
router.include_router(users_router, prefix='/users', tags=['user-profiles'])
router.include_router(digital_twin_router, prefix='/parking/digital-twin', tags=['digital-twin'])