import logging
from typing import Dict, List, Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger('parksense.api.websocket')
router = APIRouter()


class ConnectionManager:
    """Manages active WebSocket client connections and subscription lists for real-time broadcasts."""

    def __init__(self) -> None:
        # Tracks active websocket connections
        self.active_connections: List[WebSocket] = []
        # Maps connection to set of parking lot IDs they are subscribed to
        self.subscriptions: Dict[WebSocket, Set[str]] = {}

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)
        self.subscriptions[websocket] = set()  # empty subscriptions initially
        logger.info(f'WebSocket client connected. Total clients: {len(self.active_connections)}')

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.subscriptions:
            del self.subscriptions[websocket]
        logger.info(f'WebSocket client disconnected. Total clients: {len(self.active_connections)}')

    def subscribe(self, websocket: WebSocket, lot_id: str) -> None:
        """Subscribe a client to updates for a specific lot ID."""
        if websocket in self.subscriptions:
            self.subscriptions[websocket].add(lot_id)
            logger.info(f'Client subscribed to lot: {lot_id}')

    def unsubscribe(self, websocket: WebSocket, lot_id: str) -> None:
        """Unsubscribe a client from updates for a specific lot ID."""
        if websocket in self.subscriptions and lot_id in self.subscriptions[websocket]:
            self.subscriptions[websocket].remove(lot_id)
            logger.info(f'Client unsubscribed from lot: {lot_id}')

    async def broadcast_notification(
        self,
        notif_type: str,
        message: str,
        details: dict = None
    ) -> None:
        """Broadcast general notification event to all connected clients."""
        import time
        from datetime import datetime, timezone
        payload = {
            'event': 'notification',
            'notification': {
                'id': f"notif_{int(time.time() * 1000)}",
                'type': notif_type,
                'message': message,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'details': details or {}
            }
        }
        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_json(payload)
            except Exception as e:
                logger.error(f'Error sending WebSocket notification: {e}')
                dead_connections.append(connection)
        for dead_conn in dead_connections:
            self.disconnect(dead_conn)

    async def broadcast_slot_update(
        self,
        lot_id: str,
        slot_id: str,
        slot_code: str,
        is_occupied: bool
    ) -> None:
        """Broadcast status change to clients subscribed to this lot_id (or all lots if subscribed to '*')."""
        payload = {
            'event': 'slot_status_changed',
            'lot_id': lot_id,
            'slot_id': slot_id,
            'slot_code': slot_code,
            'is_occupied': is_occupied
        }

        dead_connections = []
        for connection in self.active_connections:
            client_subs = self.subscriptions.get(connection, set())
            if lot_id in client_subs or '*' in client_subs or not client_subs:
                try:
                    await connection.send_json(payload)
                except Exception as e:
                    logger.error(f'Error sending WebSocket message: {e}')
                    dead_connections.append(connection)

        # Clean up dead connections
        for dead_conn in dead_connections:
            self.disconnect(dead_conn)


manager = ConnectionManager()


@router.websocket('/ws')
async def websocket_endpoint(websocket: WebSocket) -> None:
    """FastAPI WebSocket endpoint for real-time client subscription channels."""
    await manager.connect(websocket)
    try:
        while True:
            # Listen for client-side subscription actions
            data = await websocket.receive_json()
            action = data.get('action')
            lot_id = data.get('lot_id')

            if not action or not lot_id:
                await websocket.send_json({'error': "Invalid message format. Expected 'action' and 'lot_id'"})
                continue

            if action == 'subscribe':
                manager.subscribe(websocket, lot_id)
                await websocket.send_json({'status': 'subscribed', 'lot_id': lot_id})
            elif action == 'unsubscribe':
                manager.unsubscribe(websocket, lot_id)
                await websocket.send_json({'status': 'unsubscribed', 'lot_id': lot_id})
            else:
                await websocket.send_json({'error': f"Unknown action: {action}"})

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f'WebSocket error: {e}')
        manager.disconnect(websocket)
