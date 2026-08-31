import React, { useState, useRef, useEffect } from 'react';
import { 
  Bell, LogOut, Settings, UserCircle2, CheckCircle, Info, 
  ShieldAlert, Thermometer, UserCheck, TrendingUp, Trash2, CheckSquare 
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';

import { Avatar } from '../ui/avatar';
import { Dropdown, type DropdownItem } from '../ui/dropdown';
import { useAuth } from '../../context/auth-context';
import { useNotifications } from '../../context/notification-context';

export function ProfileMenu() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const profileMenuItems: DropdownItem[] = [
    { label: 'Profile settings', onClick: () => navigate('/profile') },
    { label: 'Notifications', onClick: () => undefined },
    { label: 'Log out', destructive: true, onClick: () => logout() },
  ];

  const displayName = user?.full_name || 'ParkSense Operator';
  const roleName = user?.is_admin ? 'Administrator' : 'Premium Analyst';

  return (
    <Dropdown
      items={profileMenuItems}
      trigger={
        <span className="flex items-center gap-3 cursor-pointer">
          <Avatar name={displayName} />
          <span className="hidden text-left md:block">
            <span className="block text-sm font-semibold text-white">{displayName}</span>
            <span className="block text-xs text-[rgb(var(--muted))]">{roleName}</span>
          </span>
        </span>
      }
    />
  );
}

export function ProfileMenuMini() {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const profileMenuItems: DropdownItem[] = [
    { label: 'Profile settings', onClick: () => navigate('/profile') },
    { label: 'Notifications', onClick: () => undefined },
    { label: 'Log out', destructive: true, onClick: () => logout() },
  ];

  return (
    <Dropdown
      items={profileMenuItems}
      trigger={<UserCircle2 className="h-4 w-4 text-white cursor-pointer" />}
    />
  );
}

export function NotificationBell() {
  const { 
    notifications, 
    unreadCount, 
    markAllAsRead, 
    markAsRead, 
    clearHistory 
  } = useNotifications();
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Close dropdown on click outside
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const getIcon = (type: string) => {
    switch (type) {
      case 'parking_booked':
        return <CheckCircle className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />;
      case 'parking_released':
        return <Info className="h-4 w-4 text-sky-400 shrink-0 mt-0.5" />;
      case 'parking_full':
        return <ShieldAlert className="h-4 w-4 text-rose-400 shrink-0 mt-0.5" />;
      case 'parking_available':
        return <CheckCircle className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />;
      case 'prediction_updated':
        return <TrendingUp className="h-4 w-4 text-indigo-400 shrink-0 mt-0.5" />;
      case 'weather_updated':
        return <Thermometer className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />;
      case 'new_user_login':
        return <UserCheck className="h-4 w-4 text-teal-400 shrink-0 mt-0.5" />;
      default:
        return <Bell className="h-4 w-4 text-indigo-400 shrink-0 mt-0.5" />;
    }
  };

  return (
    <div className="relative" ref={dropdownRef}>
      <button
        aria-label="Notifications"
        onClick={() => setIsOpen(!isOpen)}
        className="relative inline-flex h-11 w-11 items-center justify-center rounded-full border border-[rgb(var(--border)/0.18)] bg-[rgb(var(--card)/0.72)] text-white transition hover:-translate-y-0.5 hover:bg-white/[0.06]"
        type="button"
      >
        <Bell className="h-4 w-4" />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 flex h-5 w-5 items-center justify-center rounded-full bg-rose-500 text-[10px] font-bold text-white shadow-lg animate-pulse">
            {unreadCount}
          </span>
        )}
      </button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0, y: 15, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 10, scale: 0.95 }}
            className="absolute right-0 top-14 z-[999] w-80 rounded-[24px] border border-white/10 bg-slate-950/95 p-4 shadow-[0_20px_50px_rgba(0,0,0,0.6)] backdrop-blur-xl flex flex-col max-h-[420px]"
          >
            {/* Header */}
            <div className="flex items-center justify-between border-b border-white/5 pb-2 mb-2">
              <span className="text-xs font-semibold text-slate-100 uppercase tracking-wider flex items-center gap-1.5">
                <Bell className="h-3.5 w-3.5 text-indigo-400" /> Notifications ({unreadCount} unread)
              </span>
              <div className="flex items-center gap-2">
                <button
                  onClick={markAllAsRead}
                  title="Mark all as read"
                  className="p-1 rounded hover:bg-white/5 text-slate-400 hover:text-slate-200 transition"
                >
                  <CheckSquare className="h-3.5 w-3.5" />
                </button>
                <button
                  onClick={clearHistory}
                  title="Clear history"
                  className="p-1 rounded hover:bg-white/5 text-slate-400 hover:text-rose-400 transition"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>

            {/* List */}
            <div className="flex-1 overflow-y-auto space-y-2.5 pr-1 max-h-[300px]">
              {notifications.length === 0 ? (
                <div className="text-center py-8 text-[11px] text-slate-400">
                  No active events logged in this session.
                </div>
              ) : (
                notifications.map((notif) => (
                  <div
                    key={notif.id}
                    onClick={() => markAsRead(notif.id)}
                    className={`flex items-start gap-2.5 p-2.5 rounded-xl border border-white/5 cursor-pointer transition text-[11px] ${
                      notif.read 
                        ? 'bg-slate-900/10 text-slate-400 hover:bg-white/[0.02]' 
                        : 'bg-indigo-950/20 text-slate-200 border-indigo-500/20 hover:bg-indigo-950/30'
                    }`}
                  >
                    {getIcon(notif.type)}
                    <div className="flex-1 space-y-0.5 min-w-0">
                      <p className="leading-normal font-medium break-words">{notif.message}</p>
                      <div className="flex justify-between items-center text-[9px] text-slate-500">
                        <span className="capitalize text-indigo-400">{notif.type.replace('_', ' ')}</span>
                        <span>{new Date(notif.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                      </div>
                    </div>
                    {!notif.read && (
                      <span className="h-1.5 w-1.5 rounded-full bg-indigo-400 shrink-0 mt-1" />
                    )}
                  </div>
                ))
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export function SettingsShortcut() {
  return <Settings className="h-4 w-4 text-[rgb(var(--muted))]" />;
}

export function LogoutShortcut() {
  return <LogOut className="h-4 w-4 text-[rgb(var(--danger))]" />;
}