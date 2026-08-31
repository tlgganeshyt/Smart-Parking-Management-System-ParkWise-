import logging

from fastapi import APIRouter, Depends, HTTPException

from app.schemas.prediction import ModelMetadataResponse, PredictionRequest, PredictionResult
from app.services.prediction_service import PredictionService

logger = logging.getLogger('parksense.backend.api.predictions')
router = APIRouter()


@router.post('', response_model=PredictionResult, summary='Generate parking lot availability prediction')
async def generate_prediction(
    request: PredictionRequest,
    service: PredictionService = Depends(PredictionService)
) -> PredictionResult:
    """
    Generate a future parking lot availability prediction based on ETA, traffic, weather,
    and static lot attributes.
    """
    try:
        logger.info(f'Received prediction request for lot_id={request.lot_id}')
        result = service.predict(request)

        # Broadcast prediction updated notification
        try:
            from app.api.endpoints.websocket import manager
            await manager.broadcast_notification(
                notif_type='prediction_updated',
                message=f"Availability prediction updated for lot '{result.lot_id}'.",
                details={'lot_id': result.lot_id, 'score': result.parking_probability_score}
            )
        except Exception as e:
            logger.error(f"WebSocket prediction notification failed: {e}")

        return result
    except FileNotFoundError as fnf_err:
        logger.error(f'Model assets missing: {str(fnf_err)}')
        raise HTTPException(status_code=503, detail=f'Model service temporarily unavailable: assets missing')
    except Exception as exc:
        logger.exception(f'Failed to run prediction: {str(exc)}')
        raise HTTPException(status_code=500, detail=f'Prediction failed: {str(exc)}')


@router.get('/metadata', response_model=ModelMetadataResponse, summary='Get trained model metadata and statistics')
def get_model_metadata(
    service: PredictionService = Depends(PredictionService)
) -> ModelMetadataResponse:
    """
    Retrieve training metrics, feature columns, and validation scores for the active model.
    """
    try:
        metadata = service.get_metadata()
        return ModelMetadataResponse(
            best_model=metadata['best_model'],
            target=metadata['target'],
            secondary_targets=metadata['secondary_targets'],
            validation_metrics=metadata['validation_metrics'],
            test_metrics=metadata['test_metrics'],
            feature_count=metadata['feature_count'],
            generated_at=metadata['generated_at']
        )
    except FileNotFoundError as fnf_err:
        logger.error(f'Model assets missing: {str(fnf_err)}')
        raise HTTPException(status_code=503, detail=f'Model metadata unavailable: assets missing')
    except Exception as exc:
        logger.exception(f'Failed to retrieve model metadata: {str(exc)}')
        raise HTTPException(status_code=500, detail=f'Failed to retrieve metadata: {str(exc)}')
