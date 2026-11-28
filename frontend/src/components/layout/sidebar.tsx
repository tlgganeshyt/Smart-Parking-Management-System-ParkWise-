import { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
  Car,
  CheckCircle2,
  GitFork,
  GraduationCap,
  HelpCircle,
  LayoutDashboard,
  Navigation,
  Search,
  ShieldCheck,
  Info,
} from 'lucide-react';
import { cn } from '../../utils/cn';

type SidebarProps = {
  collapsed: boolean;
  mobileOpen: boolean;
  onCloseMobile: () => void;
  onToggleCollapse: () => void;
};

export function Sidebar({ mobileOpen, onCloseMobile }: SidebarProps) {
  const [showHowItWorks, setShowHowItWorks] = useState(false);
  const [showSupport, setShowSupport] = useState(false);

  const navItems = [
    { label: 'Overview', path: '/dashboard', icon: LayoutDashboard },
    { label: 'My Vehicles', path: '/vehicles', icon: Car },
    { label: 'Find Parking', path: '/find-parking', icon: Search },
    { label: 'BFS Reachability', path: '/reachability', icon: GitFork, badge: 'BFS' },
    { label: 'Navigation', path: '/navigation', icon: Navigation, badge: 'A*' },
    { label: 'My Bookings', path: '/bookings', icon: CheckCircle2 },
    { label: 'Admin Dashboard', path: '/admin', icon: ShieldCheck },
    { label: 'Capstone Project', path: '/profile', icon: GraduationCap },
  ];

  return (
    <>
      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-40 flex w-64 flex-col bg-[#0f233a] text-slate-200 transition-transform duration-300 md:static md:translate-x-0',
          mobileOpen ? 'translate-x-0' : '-translate-x-full',
        )}
      >
        {/* Brand Header matching Figure 4.3 */}
        <div className="flex items-center gap-3 px-6 py-6 border-b border-white/10">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#00a896] text-xl font-black text-white shadow-md">
            P
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight text-white leading-none">ParkWise</h1>
            <p className="text-[10px] font-semibold tracking-wider text-slate-400 mt-1">SMART PARKING</p>
          </div>
        </div>

        {/* Navigation Links */}
        <nav className="flex-1 space-y-1.5 px-3 py-6 overflow-y-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={onCloseMobile}
                className={({ isActive }) =>
                  cn(
                    'group flex items-center justify-between rounded-xl px-4 py-3 text-sm font-medium transition-colors',
                    isActive
                      ? 'bg-blue-600 text-white font-semibold shadow-md shadow-blue-500/20'
                      : 'text-slate-300 hover:bg-white/5 hover:text-white',
                  )
                }
              >
                <div className="flex items-center gap-3">
                  <Icon className="h-4 w-4 shrink-0" />
                  <span>{item.label}</span>
                </div>
                {item.badge && (
                  <span className="rounded-md bg-white/15 px-1.5 py-0.5 text-[10px] font-bold text-slate-200">
                    {item.badge}
                  </span>
                )}
              </NavLink>
            );
          })}
        </nav>

        {/* Help & Support Section matching Figure 4.3 */}
        <div className="border-t border-white/10 p-5 text-xs">
          <p className="font-semibold text-slate-400 tracking-wider text-[11px] mb-3">HELP & SUPPORT</p>
          <ul className="space-y-2 text-slate-300">
            <li>
              <button
                type="button"
                onClick={() => setShowHowItWorks(true)}
                className="flex items-center gap-2 hover:text-white transition"
              >
                <HelpCircle className="h-3.5 w-3.5 text-[#00a896]" />
                <span>How it works</span>
              </button>
            </li>
            <li>
              <button
                type="button"
                onClick={() => setShowSupport(true)}
                className="flex items-center gap-2 hover:text-white transition"
              >
                <Info className="h-3.5 w-3.5 text-blue-400" />
                <span>Contact support</span>
              </button>
            </li>
          </ul>
        </div>
      </aside>

      {/* How It Works Modal */}
      {showHowItWorks && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm">
          <div className="w-full max-w-lg rounded-2xl bg-white p-6 text-slate-800 shadow-xl">
            <h3 className="text-xl font-bold text-slate-900">How ParkWise AI Works</h3>
            <div className="mt-4 space-y-3 text-sm leading-relaxed text-slate-600">
              <p>
                <strong>1. Knowledge-Based Decision Engine:</strong> Filters parking slots based on physical vehicle dimensions, EV charging requirements, and accessibility rules.
              </p>
              <p>
                <strong>2. Intelligent Slot Scoring:</strong> Calculates suitability scores using compatibility, accessibility, congestion, and destination proximity weights.
              </p>
              <p>
                <strong>3. BFS Reachability Verification:</strong> Validates if a continuous topological path exists from the entrance to the candidate slot.
              </p>
              <p>
                <strong>4. A* Path Planning & Dynamic Re-routing:</strong> Computes the minimum-cost route using <code>f(n) = g(n) + h(n)</code> and dynamically recalculates routes when obstacles are detected.
              </p>
            </div>
            <button
              type="button"
              onClick={() => setShowHowItWorks(false)}
              className="mt-6 w-full rounded-xl bg-blue-600 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
            >
              Close
            </button>
          </div>
        </div>
      )}

      {/* Support / Academic Info Modal */}
      {showSupport && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm">
          <div className="w-full max-w-lg rounded-2xl bg-white p-6 text-slate-800 shadow-xl">
            <h3 className="text-xl font-bold text-slate-900">MITS Capstone Project Support</h3>
            <div className="mt-4 space-y-2 text-sm text-slate-600">
              <p><strong>Institution:</strong> Madanapalle Institute of Technology & Science (MITS)</p>
              <p><strong>Department:</strong> Computer Science & Engineering</p>
              <p><strong>Project:</strong> Smart Parking Management System</p>
              <p><strong>Project Guide:</strong> Mrs. M. Sri Lakshmi Preethi, Assistant Professor</p>
              <p><strong>HOD:</strong> Dr. M. Sreedevi, Professor & Head, CSE</p>
              <div className="mt-3 rounded-lg bg-slate-50 p-3">
                <p className="font-semibold text-slate-800 mb-1">Project Authors:</p>
                <ul className="text-xs space-y-0.5 text-slate-600">
                  <li>G. ESWAR - 24691A05B3</li>
                  <li>P. GANESH - 24691A05C4</li>
                  <li>T. GANESH - 24691A05C5</li>
                  <li>V. GANESH - 24691A05C6</li>
                </ul>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setShowSupport(false)}
              className="mt-6 w-full rounded-xl bg-blue-600 py-2.5 text-sm font-semibold text-white hover:bg-blue-700"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </>
  );
}
