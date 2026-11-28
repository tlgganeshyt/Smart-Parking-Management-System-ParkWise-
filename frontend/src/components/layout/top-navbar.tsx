import { Menu, ShieldCheck, UserCircle, LogOut } from 'lucide-react';
import { useAuth } from '../../context/auth-context';

type TopNavbarProps = {
  onMenuClick: () => void;
};

export function TopNavbar({ onMenuClick }: TopNavbarProps) {
  const { user, switchRole, logout } = useAuth();

  return (
    <header className="sticky top-0 z-30 flex h-16 w-full items-center justify-between border-b border-slate-200 bg-white px-6">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onMenuClick}
          className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 md:hidden"
        >
          <Menu className="h-5 w-5" />
        </button>
        <span className="hidden sm:inline-flex items-center gap-2 rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
          <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
          Central Parking Facility (Online)
        </span>
      </div>

      <div className="flex items-center gap-4">
        {/* Role Switcher for instant demo */}
        <div className="flex items-center bg-slate-100 p-0.5 rounded-lg text-xs font-semibold">
          <button
            type="button"
            onClick={() => switchRole('user')}
            className={`px-3 py-1.5 rounded-md transition ${
              user?.role === 'user' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            Driver
          </button>
          <button
            type="button"
            onClick={() => switchRole('admin')}
            className={`px-3 py-1.5 rounded-md transition ${
              user?.role === 'admin' ? 'bg-white text-blue-600 shadow-sm' : 'text-slate-500 hover:text-slate-800'
            }`}
          >
            Admin
          </button>
        </div>

        {/* User Pill matching Figure 4.3 */}
        <div className="flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 py-1.5 px-3">
          {user?.role === 'admin' ? (
            <ShieldCheck className="h-4 w-4 text-emerald-600" />
          ) : (
            <UserCircle className="h-4 w-4 text-blue-600" />
          )}
          <span className="text-xs font-semibold text-slate-800">{user?.full_name || 'Alex Morgan'}</span>
        </div>

        <button
          type="button"
          onClick={logout}
          title="Sign out"
          className="p-1.5 rounded-lg text-slate-400 hover:text-red-600 hover:bg-red-50 transition"
        >
          <LogOut className="h-4 w-4" />
        </button>
      </div>
    </header>
  );
}
