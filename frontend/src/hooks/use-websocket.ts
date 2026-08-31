import { useEffect, useRef } from 'react';

export interface SlotStatusUpdate {
  event: string;
  lot_id: string;
  slot_id: string;
  slot_code: string;
  is_occupied: boolean;
}

export function useSlotWebSocket(
  lotId: string | null,
  onUpdate: (update: SlotStatusUpdate) => void
) {
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      console.log('WebSocket connected');
      if (lotId) {
        ws.send(JSON.stringify({ action: 'subscribe', lot_id: lotId }));
      } else {
        // Subscribe to all updates by default if no lot specified
        ws.send(JSON.stringify({ action: 'subscribe', lot_id: '*' }));
      }
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.event === 'slot_status_changed') {
          onUpdate(data);
        }
      } catch (e) {
        console.error('Error parsing WS message:', e);
      }
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
    };

    return () => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.close();
      }
    };
  }, [lotId, onUpdate]);

  const subscribe = (id: string) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ action: 'subscribe', lot_id: id }));
    }
  };

  const unsubscribe = (id: string) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ action: 'unsubscribe', lot_id: id }));
    }
  };

  return { subscribe, unsubscribe };
}
