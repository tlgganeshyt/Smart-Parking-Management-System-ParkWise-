import React, { createContext, useContext, useState, useEffect, useRef } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Bell, ShieldAlert, Thermometer, Info, UserCheck, TrendingUp, CheckCircle } from 'lucide-react';

export interface NotificationItem {
  id: string;
  type: string;
  message: string;
  timestamp: string;
  read: boolean;
  details?: any;
}

interface NotificationContextProps {
  notifications: NotificationItem[];
  unreadCount: number;
  addNotification: (type: string, message: string, details?: any) => void;
  markAllAsRead: () => void;
  markAsRead: (id: string) => void;
  clearHistory: () => void;
  triggerSystemNotification: (type: string, message: string, details?: any) => void;
}

const NotificationContext = createContext<NotificationContextProps | undefined>(undefined);

export function NotificationProvider({ children }: { children: React.ReactNode }) {
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [toasts, setToasts] = useState<NotificationItem[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  const addNotification = (type: string, message: string, details?: any) => {
    const newNotif: NotificationItem = {
      id: `notif_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      type,
      message,
      timestamp: new Date().toISOString(),
      read: false,
      details
    };
    setNotifications((prev) => [newNotif, ...prev]);
    setToasts((prev) => [...prev, newNotif]);

    // Auto-remove toast after 4.5 seconds
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== newNotif.id));
    }, 4500);
  };

  const triggerSystemNotification = (type: string, message: string, details?: any) => {
    // Allows programmatically triggering custom mock notifications (e.g. weather updated, AI model updated)
    addNotification(type, message, details);
  };

  const markAllAsRead = () => {
    setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
  };

  const markAsRead = (id: string) => {
    setNotifications((prev) =>
      prev.map((n) => (n.id === id ? { ...n, read: true } : n))
    );
  };

  const clearHistory = () => {
    setNotifications([]);
  };

  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    
    let reconnectTimeout: number;

    function connect() {
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        console.log('Notification WebSocket connected');
        // Subscribe to all lot and notification updates
        ws.send(JSON.stringify({ action: 'subscribe', lot_id: '*' }));
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          // Only handle generic notifications from backend
          if (data.event === 'notification' && data.notification) {
            const notif = data.notification;
            addNotification(notif.type, notif.message, notif.details);
          }
        } catch (e) {
          console.error('Error parsing notification socket message:', e);
        }
      };

      ws.onclose = () => {
        console.log('Notification WebSocket disconnected. Retrying in 5s...');
        reconnectTimeout = window.setTimeout(connect, 5000);
      };

      ws.onerror = (err) => {
        console.error('Notification WebSocket encountered error:', err);
        ws.close();
      };
    }

    connect();

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
      clearTimeout(reconnectTimeout);
    };
  }, []);

  const unreadCount = notifications.filter((n) => !n.read).length;

  const getIcon = (type: string) => {
    switch (type) {
      case 'parking_booked':
        return <CheckCircle className="h-5 w-5 text-emerald-400 shrink-0" />;
      case 'parking_released':
        return <Info className="h-5 w-5 text-sky-400 shrink-0" />;
      case 'parking_full':
        return <ShieldAlert className="h-5 w-5 text-rose-400 shrink-0" />;
      case 'parking_available':
        return <CheckCircle className="h-5 w-5 text-emerald-400 shrink-0" />;
      case 'prediction_updated':
        return <TrendingUp className="h-5 w-5 text-indigo-400 shrink-0" />;
      case 'weather_updated':
        return <Thermometer className="h-5 w-5 text-amber-400 shrink-0" />;
      case 'new_user_login':
        return <UserCheck className="h-5 w-5 text-teal-400 shrink-0" />;
      default:
        return <Bell className="h-5 w-5 text-indigo-400 shrink-0" />;
    }
  };

  const getBorderColor = (type: string) => {
    switch (type) {
      case 'parking_full':
        return 'border-rose-500/30';
      case 'parking_booked':
      case 'parking_available':
        return 'border-emerald-500/30';
      case 'weather_updated':
        return 'border-amber-500/30';
      default:
        return 'border-indigo-500/30';
    }
  };

  return (
    <NotificationContext.Provider
      value={{
        notifications,
        unreadCount,
        addNotification,
        markAllAsRead,
        markAsRead,
        clearHistory,
        triggerSystemNotification
      }}
    >
      {children}
      {/* Toast Notification Container */}
      <div className="fixed bottom-6 right-6 z-[9999] flex flex-col gap-3 max-w-sm w-full pointer-events-none">
        <AnimatePresence>
          {toasts.map((toast) => (
            <motion.div
              key={toast.id}
              initial={{ opacity: 0, y: 30, scale: 0.9 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, scale: 0.85, transition: { duration: 0.2 } }}
              className={`pointer-events-auto flex items-start gap-3.5 p-4 rounded-2xl bg-slate-950/95 border ${getBorderColor(
                toast.type
              )} shadow-[0_8px_32px_rgba(0,0,0,0.5)] backdrop-blur-md text-xs`}
            >
              {getIcon(toast.type)}
              <div className="flex-1 space-y-1">
                <div className="font-semibold text-slate-100 flex justify-between items-center">
                  <span className="capitalize">{toast.type.replace('_', ' ')}</span>
                  <span className="text-[9px] text-slate-500 font-normal">
                    {new Date(toast.timestamp).toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit',
                      second: '2-digit'
                    })}
                  </span>
                </div>
                <p className="text-slate-300 leading-normal font-medium">{toast.message}</p>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </NotificationContext.Provider>
  );
}

export function useNotifications() {
  const context = useContext(NotificationContext);
  if (!context) {
    throw new Error('useNotifications must be used within a NotificationProvider');
  }
  return context;
}
